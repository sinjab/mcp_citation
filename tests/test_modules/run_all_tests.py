#!/usr/bin/env python3
"""
Test runner for all modular tests.

This script runs all the modular test files and provides a summary.
"""

import sys
import os
import subprocess
from pathlib import Path

def run_tests():
    """Run all modular tests and return results."""
    # Get the directory containing this script
    test_dir = Path(__file__).parent
    
    # Find all test files
    test_files = list(test_dir.glob("test_*.py"))
    
    print(f"Found {len(test_files)} test modules:")
    for test_file in test_files:
        print(f"  - {test_file.name}")
    
    print("\nRunning tests...\n")
    
    results = {}
    total_passed = 0
    total_failed = 0
    
    for test_file in test_files:
        print(f"Running {test_file.name}...")
        
        try:
            # Run pytest on the specific test file
            result = subprocess.run(
                [sys.executable, "-m", "pytest", str(test_file), "-v", "--tb=short"],
                capture_output=True,
                text=True,
                cwd=test_file.parent.parent.parent  # Go to project root
            )
            
            # Parse results
            if result.returncode == 0:
                # Count passed tests from output
                passed = result.stdout.count("PASSED")
                failed = 0
                status = "PASSED"
                total_passed += passed
            else:
                # Count failed tests from output
                passed = result.stdout.count("PASSED")
                failed = result.stdout.count("FAILED") + result.stdout.count("ERROR")
                status = "FAILED"
                total_passed += passed
                total_failed += failed
            
            results[test_file.name] = {
                'status': status,
                'passed': passed,
                'failed': failed,
                'output': result.stdout,
                'error': result.stderr
            }
            
            print(f"  {status}: {passed} passed, {failed} failed")
            
        except Exception as e:
            results[test_file.name] = {
                'status': 'ERROR',
                'passed': 0,
                'failed': 1,
                'output': '',
                'error': str(e)
            }
            total_failed += 1
            print(f"  ERROR: {e}")
    
    return results, total_passed, total_failed

def print_summary(results, total_passed, total_failed):
    """Print a summary of test results."""
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for test_file, result in results.items():
        status_icon = "✅" if result['status'] == "PASSED" else "❌"
        print(f"{status_icon} {test_file}: {result['status']}")
        print(f"    Passed: {result['passed']}, Failed: {result['failed']}")
    
    print("\n" + "-"*60)
    print(f"TOTAL: {total_passed} passed, {total_failed} failed")
    
    if total_failed == 0:
        print("🎉 All tests passed!")
        return True
    else:
        print("❌ Some tests failed. Check the output above.")
        return False

def main():
    """Main function to run all tests."""
    print("🧪 MCP Citation Modular Test Suite")
    print("="*60)
    
    # Run all tests
    results, total_passed, total_failed = run_tests()
    
    # Print summary
    success = print_summary(results, total_passed, total_failed)
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
