"""
Basic test examples for the Advanced Testing Framework - Fixed Version
"""

import math
from advanced_testing_framework import TestCase, TestSuite, TestRunner, assert_that


class MathTestCase(TestCase):
    """Test case for basic math operations"""
    
    def test_addition(self):
        """Test basic addition"""
        result = 2 + 2
        self.assertEqual(result, 4)
        self.assert_true(result > 0)
    
    def test_subtraction(self):
        """Test basic subtraction"""
        result = 5 - 3
        self.assert_equal(result, 2)
        self.assert_not_equal(result, 3)
    
    def test_multiplication(self):
        """Test basic multiplication"""
        result = 3 * 4
        self.assert_equal(result, 12)
    
    def test_division(self):
        """Test basic division"""
        result = 10 / 2
        self.assert_equal(result, 5.0)
        self.assert_almost_equal(result, 5.0)
    
    def test_division_by_zero(self):
        """Test division by zero raises exception"""
        self.assert_raises(ZeroDivisionError, lambda: 1 / 0)
    
    def test_square_root(self):
        """Test square root function"""
        result = math.sqrt(16)
        self.assert_equal(result, 4.0)
        self.assert_almost_equal(result, 4.0)


class StringTestCase(TestCase):
    """Test case for string operations"""
    
    def test_string_concatenation(self):
        """Test string concatenation"""
        result = "Hello" + " " + "World"
        self.assert_equal(result, "Hello World")
        self.assert_in("Hello", result)
    
    def test_string_length(self):
        """Test string length"""
        text = "Testing"
        self.assert_equal(len(text), 7)
        self.assert_greater(len(text), 5)
    
    def test_string_methods(self):
        """Test string methods"""
        text = "hello world"
        self.assert_equal(text.upper(), "HELLO WORLD")
        self.assert_equal(text.lower(), "hello world")
        self.assert_true(text.startswith("hello"))
        self.assert_true(text.endswith("world"))
    
    def test_string_strip(self):
        """Test string strip method"""
        text = "  hello  "
        self.assert_equal(text.strip(), "hello")
        self.assert_not_equal(text, "hello")


class ListTestCase(TestCase):
    """Test case for list operations"""
    
    def test_list_creation(self):
        """Test list creation"""
        my_list = [1, 2, 3, 4, 5]
        self.assert_equal(len(my_list), 5)
        self.assert_in(3, my_list)
        self.assert_not_in(6, my_list)
    
    def test_list_append(self):
        """Test list append"""
        my_list = [1, 2, 3]
        my_list.append(4)
        self.assert_equal(len(my_list), 4)
        self.assert_equal(my_list[-1], 4)
    
    def test_list_extend(self):
        """Test list extend"""
        my_list = [1, 2, 3]
        my_list.extend([4, 5, 6])
        self.assert_equal(len(my_list), 6)
        self.assert_equal(my_list, [1, 2, 3, 4, 5, 6])
    
    def test_list_pop(self):
        """Test list pop"""
        my_list = [1, 2, 3, 4, 5]
        popped = my_list.pop()
        self.assert_equal(popped, 5)
        self.assert_equal(len(my_list), 4)


class FluentAssertionsTestCase(TestCase):
    """Test case demonstrating fluent assertions"""
    
    def test_fluent_assertions(self):
        """Test fluent assertion syntax"""
        # Basic fluent assertions
        assert_that(42).is_equal_to(42)
        assert_that("hello").contains("ell").has_length(5)
        assert_that([1, 2, 3]).is_not_empty().contains(2)
        
        # Negated assertions
        assert_that("hello").not_().is_equal_to("world")
        assert_that([]).not_().is_not_empty()
        
        # Type assertions
        assert_that("hello").is_instance_of(str)
        assert_that(42).is_instance_of(int)
        
        # Comparison assertions
        assert_that(10).is_greater_than(5)
        assert_that(5).is_less_than(10)
        assert_that(5).is_greater_than_or_equal_to(5)
        assert_that(5).is_less_than_or_equal_to(5)
        
        # String assertions
        assert_that("hello world").starts_with("hello")
        assert_that("hello world").ends_with("world")
        assert_that("test@example.com").matches(r".+@.+\..+")
        
        # List assertions
        assert_that([1, 2, 3]).has_length(3)
        assert_that([1, 2, 3]).contains(2)
        assert_that([1, 2, 3]).does_not_contain(4)
        
        # Exception assertions
        assert_that(lambda: 1/0).raises(ZeroDivisionError)
        assert_that(lambda: 1+1).does_not_raise(ZeroDivisionError)


def run_example_tests():
    """Run the example tests"""
    # Create test suite
    suite = TestSuite("Example Tests")
    
    # Add test cases
    suite.add_test_case(MathTestCase())
    suite.add_test_case(StringTestCase())
    suite.add_test_case(ListTestCase())
    suite.add_test_case(FluentAssertionsTestCase())
    
    # Create test runner with rich reporter
    from advanced_testing_framework.features.reporting import RichReporter
    
    runner = TestRunner()
    runner.add_reporter(RichReporter())
    
    # Run tests
    result = runner.run(suite)
    
    # Print summary
    print(f"\nTest Summary:")
    print(f"Total Tests: {result.total_tests}")
    print(f"Passed: {result.passed_tests}")
    print(f"Failed: {result.failed_tests}")
    print(f"Errors: {result.error_tests}")
    print(f"Success Rate: {result.success_rate:.1f}%")
    print(f"Duration: {result.duration:.2f}s")
    
    return result


if __name__ == "__main__":
    run_example_tests()
