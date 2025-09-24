"""
Base test case classes
"""

import asyncio
import inspect
import time
import traceback
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Callable, Union
from .test_result import TestResult, TestResultBuilder, TestResultStatus


class TestCase(ABC):
    """
    Base class for all test cases
    """
    
    def __init__(self):
        self._setup_methods: List[str] = []
        self._teardown_methods: List[str] = []
        self.__test_methods: List[str] = []
        self._metadata: Dict[str, Any] = {}
        self._discover_methods()
    
    def _discover_methods(self) -> None:
        """Discover setup, teardown, and test methods"""
        for method_name in dir(self):
            if method_name.startswith('setUp'):
                self._setup_methods.append(method_name)
            elif method_name.startswith('tearDown'):
                self._teardown_methods.append(method_name)
            elif method_name.startswith('test_'):
                self.__test_methods.append(method_name)
    
    @property
    def _test_methods(self) -> List[str]:
        """Get list of test method names"""
        return self.__test_methods
    
    @property
    def metadata(self) -> Dict[str, Any]:
        """Get test metadata"""
        return self._metadata
    
    def set_metadata(self, key: str, value: Any) -> None:
        """Set test metadata"""
        self._metadata[key] = value
    
    def run_test(self, test_method: str) -> TestResult:
        """Run a specific test method"""
        if test_method not in self.__test_methods:
            return TestResultBuilder(test_method).set_error(
                f"Test method '{test_method}' not found"
            ).build()
        
        builder = TestResultBuilder(test_method)
        
        try:
            # Run setup methods
            self._run_setup_methods()
            
            # Run the test method
            start_time = time.time()
            method = getattr(self, test_method)
            method()
            end_time = time.time()
            
            builder.set_success()
            
        except AssertionError as e:
            builder.set_failure(str(e), traceback.format_exc())
        except Exception as e:
            builder.set_error(str(e), traceback.format_exc())
        finally:
            # Run teardown methods
            self._run_teardown_methods()
        
        return builder.build()
    
    def _run_setup_methods(self) -> None:
        """Run all setup methods in order"""
        for method_name in sorted(self._setup_methods):
            method = getattr(self, method_name)
            method()
    
    def _run_teardown_methods(self) -> None:
        """Run all teardown methods in reverse order"""
        for method_name in sorted(self._teardown_methods, reverse=True):
            method = getattr(self, method_name)
            method()
    
    # Standard assertion methods
    def assert_equal(self, actual: Any, expected: Any, message: Optional[str] = None) -> None:
        """Assert that two values are equal"""
        if actual != expected:
            msg = message or f"Expected {expected}, but got {actual}"
            raise AssertionError(msg)
    
    def assert_not_equal(self, actual: Any, expected: Any, message: Optional[str] = None) -> None:
        """Assert that two values are not equal"""
        if actual == expected:
            msg = message or f"Expected {actual} to not equal {expected}"
            raise AssertionError(msg)
    
    def assert_true(self, condition: Any, message: Optional[str] = None) -> None:
        """Assert that a condition is true"""
        if not condition:
            msg = message or f"Expected {condition} to be True"
            raise AssertionError(msg)
    
    def assert_false(self, condition: Any, message: Optional[str] = None) -> None:
        """Assert that a condition is false"""
        if condition:
            msg = message or f"Expected {condition} to be False"
            raise AssertionError(msg)
    
    def assert_is_none(self, value: Any, message: Optional[str] = None) -> None:
        """Assert that a value is None"""
        if value is not None:
            msg = message or f"Expected {value} to be None"
            raise AssertionError(msg)
    
    def assert_is_not_none(self, value: Any, message: Optional[str] = None) -> None:
        """Assert that a value is not None"""
        if value is None:
            msg = message or f"Expected {value} to not be None"
            raise AssertionError(msg)
    
    def assert_in(self, member: Any, container: Any, message: Optional[str] = None) -> None:
        """Assert that a member is in a container"""
        if member not in container:
            msg = message or f"Expected {member} to be in {container}"
            raise AssertionError(msg)
    
    def assert_not_in(self, member: Any, container: Any, message: Optional[str] = None) -> None:
        """Assert that a member is not in a container"""
        if member in container:
            msg = message or f"Expected {member} to not be in {container}"
            raise AssertionError(msg)
    
    def assert_raises(self, expected_exception: type, callable_obj: Callable, *args, **kwargs) -> None:
        """Assert that a callable raises an expected exception"""
        try:
            callable_obj(*args, **kwargs)
            raise AssertionError(f"Expected {expected_exception.__name__} to be raised")
        except expected_exception:
            pass
        except Exception as e:
            raise AssertionError(f"Expected {expected_exception.__name__}, but got {type(e).__name__}: {e}")
    
    def assert_almost_equal(self, actual: float, expected: float, delta: float = 1e-7, message: Optional[str] = None) -> None:
        """Assert that two floats are almost equal"""
        if abs(actual - expected) > delta:
            msg = message or f"Expected {actual} to be within {delta} of {expected}"
            raise AssertionError(msg)
    
    def assert_greater(self, actual: Any, expected: Any, message: Optional[str] = None) -> None:
        """Assert that actual is greater than expected"""
        if not (actual > expected):
            msg = message or f"Expected {actual} to be greater than {expected}"
            raise AssertionError(msg)
    
    def assert_greater_equal(self, actual: Any, expected: Any, message: Optional[str] = None) -> None:
        """Assert that actual is greater than or equal to expected"""
        if not (actual >= expected):
            msg = message or f"Expected {actual} to be greater than or equal to {expected}"
            raise AssertionError(msg)
    
    def assert_less(self, actual: Any, expected: Any, message: Optional[str] = None) -> None:
        """Assert that actual is less than expected"""
        if not (actual < expected):
            msg = message or f"Expected {actual} to be less than {expected}"
            raise AssertionError(msg)
    
    def assert_less_equal(self, actual: Any, expected: Any, message: Optional[str] = None) -> None:
        """Assert that actual is less than or equal to expected"""
        if not (actual <= expected):
            msg = message or f"Expected {actual} to be less than or equal to {expected}"
            raise AssertionError(msg)
    
    def assert_is_instance(self, obj: Any, cls: type, message: Optional[str] = None) -> None:
        """Assert that an object is an instance of a class"""
        if not isinstance(obj, cls):
            msg = message or f"Expected {obj} to be an instance of {cls}"
            raise AssertionError(msg)
    
    def assert_is_not_instance(self, obj: Any, cls: type, message: Optional[str] = None) -> None:
        """Assert that an object is not an instance of a class"""
        if isinstance(obj, cls):
            msg = message or f"Expected {obj} to not be an instance of {cls}"
            raise AssertionError(msg)
    
    def skip_test(self, reason: str) -> None:
        """Skip the current test"""
        raise SkipTestException(reason)
    
    # Convenience methods for common assertions
    def assertEqual(self, actual: Any, expected: Any, message: Optional[str] = None) -> None:
        """Alias for assert_equal"""
        self.assert_equal(actual, expected, message)
    
    def assertNotEqual(self, actual: Any, expected: Any, message: Optional[str] = None) -> None:
        """Alias for assert_not_equal"""
        self.assert_not_equal(actual, expected, message)
    
    def assertTrue(self, condition: Any, message: Optional[str] = None) -> None:
        """Alias for assert_true"""
        self.assert_true(condition, message)
    
    def assertFalse(self, condition: Any, message: Optional[str] = None) -> None:
        """Alias for assert_false"""
        self.assert_false(condition, message)
    
    def assertIsNone(self, value: Any, message: Optional[str] = None) -> None:
        """Alias for assert_is_none"""
        self.assert_is_none(value, message)
    
    def assertIsNotNone(self, value: Any, message: Optional[str] = None) -> None:
        """Alias for assert_is_not_none"""
        self.assert_is_not_none(value, message)
    
    def assertIn(self, member: Any, container: Any, message: Optional[str] = None) -> None:
        """Alias for assert_in"""
        self.assert_in(member, container, message)
    
    def assertNotIn(self, member: Any, container: Any, message: Optional[str] = None) -> None:
        """Alias for assert_not_in"""
        self.assert_not_in(member, container, message)
    
    def assertRaises(self, expected_exception: type, callable_obj: Callable, *args, **kwargs) -> None:
        """Alias for assert_raises"""
        self.assert_raises(expected_exception, callable_obj, *args, **kwargs)
    
    def setUp(self) -> None:
        """Setup method called before each test - override in subclasses"""
        pass
    
    def tearDown(self) -> None:
        """Teardown method called after each test - override in subclasses"""
        pass


