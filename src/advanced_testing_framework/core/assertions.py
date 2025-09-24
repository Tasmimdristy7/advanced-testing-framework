"""
Advanced assertion library with fluent interface
"""

from typing import Any, Callable, Optional, Union, List, Dict
from .test_result import TestResultStatus


class AssertionError(Exception):
    """Custom assertion error with enhanced information"""
    
    def __init__(self, message: str, expected: Any = None, actual: Any = None):
        super().__init__(message)
        self.expected = expected
        self.actual = actual


class AssertionBuilder:
    """
    Fluent assertion builder for creating readable test assertions
    """
    
    def __init__(self, actual: Any):
        self.actual = actual
        self.negated = False
    
    def not_(self) -> 'AssertionBuilder':
        """Negate the assertion"""
        self.negated = True
        return self
    
    def is_equal_to(self, expected: Any, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual equals expected"""
        if (self.actual == expected) == self.negated:
            if self.negated:
                msg = message or f"Expected {self.actual} to not equal {expected}"
            else:
                msg = message or f"Expected {expected}, but got {self.actual}"
            raise AssertionError(msg, expected, self.actual)
        return self
    
    def is_not_equal_to(self, expected: Any, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual does not equal expected"""
        return self.not_().is_equal_to(expected, message)
    
    def is_true(self, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual is True"""
        if (bool(self.actual) == True) == self.negated:
            if self.negated:
                msg = message or f"Expected {self.actual} to be False"
            else:
                msg = message or f"Expected {self.actual} to be True"
            raise AssertionError(msg, True, self.actual)
        return self
    
    def is_false(self, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual is False"""
        return self.not_().is_true(message)
    
    def is_none(self, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual is None"""
        if (self.actual is None) == self.negated:
            if self.negated:
                msg = message or f"Expected {self.actual} to not be None"
            else:
                msg = message or f"Expected {self.actual} to be None"
            raise AssertionError(msg, None, self.actual)
        return self
    
    def is_not_none(self, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual is not None"""
        return self.not_().is_none(message)
    
    def is_in(self, container: Any, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual is in container"""
        if (self.actual in container) == self.negated:
            if self.negated:
                msg = message or f"Expected {self.actual} to not be in {container}"
            else:
                msg = message or f"Expected {self.actual} to be in {container}"
            raise AssertionError(msg, container, self.actual)
        return self
    
    def is_not_in(self, container: Any, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual is not in container"""
        return self.not_().is_in(container, message)
    
    def is_instance_of(self, expected_type: type, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual is an instance of expected_type"""
        if (isinstance(self.actual, expected_type)) == self.negated:
            if self.negated:
                msg = message or f"Expected {self.actual} to not be an instance of {expected_type}"
            else:
                msg = message or f"Expected {self.actual} to be an instance of {expected_type}"
            raise AssertionError(msg, expected_type, type(self.actual))
        return self
    
    def is_not_instance_of(self, expected_type: type, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual is not an instance of expected_type"""
        return self.not_().is_instance_of(expected_type, message)
    
    def is_greater_than(self, expected: Any, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual is greater than expected"""
        if (self.actual > expected) == self.negated:
            if self.negated:
                msg = message or f"Expected {self.actual} to not be greater than {expected}"
            else:
                msg = message or f"Expected {self.actual} to be greater than {expected}"
            raise AssertionError(msg, expected, self.actual)
        return self
    
    def is_less_than(self, expected: Any, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual is less than expected"""
        if (self.actual < expected) == self.negated:
            if self.negated:
                msg = message or f"Expected {self.actual} to not be less than {expected}"
            else:
                msg = message or f"Expected {self.actual} to be less than {expected}"
            raise AssertionError(msg, expected, self.actual)
        return self
    
    def is_greater_than_or_equal_to(self, expected: Any, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual is greater than or equal to expected"""
        if (self.actual >= expected) == self.negated:
            if self.negated:
                msg = message or f"Expected {self.actual} to not be greater than or equal to {expected}"
            else:
                msg = message or f"Expected {self.actual} to be greater than or equal to {expected}"
            raise AssertionError(msg, expected, self.actual)
        return self
    
    def is_less_than_or_equal_to(self, expected: Any, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual is less than or equal to expected"""
        if (self.actual <= expected) == self.negated:
            if self.negated:
                msg = message or f"Expected {self.actual} to not be less than or equal to {expected}"
            else:
                msg = message or f"Expected {self.actual} to be less than or equal to {expected}"
            raise AssertionError(msg, expected, self.actual)
        return self
    
    def is_close_to(self, expected: float, delta: float = 1e-7, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual is close to expected within delta"""
        if (abs(self.actual - expected) <= delta) == self.negated:
            if self.negated:
                msg = message or f"Expected {self.actual} to not be close to {expected} within {delta}"
            else:
                msg = message or f"Expected {self.actual} to be close to {expected} within {delta}"
            raise AssertionError(msg, expected, self.actual)
        return self
    
    def has_length(self, expected_length: int, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual has the expected length"""
        actual_length = len(self.actual)
        if (actual_length == expected_length) == self.negated:
            if self.negated:
                msg = message or f"Expected {self.actual} to not have length {expected_length}"
            else:
                msg = message or f"Expected {self.actual} to have length {expected_length}, but got {actual_length}"
            raise AssertionError(msg, expected_length, actual_length)
        return self
    
    def is_empty(self, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual is empty"""
        if (len(self.actual) == 0) == self.negated:
            if self.negated:
                msg = message or f"Expected {self.actual} to not be empty"
            else:
                msg = message or f"Expected {self.actual} to be empty"
            raise AssertionError(msg, 0, len(self.actual))
        return self
    
    def is_not_empty(self, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual is not empty"""
        return self.not_().is_empty(message)
    
    def contains(self, expected: Any, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual contains expected"""
        if (expected in self.actual) == self.negated:
            if self.negated:
                msg = message or f"Expected {self.actual} to not contain {expected}"
            else:
                msg = message or f"Expected {self.actual} to contain {expected}"
            raise AssertionError(msg, expected, self.actual)
        return self
    
    def does_not_contain(self, expected: Any, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual does not contain expected"""
        return self.not_().contains(expected, message)
    
    def starts_with(self, prefix: str, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual starts with prefix"""
        if (self.actual.startswith(prefix)) == self.negated:
            if self.negated:
                msg = message or f"Expected '{self.actual}' to not start with '{prefix}'"
            else:
                msg = message or f"Expected '{self.actual}' to start with '{prefix}'"
            raise AssertionError(msg, prefix, self.actual)
        return self
    
    def ends_with(self, suffix: str, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual ends with suffix"""
        if (self.actual.endswith(suffix)) == self.negated:
            if self.negated:
                msg = message or f"Expected '{self.actual}' to not end with '{suffix}'"
            else:
                msg = message or f"Expected '{self.actual}' to end with '{suffix}'"
            raise AssertionError(msg, suffix, self.actual)
        return self
    
    def matches(self, pattern: str, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual matches regex pattern"""
        import re
        if (bool(re.match(pattern, str(self.actual)))) == self.negated:
            if self.negated:
                msg = message or f"Expected '{self.actual}' to not match pattern '{pattern}'"
            else:
                msg = message or f"Expected '{self.actual}' to match pattern '{pattern}'"
            raise AssertionError(msg, pattern, self.actual)
        return self
    
    def raises(self, expected_exception: type, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual (callable) raises expected_exception"""
        if not callable(self.actual):
            raise AssertionError("Expected a callable for raises assertion", expected_exception, self.actual)
        
        try:
            self.actual()
            if not self.negated:
                msg = message or f"Expected {expected_exception.__name__} to be raised"
                raise AssertionError(msg, expected_exception, None)
        except expected_exception:
            if self.negated:
                msg = message or f"Expected {expected_exception.__name__} to not be raised"
                raise AssertionError(msg, expected_exception, None)
        except Exception as e:
            if not self.negated:
                msg = message or f"Expected {expected_exception.__name__}, but got {type(e).__name__}: {e}"
                raise AssertionError(msg, expected_exception, type(e))
    
    def does_not_raise(self, expected_exception: type, message: Optional[str] = None) -> 'AssertionBuilder':
        """Assert that actual (callable) does not raise expected_exception"""
        return self.not_().raises(expected_exception, message)


def assert_that(actual: Any) -> AssertionBuilder:
    """
    Create a fluent assertion for the given value
    
    Args:
        actual: The value to assert on
        
    Returns:
        AssertionBuilder for fluent assertions
        
    Examples:
        assert_that(42).is_equal_to(42)
        assert_that("hello").contains("ell").has_length(5)
        assert_that([1, 2, 3]).is_not_empty().contains(2)
    """
    return AssertionBuilder(actual)
