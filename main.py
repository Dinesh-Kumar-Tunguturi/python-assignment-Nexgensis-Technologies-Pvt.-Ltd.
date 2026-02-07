"""
FastBox Delivery Simulation System
Author: Candidate for Nexgensis Technologies Pvt. Ltd.
Date: February 2026

This script simulates a day of delivery operations for FastBox logistics company.
It assigns packages to the nearest agents and calculates delivery efficiency.
"""

import json
import math


def calculate_distance(point1, point2):
    """
    Calculate Euclidean distance between two points.
    
    Formula: sqrt((x2-x1)^2 + (y2-y1)^2)
    
    Args:
        point1: [x, y] coordinates of first point
        point2: [x, y] coordinates of second point
    
    Returns:
        float: Euclidean distance between the points
    """
    x1, y1 = point1
    x2, y2 = point2
    return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)


def load_data(filename):
    """
    Load and parse JSON data from file.
    Normalizes different input formats (list vs dict) into a standard dict format.
    
    Args:
        filename: Path to JSON input file
    
    Returns:
        dict: Normalized data with warehouses, agents as dicts and packages as list
    """
    try:
        with open(filename, 'r') as file:
            data = json.load(file)
        
        # Normalize warehouses (handle both list and dict formats)
        warehouses = data.get('warehouses', {})
        if isinstance(warehouses, list):
            warehouses = {w['id']: w.get('location', w.get('position', [])) for w in warehouses}
        else:
            # If dict format, ensure values are coordinates not nested dicts
            warehouses = {k: (v if isinstance(v, list) else v.get('location', v.get('position', []))) 
                         for k, v in warehouses.items()}
        
        # Normalize agents (handle both list and dict formats)
        agents = data.get('agents', {})
        if isinstance(agents, list):
            agents = {a['id']: a.get('location', a.get('position', [])) for a in agents}
        else:
            # If dict format, ensure values are coordinates not nested dicts
            agents = {k: (v if isinstance(v, list) else v.get('location', v.get('position', []))) 
                     for k, v in agents.items()}
        
        # Packages are always a list
        packages = data.get('packages', [])
        
        return {
            'warehouses': warehouses,
            'agents': agents,
            'packages': packages
        }
    except FileNotFoundError:
        print(f"Error: {filename} not found!")
        return None
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON format in {filename}")
        return None


def assign_packages_to_agents(warehouses, agents, packages):
    """
    Assign each package to the nearest agent based on distance from agent to warehouse.
    
    Strategy: For each package, calculate the distance from every agent's current position
    to the package's warehouse, then assign to the closest agent.
    
    Args:
        warehouses: dict of warehouse_id -> [x, y] location
        agents: dict of agent_id -> [x, y] location
        packages: list of package dictionaries
    
    Returns:
        dict: agent_id -> list of assigned packages
    """
    assignments = {agent_id: [] for agent_id in agents}
    
    for package in packages:
        warehouse_id = package.get('warehouse') or package.get('warehouse_id')
        warehouse_location = warehouses[warehouse_id]
        
        # Find the nearest agent to this warehouse
        min_distance = float('inf')
        nearest_agent = None
        
        for agent_id, agent_location in agents.items():
            distance = calculate_distance(agent_location, warehouse_location)
            if distance < min_distance:
                min_distance = distance
                nearest_agent = agent_id
        
        # Assign package to nearest agent
        assignments[nearest_agent].append(package)
    
    return assignments