class AsyncTestCase(TestCase):
    """
    Base class for async test cases
    """
    
    async def run_test(self, test_method: str) -> TestResult:
        """Run a specific async test method"""
        if test_method not in self._test_methods:
            return TestResultBuilder(test_method).set_error(
                f"Test method '{test_method}' not found"
            ).build()
        
        builder = TestResultBuilder(test_method)
        
        try:
            # Run setup methods
            await self._run_setup_methods()
            
            # Run the test method
            start_time = time.time()
            method = getattr(self, test_method)
            if inspect.iscoroutinefunction(method):
                await method()
            else:
                method()
            end_time = time.time()
            
            builder.set_success()
            
        except AssertionError as e:
            builder.set_failure(str(e), traceback.format_exc())
        except Exception as e:
            builder.set_error(str(e), traceback.format_exc())
        finally:
            # Run teardown methods
            await self._run_teardown_methods()
        
        return builder.build()
    
    async def _run_setup_methods(self) -> None:
        """Run all async setup methods in order"""
        for method_name in sorted(self._setup_methods):
            method = getattr(self, method_name)
            if inspect.iscoroutinefunction(method):
                await method()
            else:
                method()
    
    async def _run_teardown_methods(self) -> None:
        """Run all async teardown methods in reverse order"""
        for method_name in sorted(self._teardown_methods, reverse=True):
            method = getattr(self, method_name)
            if inspect.iscoroutinefunction(method):
                await method()
            else:
                method()
    
    async def setUp(self) -> None:
        """Setup method called before each test - override in subclasses"""
        pass
    
    async def tearDown(self) -> None:
        """Teardown method called after each test - override in subclasses"""
        pass


class SkipTestException(Exception):
    """Exception raised when a test is skipped"""
    pass
