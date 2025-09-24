"""
Test suite classes for organizing and running multiple tests
"""

from typing import List, Optional, Dict, Any, Iterator, Union
from .test_case import TestCase, AsyncTestCase
from .test_result import TestSuiteResult, TestResult
import time


class TestSuite:
    """
    A collection of test cases and other test suites
    """
    
    def __init__(self, name: Optional[str] = None):
        self.name = name or "TestSuite"
        self.test_cases: List[TestCase] = []
        self.sub_suites: List['TestSuite'] = []
        self.metadata: Dict[str, Any] = {}
    
    def add_test_case(self, test_case: TestCase) -> 'TestSuite':
        """Add a test case to the suite"""
        self.test_cases.append(test_case)
        return self
    
    def add_test_suite(self, test_suite: 'TestSuite') -> 'TestSuite':
        """Add a sub-test suite to the suite"""
        self.sub_suites.append(test_suite)
        return self
    
    def add_test(self, test: Union[TestCase, 'TestSuite']) -> 'TestSuite':
        """Add either a test case or test suite"""
        if isinstance(test, TestCase):
            return self.add_test_case(test)
        elif isinstance(test, TestSuite):
            return self.add_test_suite(test)
        else:
            raise TypeError(f"Expected TestCase or TestSuite, got {type(test)}")
    
    def get_all__test_methods(self) -> List[tuple[str, str]]:
        """
        Get all test methods from all test cases in the suite
        Returns list of (test_case_name, test_method_name) tuples
        """
        _test_methods = []
        
        # Add test methods from test cases
        for test_case in self.test_cases:
            for method_name in test_case._test_methods:
                _test_methods.append((test_case.__class__.__name__, method_name))
        
        # Add test methods from sub-suites
        for sub_suite in self.sub_suites:
            _test_methods.extend(sub_suite.get_all__test_methods())
        
        return _test_methods
    
    def get_test_count(self) -> int:
        """Get total number of test methods in the suite"""
        return len(self.get_all__test_methods())
    
    def run(self, 
            test_filter: Optional[callable] = None,
            parallel: bool = False,
            max_workers: int = 4) -> TestSuiteResult:
        """
        Run all tests in the suite
        
        Args:
            test_filter: Optional function to filter which tests to run
            parallel: Whether to run tests in parallel
            max_workers: Maximum number of parallel workers
        """
        result = TestSuiteResult(self.name)
        result.start_time = time.time()
        
        try:
            if parallel:
                result = self._run_parallel(test_filter, max_workers)
            else:
                result = self._run_sequential(test_filter)
        finally:
            result.end_time = time.time()
        
        return result
    
    async def run_async(self, 
                       test_filter: Optional[callable] = None,
                       parallel: bool = False,
                       max_workers: int = 4) -> TestSuiteResult:
        """
        Run all async tests in the suite
        
        Args:
            test_filter: Optional function to filter which tests to run
            parallel: Whether to run tests in parallel
            max_workers: Maximum number of parallel workers
        """
        result = TestSuiteResult(self.name)
        result.start_time = time.time()
        
        try:
            if parallel:
                result = await self._run_parallel_async(test_filter, max_workers)
            else:
                result = await self._run_sequential_async(test_filter)
        finally:
            result.end_time = time.time()
        
        return result
    
    def _run_sequential(self, test_filter: Optional[callable] = None) -> TestSuiteResult:
        """Run tests sequentially"""
        result = TestSuiteResult(self.name)
        result.start_time = time.time()
        
        # Run test cases
        for test_case in self.test_cases:
            for method_name in test_case._test_methods:
                if test_filter and not test_filter(test_case.__class__.__name__, method_name):
                    continue
                
                test_result = test_case.run_test(method_name)
                result.add_result(test_result)
        
        # Run sub-suites
        for sub_suite in self.sub_suites:
            sub_result = sub_suite.run(test_filter)
            result.test_results.extend(sub_result.test_results)
        
        result.end_time = time.time()
        return result
    
    async def _run_sequential_async(self, test_filter: Optional[callable] = None) -> TestSuiteResult:
        """Run async tests sequentially"""
        result = TestSuiteResult(self.name)
        result.start_time = time.time()
        
        # Run test cases
        for test_case in self.test_cases:
            for method_name in test_case._test_methods:
                if test_filter and not test_filter(test_case.__class__.__name__, method_name):
                    continue
                
                if isinstance(test_case, AsyncTestCase):
                    test_result = await test_case.run_test(method_name)
                else:
                    test_result = test_case.run_test(method_name)
                result.add_result(test_result)
        
        # Run sub-suites
        for sub_suite in self.sub_suites:
            sub_result = await sub_suite.run_async(test_filter)
            result.test_results.extend(sub_result.test_results)
        
        result.end_time = time.time()
        return result
    
    def _run_parallel(self, test_filter: Optional[callable] = None, max_workers: int = 4) -> TestSuiteResult:
        """Run tests in parallel"""
        from concurrent.futures import ThreadPoolExecutor, as_completed
        
        result = TestSuiteResult(self.name)
        result.start_time = time.time()
        
        # Collect all test tasks
        test_tasks = []
        for test_case in self.test_cases:
            for method_name in test_case._test_methods:
                if test_filter and not test_filter(test_case.__class__.__name__, method_name):
                    continue
                test_tasks.append((test_case, method_name))
        
        # Run tests in parallel
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_test = {
                executor.submit(test_case.run_test, method_name): (test_case, method_name)
                for test_case, method_name in test_tasks
            }
            
            for future in as_completed(future_to_test):
                test_result = future.result()
                result.add_result(test_result)
        
        # Run sub-suites (recursively)
        for sub_suite in self.sub_suites:
            sub_result = sub_suite.run(test_filter, parallel=True, max_workers=max_workers)
            result.test_results.extend(sub_result.test_results)
        
        result.end_time = time.time()
        return result
    
    async def _run_parallel_async(self, test_filter: Optional[callable] = None, max_workers: int = 4) -> TestSuiteResult:
        """Run async tests in parallel"""
        import asyncio
        
        result = TestSuiteResult(self.name)
        result.start_time = time.time()
        
        # Collect all test tasks
        test_tasks = []
        for test_case in self.test_cases:
            for method_name in test_case._test_methods:
                if test_filter and not test_filter(test_case.__class__.__name__, method_name):
                    continue
                test_tasks.append((test_case, method_name))
        
        # Create semaphore to limit concurrent tests
        semaphore = asyncio.Semaphore(max_workers)
        
        async def run_test_with_semaphore(test_case, method_name):
            async with semaphore:
                if isinstance(test_case, AsyncTestCase):
                    return await test_case.run_test(method_name)
                else:
                    return test_case.run_test(method_name)
        
        # Run tests in parallel
        tasks = [run_test_with_semaphore(test_case, method_name) for test_case, method_name in test_tasks]
        test_results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Add results
        for test_result in test_results:
            if isinstance(test_result, Exception):
                # Handle exceptions from async execution
                from .test_result import TestResultBuilder
                error_result = TestResultBuilder("async_error").set_error(str(test_result)).build()
                result.add_result(error_result)
            else:
                result.add_result(test_result)
        
        # Run sub-suites (recursively)
        for sub_suite in self.sub_suites:
            sub_result = await sub_suite.run_async(test_filter, parallel=True, max_workers=max_workers)
            result.test_results.extend(sub_result.test_results)
        
        result.end_time = time.time()
        return result
    
    def __iter__(self) -> Iterator[Union[TestCase, 'TestSuite']]:
        """Iterate over all test cases and sub-suites"""
        yield from self.test_cases
        yield from self.sub_suites
    
    def __len__(self) -> int:
        """Get total number of items in the suite"""
        return len(self.test_cases) + len(self.sub_suites)
    
    def __str__(self) -> str:
        """String representation of the suite"""
        return f"TestSuite(name='{self.name}', tests={self.get_test_count()})"
    
    def __repr__(self) -> str:
        """Detailed string representation of the suite"""
        return (f"TestSuite(name='{self.name}', "
                f"test_cases={len(self.test_cases)}, "
                f"sub_suites={len(self.sub_suites)}, "
                f"total_tests={self.get_test_count()})")


