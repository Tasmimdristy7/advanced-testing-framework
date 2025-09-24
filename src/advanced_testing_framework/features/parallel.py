"""
Parallel test execution capabilities
"""

import asyncio
import multiprocessing
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
from typing import List, Optional, Callable, Any, Dict
from ..core.test_suite import TestSuite
from ..core.test_result import TestSuiteResult, TestResult
from ..core.test_case import TestCase


class ParallelTestRunner:
    """
    Advanced parallel test runner with multiple execution strategies
    """
    
    def __init__(self, 
                 strategy: str = "thread",
                 max_workers: Optional[int] = None,
                 timeout: Optional[float] = None):
        self.strategy = strategy
        self.max_workers = max_workers or multiprocessing.cpu_count()
        self.timeout = timeout
        self._executor = None
    
    def run_tests(self, 
                  test_suite: TestSuite,
                  test_filter: Optional[Callable[[str, str], bool]] = None) -> TestSuiteResult:
        """
        Run tests in parallel using the specified strategy
        
        Args:
            test_suite: Test suite to run
            test_filter: Optional filter function for tests
            
        Returns:
            TestSuiteResult with execution results
        """
        if self.strategy == "thread":
            return self._run_with_threads(test_suite, test_filter)
        elif self.strategy == "process":
            return self._run_with_processes(test_suite, test_filter)
        elif self.strategy == "async":
            return self._run_with_async(test_suite, test_filter)
        else:
            raise ValueError(f"Unknown strategy: {self.strategy}")
    
    def _run_with_threads(self, 
                         test_suite: TestSuite,
                         test_filter: Optional[Callable[[str, str], bool]] = None) -> TestSuiteResult:
        """Run tests using thread pool executor"""
        result = TestSuiteResult(test_suite.name)
        
        # Collect all test tasks
        test_tasks = self._collect_test_tasks(test_suite, test_filter)
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_test = {
                executor.submit(self._run_single_test, test_case, method_name): (test_case, method_name)
                for test_case, method_name in test_tasks
            }
            
            for future in as_completed(future_to_test, timeout=self.timeout):
                try:
                    test_result = future.result()
                    result.add_result(test_result)
                except Exception as e:
                    test_case, method_name = future_to_test[future]
                    error_result = TestResult(
                        test_name=f"{test_case.__class__.__name__}.{method_name}",
                        status=TestResultStatus.ERROR,
                        duration=0.0,
                        error_message=str(e)
                    )
                    result.add_result(error_result)
        
        return result
    
    def _run_with_processes(self, 
                          test_suite: TestSuite,
                          test_filter: Optional[Callable[[str, str], bool]] = None) -> TestSuiteResult:
        """Run tests using process pool executor"""
        result = TestSuiteResult(test_suite.name)
        
        # Collect all test tasks
        test_tasks = self._collect_test_tasks(test_suite, test_filter)
        
        with ProcessPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_test = {
                executor.submit(self._run_single_test_process, test_case, method_name): (test_case, method_name)
                for test_case, method_name in test_tasks
            }
            
            for future in as_completed(future_to_test, timeout=self.timeout):
                try:
                    test_result = future.result()
                    result.add_result(test_result)
                except Exception as e:
                    test_case, method_name = future_to_test[future]
                    error_result = TestResult(
                        test_name=f"{test_case.__class__.__name__}.{method_name}",
                        status=TestResultStatus.ERROR,
                        duration=0.0,
                        error_message=str(e)
                    )
                    result.add_result(error_result)
        
        return result
    
    async def _run_with_async(self, 
                             test_suite: TestSuite,
                             test_filter: Optional[Callable[[str, str], bool]] = None) -> TestSuiteResult:
        """Run tests using async/await"""
        result = TestSuiteResult(test_suite.name)
        
        # Collect all test tasks
        test_tasks = self._collect_test_tasks(test_suite, test_filter)
        
        # Create semaphore to limit concurrent tests
        semaphore = asyncio.Semaphore(self.max_workers)
        
        async def run_test_with_semaphore(test_case, method_name):
            async with semaphore:
                return await self._run_single_test_async(test_case, method_name)
        
        # Run all tests concurrently
        tasks = [run_test_with_semaphore(test_case, method_name) 
                for test_case, method_name in test_tasks]
        
        test_results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for test_result in test_results:
            if isinstance(test_result, Exception):
                error_result = TestResult(
                    test_name="Unknown",
                    status=TestResultStatus.ERROR,
                    duration=0.0,
                    error_message=str(test_result)
                )
                result.add_result(error_result)
            else:
                result.add_result(test_result)
        
        return result
    
    def _collect_test_tasks(self, 
                           test_suite: TestSuite,
                           test_filter: Optional[Callable[[str, str], bool]] = None) -> List[tuple[TestCase, str]]:
        """Collect all test tasks from the test suite"""
        test_tasks = []
        
        for test_case in test_suite.test_cases:
            for method_name in test_case.test_methods:
                if test_filter and not test_filter(test_case.__class__.__name__, method_name):
                    continue
                test_tasks.append((test_case, method_name))
        
        # Add tasks from sub-suites
        for sub_suite in test_suite.sub_suites:
            test_tasks.extend(self._collect_test_tasks(sub_suite, test_filter))
        
        return test_tasks
    
    def _run_single_test(self, test_case: TestCase, method_name: str) -> TestResult:
        """Run a single test (for thread execution)"""
        return test_case.run_test(method_name)
    
    def _run_single_test_process(self, test_case: TestCase, method_name: str) -> TestResult:
        """Run a single test (for process execution)"""
        # Note: This is a simplified version. In practice, you'd need to handle
        # serialization of test cases and results for process execution
        return test_case.run_test(method_name)
    
    async def _run_single_test_async(self, test_case: TestCase, method_name: str) -> TestResult:
        """Run a single test (for async execution)"""
        # Check if the test case is async
        if hasattr(test_case, 'run_test') and asyncio.iscoroutinefunction(test_case.run_test):
            return await test_case.run_test(method_name)
        else:
            # Run sync test in thread pool
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, test_case.run_test, method_name)


class ParallelTestRunnerBuilder:
    """
    Builder for creating parallel test runners
    """
    
    def __init__(self):
        self.strategy = "thread"
        self.max_workers = None
        self.timeout = None
    
    def set_strategy(self, strategy: str) -> 'ParallelTestRunnerBuilder':
        """Set the execution strategy"""
        if strategy not in ["thread", "process", "async"]:
            raise ValueError("Strategy must be 'thread', 'process', or 'async'")
        self.strategy = strategy
        return self
    
    def set_max_workers(self, max_workers: int) -> 'ParallelTestRunnerBuilder':
        """Set maximum number of workers"""
        self.max_workers = max_workers
        return self
    
    def set_timeout(self, timeout: float) -> 'ParallelTestRunnerBuilder':
        """Set timeout for test execution"""
        self.timeout = timeout
        return self
    
    def build(self) -> ParallelTestRunner:
        """Build the parallel test runner"""
        return ParallelTestRunner(
            strategy=self.strategy,
            max_workers=self.max_workers,
            timeout=self.timeout
        )


def create_parallel_runner() -> ParallelTestRunnerBuilder:
    """
    Create a new parallel test runner builder
    
    Returns:
        ParallelTestRunnerBuilder instance
    """
    return ParallelTestRunnerBuilder()
