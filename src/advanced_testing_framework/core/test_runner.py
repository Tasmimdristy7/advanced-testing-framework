"""
Test runner for executing test suites
"""

import time
from typing import List, Optional, Dict, Any, Callable, Union
from .test_suite import TestSuite
from .test_result import TestSuiteResult, TestResult, TestResultStatus
from .test_case import TestCase


class TestRunner:
    """
    Main test runner for executing test suites
    """
    
    def __init__(self, 
                 parallel: bool = False,
                 max_workers: int = 4,
                 verbosity: int = 1,
                 stop_on_failure: bool = False):
        self.parallel = parallel
        self.max_workers = max_workers
        self.verbosity = verbosity
        self.stop_on_failure = stop_on_failure
        self.reporters: List['TestReporter'] = []
        self.filters: List[Callable[[str, str], bool]] = []
    
    def add_reporter(self, reporter: 'TestReporter') -> 'TestRunner':
        """Add a test reporter"""
        self.reporters.append(reporter)
        return self
    
    def add_filter(self, filter_func: Callable[[str, str], bool]) -> 'TestRunner':
        """Add a test filter function"""
        self.filters.append(filter_func)
        return self
    
    def run(self, test_suite: TestSuite) -> TestSuiteResult:
        """
        Run a test suite
        
        Args:
            test_suite: The test suite to run
            
        Returns:
            TestSuiteResult with execution results
        """
        # Apply filters
        def combined_filter(test_case_name: str, test_method: str) -> bool:
            return all(filter_func(test_case_name, test_method) for filter_func in self.filters)
        
        # Notify reporters of test start
        for reporter in self.reporters:
            reporter.on_test_suite_start(test_suite)
        
        # Run the test suite
        result = test_suite.run(
            test_filter=combined_filter if self.filters else None,
            parallel=self.parallel,
            max_workers=self.max_workers
        )
        
        # Notify reporters of test completion
        for reporter in self.reporters:
            reporter.on_test_suite_complete(result)
        
        return result
    
    async def run_async(self, test_suite: TestSuite) -> TestSuiteResult:
        """
        Run an async test suite
        
        Args:
            test_suite: The test suite to run
            
        Returns:
            TestSuiteResult with execution results
        """
        # Apply filters
        def combined_filter(test_case_name: str, test_method: str) -> bool:
            return all(filter_func(test_case_name, test_method) for filter_func in self.filters)
        
        # Notify reporters of test start
        for reporter in self.reporters:
            reporter.on_test_suite_start(test_suite)
        
        # Run the test suite
        result = await test_suite.run_async(
            test_filter=combined_filter if self.filters else None,
            parallel=self.parallel,
            max_workers=self.max_workers
        )
        
        # Notify reporters of test completion
        for reporter in self.reporters:
            reporter.on_test_suite_complete(result)
        
        return result
    
    def run_tests(self, *tests: Union[TestCase, TestSuite]) -> TestSuiteResult:
        """
        Run multiple tests by creating a temporary suite
        
        Args:
            *tests: Test cases or test suites to run
            
        Returns:
            TestSuiteResult with execution results
        """
        suite = TestSuite("Temporary Suite")
        for test in tests:
            suite.add_test(test)
        
        return self.run(suite)
    
    def run_test_case(self, test_case: TestCase) -> TestSuiteResult:
        """
        Run a single test case
        
        Args:
            test_case: The test case to run
            
        Returns:
            TestSuiteResult with execution results
        """
        suite = TestSuite(f"{test_case.__class__.__name__} Suite")
        suite.add_test_case(test_case)
        
        return self.run(suite)
    
    def run_test_method(self, test_case: TestCase, method_name: str) -> TestResult:
        """
        Run a single test method
        
        Args:
            test_case: The test case containing the method
            method_name: Name of the test method to run
            
        Returns:
            TestResult with execution result
        """
        return test_case.run_test(method_name)


class TestReporter:
    """
    Base class for test reporters
    """
    
    def on_test_suite_start(self, test_suite: TestSuite) -> None:
        """Called when a test suite starts running"""
        pass
    
    def on_test_suite_complete(self, result: TestSuiteResult) -> None:
        """Called when a test suite completes"""
        pass
    
    def on_test_start(self, test_name: str) -> None:
        """Called when a test starts running"""
        pass
    
    def on_test_complete(self, result: TestResult) -> None:
        """Called when a test completes"""
        pass


class TestRunnerBuilder:
    """
    Builder class for creating test runners
    """
    
    def __init__(self):
        self.parallel = False
        self.max_workers = 4
        self.verbosity = 1
        self.stop_on_failure = False
        self.reporters: List[TestReporter] = []
        self.filters: List[Callable[[str, str], bool]] = []
    
    def set_parallel(self, parallel: bool = True, max_workers: int = 4) -> 'TestRunnerBuilder':
        """Enable parallel test execution"""
        self.parallel = parallel
        self.max_workers = max_workers
        return self
    
    def set_verbosity(self, verbosity: int) -> 'TestRunnerBuilder':
        """Set verbosity level"""
        self.verbosity = verbosity
        return self
    
    def set_stop_on_failure(self, stop_on_failure: bool = True) -> 'TestRunnerBuilder':
        """Set whether to stop on first failure"""
        self.stop_on_failure = stop_on_failure
        return self
    
    def add_reporter(self, reporter: TestReporter) -> 'TestRunnerBuilder':
        """Add a test reporter"""
        self.reporters.append(reporter)
        return self
    
    def add_filter(self, filter_func: Callable[[str, str], bool]) -> 'TestRunnerBuilder':
        """Add a test filter"""
        self.filters.append(filter_func)
        return self
    
    def build(self) -> TestRunner:
        """Build the test runner"""
        runner = TestRunner(
            parallel=self.parallel,
            max_workers=self.max_workers,
            verbosity=self.verbosity,
            stop_on_failure=self.stop_on_failure
        )
        
        for reporter in self.reporters:
            runner.add_reporter(reporter)
        
        for filter_func in self.filters:
            runner.add_filter(filter_func)
        
        return runner


def create_test_runner() -> TestRunnerBuilder:
    """
    Create a new test runner builder
    
    Returns:
        TestRunnerBuilder instance
    """
    return TestRunnerBuilder()
