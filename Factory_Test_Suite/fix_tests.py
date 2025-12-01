#!/usr/bin/env python3
"""
Quick fix for the 'func' key error in the test registry.
Run this file once to patch the test registry to work with the existing codebase.
"""
import sys
import os

# Make sure we can find the src modules
sys.path.append(os.path.abspath("."))

from src.test_framework.simple_test import TestRegistry

def fix_test_registry():
    """Fix the test registry by adding a 'func' alias for each 'function'"""
    tests = TestRegistry.get_tests()
    
    # Print the current test information
    print("Current tests in registry:")
    for name, info in tests.items():
        keys = list(info.keys())
        print(f"- {name}: {keys}")
    
    # Add the 'func' key as an alias to 'function'
    fixed = 0
    for name, info in tests.items():
        if 'function' in info and 'func' not in info:
            info['func'] = info['function']
            fixed += 1
    
    print(f"\nFixed {fixed} tests by adding 'func' alias to 'function'")
    print("\nUpdated test registry:")
    for name, info in tests.items():
        keys = list(info.keys())
        if 'func' in keys:
            print(f"- {name}: 'func' is present ✓")
        else:
            print(f"- {name}: WARNING - 'func' is missing!")
    
    return fixed

if __name__ == "__main__":
    fixed = fix_test_registry()
    if fixed > 0:
        print("\nFix successful! You can now run the test application.")
    else:
        print("\nNo fixes needed or fix was unsuccessful.")