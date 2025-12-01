#!/usr/bin/env python3
"""
Debug script to diagnose the 'func' error in the test framework
"""
import sys
import os
import inspect
import traceback

# Make sure we can find the src modules
sys.path.append(os.path.abspath("."))

def debug_test_registry():
    """Debug the test registry by examining how tests are stored and accessed"""
    print("---- Debugging Test Registry ----")
    
    # Import the TestRegistry
    try:
        from src.test_framework.simple_test import TestRegistry
        print("✓ Successfully imported TestRegistry")
    except Exception as e:
        print(f"❌ Error importing TestRegistry: {e}")
        traceback.print_exc()
        return
    
    # Get the tests
    try:
        tests = TestRegistry.get_tests()
        print(f"✓ Got {len(tests)} tests from registry")
    except Exception as e:
        print(f"❌ Error getting tests: {e}")
        traceback.print_exc()
        return
    
    # Print the first test in detail
    if tests:
        print("\n---- First Test Details ----")
        test_name = next(iter(tests))
        test_info = tests[test_name]
        print(f"Test name: {test_name}")
        print(f"Test info type: {type(test_info)}")
        print(f"Test info keys: {list(test_info.keys())}")
        
        # Check if function/func exists
        if 'function' in test_info:
            print(f"✓ 'function' key found: {test_info['function'].__name__}")
        else:
            print("❌ 'function' key NOT found")
            
        if 'func' in test_info:
            print(f"✓ 'func' key found: {test_info['func'].__name__}")
        else:
            print("❌ 'func' key NOT found")
    
    # Print all tests summary
    print("\n---- All Tests Summary ----")
    for name, info in tests.items():
        keys = list(info.keys())
        has_function = 'function' in keys
        has_func = 'func' in keys
        status = "✓" if has_function or has_func else "❌"
        print(f"{status} {name}: function={has_function}, func={has_func}")

def debug_test_runner():
    """Debug how the test runner tries to run tests"""
    print("\n---- Debugging Test Runner ----")
    
    try:
        from src.test_framework.simple_test import TestRunner
        print("✓ Successfully imported TestRunner")
    except Exception as e:
        print(f"❌ Error importing TestRunner: {e}")
        traceback.print_exc()
        return
    
    # Create a test runner
    try:
        runner = TestRunner()
        print("✓ Created TestRunner instance")
    except Exception as e:
        print(f"❌ Error creating TestRunner: {e}")
        traceback.print_exc()
        return
    
    # Look at the test runner's run_test method
    try:
        run_test_code = inspect.getsource(runner.run_test)
        print("\n---- Test Runner's run_test Method ----")
        print(run_test_code)
    except Exception as e:
        print(f"❌ Error getting run_test code: {e}")
        traceback.print_exc()
    
    # Look at how it accesses the test function
    try:
        from src.test_framework.simple_test import TestRegistry
        tests = TestRegistry.get_tests()
        if tests:
            test_name = next(iter(tests))
            print(f"\n---- Tracing execution for test: {test_name} ----")
            print("Test info:", tests[test_name])
            
            # Simulate the run_test method's function access
            try:
                test_info = tests[test_name]
                test_func = test_info['function']  # This is where it might fail
                print(f"✓ Accessed test_func using 'function' key: {test_func.__name__}")
            except KeyError as e:
                print(f"❌ KeyError: {e}")
                print("Trying to access with 'func' key instead...")
                try:
                    test_func = test_info['func']
                    print(f"✓ Accessed test_func using 'func' key: {test_func.__name__}")
                except KeyError as e:
                    print(f"❌ KeyError accessing 'func' key: {e}")
    except Exception as e:
        print(f"❌ Error tracing execution: {e}")
        traceback.print_exc()

def debug_class_using_registry():
    """Debug any other class that might be using the test registry"""
    print("\n---- Debugging Classes Using Registry ----")
    
    try:
        import simple_sequence_runner
        from simple_sequence_runner import EnhancedTestRunner
        print("✓ Successfully imported EnhancedTestRunner")
        
        # Check the structure
        if hasattr(EnhancedTestRunner, 'run_test'):
            run_test_code = inspect.getsource(EnhancedTestRunner.run_test)
            print("\n---- EnhancedTestRunner's run_test Method ----")
            print(run_test_code)
    except Exception as e:
        print(f"❌ Error examining EnhancedTestRunner: {e}")
        traceback.print_exc()

def apply_fix():
    """Apply a potential fix based on the diagnosis"""
    print("\n---- Applying Fix ----")
    
    try:
        from src.test_framework.simple_test import TestRegistry
        tests = TestRegistry.get_tests()
        
        fixed = 0
        for name, info in tests.items():
            # Add 'func' key if 'function' exists but 'func' doesn't
            if 'function' in info and 'func' not in info:
                info['func'] = info['function']
                fixed += 1
                print(f"✓ Added 'func' key for test: {name}")
            
            # Add 'function' key if 'func' exists but 'function' doesn't
            elif 'func' in info and 'function' not in info:
                info['function'] = info['func']
                fixed += 1
                print(f"✓ Added 'function' key for test: {name}")
        
        print(f"\nApplied fix to {fixed} tests")
        
        # Verify the fix
        all_good = True
        for name, info in tests.items():
            if 'func' not in info or 'function' not in info:
                all_good = False
                print(f"❌ Test {name} still missing keys: func={('func' in info)}, function={('function' in info)}")
        
        if all_good:
            print("✓ All tests now have both 'func' and 'function' keys")
        else:
            print("❌ Some tests still have issues")
    
    except Exception as e:
        print(f"❌ Error applying fix: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    print("=== Factory Test Framework Diagnostic Tool ===\n")
    debug_test_registry()
    debug_test_runner()
    debug_class_using_registry()
    
    print("\nDo you want to apply the potential fix? (y/n)")
    response = input().strip().lower()
    if response == 'y':
        apply_fix()
        print("\nFix applied. Try running your tests again.")
    else:
        print("\nFix not applied. Exiting diagnostic tool.")