def simulate_deliveries(warehouses, agents, assignments):
    """
    Simulate delivery process for all agents and calculate metrics.
    
    Process for each agent:
    1. Start at initial location
    2. For each assigned package:
       - Travel to warehouse (accumulate distance)
       - Pick up package
       - Travel to destination (accumulate distance)
       - Update current position to destination
    3. Calculate efficiency = total_distance / packages_delivered
    
    Args:
        warehouses: dict of warehouse_id -> [x, y] location
        agents: dict of agent_id -> [x, y] initial location
        assignments: dict of agent_id -> list of packages
    
    Returns:
        dict: agent_id -> delivery statistics
    """
    results = {}
    
    for agent_id, initial_location in agents.items():
        current_position = initial_location.copy()
        total_distance = 0.0
        packages_delivered = 0
        
        # Process each package assigned to this agent
        for package in assignments[agent_id]:
            warehouse_id = package.get('warehouse') or package.get('warehouse_id')
            warehouse_location = warehouses[warehouse_id]
            destination = package['destination']
            
            # Step 1: Travel from current position to warehouse
            distance_to_warehouse = calculate_distance(current_position, warehouse_location)
            total_distance += distance_to_warehouse
            
            # Step 2: Travel from warehouse to destination
            distance_to_destination = calculate_distance(warehouse_location, destination)
            total_distance += distance_to_destination
            
            # Step 3: Update agent's current position
            current_position = destination.copy()
            packages_delivered += 1
        
        # Calculate efficiency (lower is better)
        efficiency = round(total_distance / packages_delivered, 2) if packages_delivered > 0 else 0.0
        
        results[agent_id] = {
            "packages_delivered": packages_delivered,
            "total_distance": round(total_distance, 2),
            "efficiency": efficiency
        }
    
    return results


def find_best_agent(results):
    """
    Identify the most efficient agent (lowest efficiency score among active agents).
    
    Args:
        results: dict of agent_id -> delivery statistics
    
    Returns:
        str: agent_id of the best performing agent
    """
    best_agent = None
    best_efficiency = float('inf')
    
    for agent_id, stats in results.items():
        # Only consider agents who delivered at least one package
        if stats['packages_delivered'] > 0:
            if stats['efficiency'] < best_efficiency:
                best_efficiency = stats['efficiency']
                best_agent = agent_id
    
    return best_agent


def generate_report(results, best_agent, output_filename):
    """
    Generate and save the delivery report to JSON file.
    
    Args:
        results: dict of agent_id -> delivery statistics
        best_agent: agent_id of best performing agent
        output_filename: path to save report
    """
    report = {
        "agent_reports": results,
        "best_agent_id": best_agent
    }
    
    with open(output_filename, 'w') as file:
        json.dump(report, file, indent=4)
    
    print(f"✓ Simulation complete! Report saved to {output_filename}")


def main():
    """
    Main execution function for the delivery simulation.
    """
    print("=" * 60)
    print("FastBox Delivery Simulation System")
    print("=" * 60)
    
    # Step 1: Load input data
    print("\n[1/5] Loading input data...")
    data = load_data('input.json')
    if not data:
        return
    
    warehouses = data['warehouses']
    agents = data['agents']
    packages = data['packages']
    print(f"  ✓ Loaded {len(warehouses)} warehouses, {len(agents)} agents, {len(packages)} packages")
    
    # Step 2: Assign packages to nearest agents
    print("\n[2/5] Assigning packages to nearest agents...")
    assignments = assign_packages_to_agents(warehouses, agents, packages)
    for agent_id, pkgs in assignments.items():
        print(f"  ✓ {agent_id}: {len(pkgs)} packages assigned")
    
    # Step 3: Simulate deliveries
    print("\n[3/5] Simulating deliveries...")
    results = simulate_deliveries(warehouses, agents, assignments)
    
    # Step 4: Find best agent
    print("\n[4/5] Analyzing performance...")
    best_agent = find_best_agent(results)
    print(f"  ✓ Best performing agent: {best_agent}")
    
    # Step 5: Generate report
    print("\n[5/5] Generating report...")
    generate_report(results, best_agent, 'report.json')
    
    # Display summary
    print("\n" + "=" * 60)
    print("DELIVERY SUMMARY")
    print("=" * 60)
    for agent_id, stats in results.items():
        marker = " ⭐" if agent_id == best_agent else ""
        print(f"{agent_id}{marker}:")
        print(f"  Packages Delivered: {stats['packages_delivered']}")
        print(f"  Total Distance: {stats['total_distance']} units")
        print(f"  Efficiency: {stats['efficiency']} units/package")
        print()


if __name__ == "__main__":
    main()
