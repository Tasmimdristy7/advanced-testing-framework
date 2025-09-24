"""
My first test with the Advanced Testing Framework
"""

from advanced_testing_framework import TestCase, TestSuite, TestRunner
from advanced_testing_framework.features.reporting import RichReporter


class MyFirstTest(TestCase):
    """My first test case"""
    
    def test_math_operations(self):
        """Test basic math"""
        self.assertEqual(2 + 2, 4)
        self.assert_greater(10, 5)
        self.assert_true(True)
    
    def test_string_operations(self):
        """Test string operations"""
        text = "Hello World"
        self.assert_in("Hello", text)
        self.assert_equal(len(text), 11)
    
    def test_list_operations(self):
        """Test list operations"""
        my_list = [1, 2, 3, 4, 5]
        self.assert_equal(len(my_list), 5)
        self.assert_in(3, my_list)
        self.assert_not_in(10, my_list)


def run_my_tests():
    """Run my tests"""
    suite = TestSuite("My Tests")
    suite.add_test_case(MyFirstTest())
    
    runner = TestRunner()
    runner.add_reporter(RichReporter())
    
    result = runner.run(suite)
    
    print(f"\nMy Test Results:")
    print(f"Total: {result.total_tests}, Passed: {result.passed_tests}")
    print(f"Success Rate: {result.success_rate:.1f}%")
    
    return result


if __name__ == "__main__":
    run_my_tests()
