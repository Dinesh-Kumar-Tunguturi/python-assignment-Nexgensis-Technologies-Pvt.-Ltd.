"""
Test Runner for FastBox Delivery Simulation
Runs all test cases and validates the output
"""

import os
import json
import subprocess
import shutil

def run_test(test_file):
    """Run a single test case"""
    print(f"\n{'='*60}")
    print(f"Testing: {test_file}")
    print('='*60)
    
    # Copy test file to input.json
    shutil.copy(test_file, 'input.json')
    
    # Run the simulation
    result = subprocess.run(['python', 'main.py'], capture_output=True, text=True)
    
    if result.returncode == 0:
        # Read and display the report
        with open('report.json', 'r') as f:
            report = json.load(f)
        
        print("\nResults:")
        print(json.dumps(report, indent=2))
        
        # Validate
        total_packages = 0
        with open('input.json', 'r') as f:
            data = json.load(f)
            packages = data.get('packages', [])
            if isinstance(packages, dict):
                total_packages = len(packages)
            else:
                total_packages = len(packages)
        
        delivered = sum(agent['packages_delivered'] for agent in report['agent_reports'].values())
        
        print(f"\n✓ Total packages: {total_packages}")
        print(f"✓ Packages delivered: {delivered}")
        
        if total_packages == delivered:
            print("✓ TEST PASSED: All packages delivered!")
        else:
            print("✗ TEST FAILED: Package count mismatch!")
        
        return True
    else:
        print(f"✗ TEST FAILED: {result.stderr}")
        return False

def main():
    print("="*60)
    print("FastBox Delivery Simulation - Test Suite")
    print("="*60)
    
    # Test with base case
    if os.path.exists('base_case.json'):
        run_test('base_case.json')
    
    # Test with all test cases
    test_dir = 'Python Assignment(Delivery System Test Cases)'
    if os.path.exists(test_dir):
        test_files = sorted([f for f in os.listdir(test_dir) if f.endswith('.json')])
        
        passed = 0
        failed = 0
        
        for test_file in test_files[:3]:  # Run first 3 test cases
            test_path = os.path.join(test_dir, test_file)
            if run_test(test_path):
                passed += 1
            else:
                failed += 1
        
        print(f"\n{'='*60}")
        print(f"Test Summary: {passed} passed, {failed} failed")
        print('='*60)
    
    # Restore original input.json
    if os.path.exists('base_case.json'):
        shutil.copy('base_case.json', 'input.json')

if __name__ == "__main__":
    main()