class TestSuiteBuilder:
    """
    Builder class for creating test suites
    """
    
    def __init__(self, name: Optional[str] = None):
        self.suite = TestSuite(name)
    
    def add_test_case(self, test_case: TestCase) -> 'TestSuiteBuilder':
        """Add a test case to the suite"""
        self.suite.add_test_case(test_case)
        return self
    
    def add_test_suite(self, test_suite: TestSuite) -> 'TestSuiteBuilder':
        """Add a sub-test suite to the suite"""
        self.suite.add_test_suite(test_suite)
        return self
    
    def add_tests(self, *tests: Union[TestCase, TestSuite]) -> 'TestSuiteBuilder':
        """Add multiple tests to the suite"""
        for test in tests:
            self.suite.add_test(test)
        return self
    
    def set_metadata(self, key: str, value: Any) -> 'TestSuiteBuilder':
        """Set metadata for the suite"""
        self.suite.metadata[key] = value
        return self
    
    def build(self) -> TestSuite:
        """Build the final test suite"""
        return self.suite


def create_test_suite(name: Optional[str] = None) -> TestSuiteBuilder:
    """
    Create a new test suite builder
    
    Args:
        name: Optional name for the test suite
        
    Returns:
        TestSuiteBuilder instance
    """
    return TestSuiteBuilder(name)
