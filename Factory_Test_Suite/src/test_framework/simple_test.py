"""
Simple Test Framework for Factory Testing

This module provides a simple registry-based test framework that allows
tests to be defined, discovered, and executed with minimal boilerplate.
"""
import time
import logging
import inspect
from typing import Dict, Any, Callable, List, Optional, Tuple

logger = logging.getLogger(__name__)

class TestRegistry:
    """Registry for test functions"""
    _tests = {}

    @classmethod
    def register(cls, name: str, func: Callable, **kwargs):
        """Register a test function"""
        cls._tests[name] = {
            'function': func,
            'description': kwargs.get('description', func.__doc__ or ''),
            'limits': kwargs.get('limits', {}),
            'operator': kwargs.get('operator', '=='),
            'manual_verification': kwargs.get('manual_verification', False)
        }
        
    @classmethod
    def get_tests(cls):
        """Get all registered tests"""
        return cls._tests.copy()
    
    @classmethod
    def get_test(cls, name: str):
        """Get a specific test by name"""
        return cls._tests.get(name)

def test(name=None, **kwargs):
    """Decorator to register a test function"""
    def decorator(func):
        test_name = name or func.__name__
        TestRegistry.register(test_name, func, **kwargs)
        return func
    return decorator

class TestRunner:
    """Runs tests from the registry"""
    
    def __init__(self):
        """Initialize the test runner"""
        self.tests = TestRegistry.get_tests()
    
    def run_test(self, test_name: str, **kwargs):
        """Run a single test"""
        if test_name not in self.tests:
            return {"value": None, "status": "FAIL", "message": f"Test '{test_name}' not found"}
        
        test_info = self.tests[test_name]
        test_func = test_info['function']
        
        start_time = time.time()
        try:
            result = test_func(**kwargs)
            if not isinstance(result, dict):
                result = {"value": result, "status": "PASS"}
            
            # Add execution time
            result['execution_time'] = time.time() - start_time
            
            # Handle verification needed
            if test_info.get('manual_verification') and result.get('status') != 'MANUAL_VERIFY':
                if 'verification_instructions' not in result:
                    result['verification_instructions'] = f"Verify {test_info.get('description', test_name)}"
                if 'verification_question' not in result:
                    result['verification_question'] = "Is the test result acceptable?"
                result['status'] = 'MANUAL_VERIFY'
            
            return result
        except Exception as e:
            logger.exception(f"Error running test {test_name}: {e}")
            return {
                "value": None, 
                "status": "FAIL", 
                "message": f"Error: {str(e)}",
                "execution_time": time.time() - start_time
            }
    
    def run_sequence(self, sequence: List[str], stop_on_fail=False, **kwargs):
        """Run a sequence of tests"""
        results = {}
        
        # Make sure sequence starts with initialization and ends with cleanup
        sequence_copy = sequence.copy()  # Make a copy to avoid modifying the original
        
        # Check if initialization is needed
        if sequence_copy and 'initialize_hardware' not in sequence_copy[0]:
            logger.info("Adding initialize_hardware at the beginning of sequence")
            sequence_copy.insert(0, 'initialize_hardware')
            
        # Check if cleanup is needed
        if sequence_copy and 'cleanup' not in sequence_copy[-1]:
            logger.info("Adding cleanup at the end of sequence")
            sequence_copy.append('cleanup')
        
        for test_name in sequence_copy:
            logger.info(f"Running test: {test_name}")
            result = self.run_test(test_name, **kwargs)
            results[test_name] = result
            logger.info(f"Test '{test_name}' completed with status: {result.get('status', 'UNKNOWN')}")
            
            # Stop on failure if specified (but still run cleanup)
            if stop_on_fail and result.get('status') == 'FAIL' and test_name != 'cleanup':
                logger.warning(f"Stopping sequence due to test failure: {test_name}")
                
                # Make sure we still run cleanup
                if 'cleanup' in self.tests and 'cleanup' not in results:
                    logger.info("Running cleanup after failure")
                    cleanup_result = self.run_test('cleanup', **kwargs) 
                    results['cleanup'] = cleanup_result
                break
                
            # Pause for verification if needed
            if result.get('status') == 'MANUAL_VERIFY':
                # The caller should handle this and resume when ready
                # We'll just continue to the next test
                pass
        
        return results
    
    def get_test_info(self, test_name: str):
        """Get information about a test"""
        return self.tests.get(test_name, {})