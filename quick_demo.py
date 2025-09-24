"""
Quick demo of the Advanced Testing Framework
"""

from advanced_testing_framework import TestCase, TestSuite, TestRunner
from advanced_testing_framework.features.reporting import RichReporter


class QuickDemo(TestCase):
    """Quick demonstration of framework features"""
    
    def test_assertions(self):
        """Test various assertion methods"""
        # Basic assertions
        self.assertEqual(42, 42)
        self.assert_not_equal(1, 2)
        self.assert_true(True)
        self.assert_false(False)
        
        # Numeric assertions
        self.assert_greater(10, 5)
        self.assert_less(3, 7)
        self.assert_greater_equal(5, 5)
        
        # String and collection assertions
        self.assert_in("test", "testing")
        self.assert_not_in("fail", "success")
        self.assert_is_instance("hello", str)
        self.assert_is_not_none("not None")
        
        print("All assertions passed!")


def run_demo():
    """Run the quick demo"""
    print("Running Advanced Testing Framework Demo")
    print("=" * 50)
    
    suite = TestSuite("Quick Demo")
    suite.add_test_case(QuickDemo())
    
    runner = TestRunner()
    runner.add_reporter(RichReporter())
    
    result = runner.run(suite)
    
    print("\n" + "=" * 50)
    print(f"Demo completed! Success rate: {result.success_rate:.1f}%")
    
    return result


if __name__ == "__main__":
    run_demo()
