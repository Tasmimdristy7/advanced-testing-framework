"""
Simple working test example
"""

from advanced_testing_framework import TestCase, TestSuite, TestRunner
from advanced_testing_framework.features.reporting import RichReporter


class SimpleMathTest(TestCase):
    """Simple math test case"""
    
    def test_addition(self):
        """Test basic addition"""
        result = 2 + 2
        self.assertEqual(result, 4)
    
    def test_subtraction(self):
        """Test basic subtraction"""
        result = 5 - 3
        self.assertEqual(result, 2)
    
    def test_multiplication(self):
        """Test basic multiplication"""
        result = 3 * 4
        self.assertEqual(result, 12)


class SimpleStringTest(TestCase):
    """Simple string test case"""
    
    def test_string_concatenation(self):
        """Test string concatenation"""
        result = "Hello" + " " + "World"
        self.assertEqual(result, "Hello World")
    
    def test_string_length(self):
        """Test string length"""
        text = "Testing"
        self.assertEqual(len(text), 7)


def run_simple_tests():
    """Run the simple tests"""
    # Create test suite
    suite = TestSuite("Simple Tests")
    
    # Add test cases
    suite.add_test_case(SimpleMathTest())
    suite.add_test_case(SimpleStringTest())
    
    # Create test runner with rich reporter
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
    run_simple_tests()
