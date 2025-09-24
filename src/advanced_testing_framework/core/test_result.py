"""
Test result classes and status enums
"""

from enum import Enum
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
import time
import traceback


class TestResultStatus(Enum):
    """Test result status enumeration"""
    PASSED = "passed"
    FAILED = "failed"
    ERROR = "error"
    SKIPPED = "skipped"
    PENDING = "pending"


@dataclass
class TestResult:
    """Represents the result of a single test execution"""
    
    test_name: str
    status: TestResultStatus
    duration: float
    error_message: Optional[str] = None
    error_traceback: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def is_successful(self) -> bool:
        """Check if the test was successful"""
        return self.status == TestResultStatus.PASSED
    
    @property
    def is_failure(self) -> bool:
        """Check if the test failed"""
        return self.status == TestResultStatus.FAILED
    
    @property
    def is_error(self) -> bool:
        """Check if the test had an error"""
        return self.status == TestResultStatus.ERROR
    
    @property
    def is_skipped(self) -> bool:
        """Check if the test was skipped"""
        return self.status == TestResultStatus.SKIPPED


@dataclass
class TestSuiteResult:
    """Represents the result of a test suite execution"""
    
    suite_name: str
    test_results: List[TestResult] = field(default_factory=list)
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    
    @property
    def duration(self) -> float:
        """Total duration of the test suite"""
        if self.start_time and self.end_time:
            return self.end_time - self.start_time
        return 0.0
    
    @property
    def total_tests(self) -> int:
        """Total number of tests"""
        return len(self.test_results)
    
    @property
    def passed_tests(self) -> int:
        """Number of passed tests"""
        return sum(1 for result in self.test_results if result.is_successful)
    
    @property
    def failed_tests(self) -> int:
        """Number of failed tests"""
        return sum(1 for result in self.test_results if result.is_failure)
    
    @property
    def error_tests(self) -> int:
        """Number of error tests"""
        return sum(1 for result in self.test_results if result.is_error)
    
    @property
    def skipped_tests(self) -> int:
        """Number of skipped tests"""
        return sum(1 for result in self.test_results if result.is_skipped)
    
    @property
    def success_rate(self) -> float:
        """Success rate as a percentage"""
        if self.total_tests == 0:
            return 0.0
        return (self.passed_tests / self.total_tests) * 100
    
    def add_result(self, result: TestResult) -> None:
        """Add a test result to the suite"""
        self.test_results.append(result)
    
    def get_failures(self) -> List[TestResult]:
        """Get all failed test results"""
        return [result for result in self.test_results if result.is_failure]
    
    def get_errors(self) -> List[TestResult]:
        """Get all error test results"""
        return [result for result in self.test_results if result.is_error]
    
    def get_skipped(self) -> List[TestResult]:
        """Get all skipped test results"""
        return [result for result in self.test_results if result.is_skipped]


class TestResultBuilder:
    """Builder class for creating test results"""
    
    def __init__(self, test_name: str):
        self.test_name = test_name
        self.start_time = time.time()
        self.status = TestResultStatus.PENDING
        self.error_message = None
        self.error_traceback = None
        self.metadata = {}
    
    def set_success(self) -> 'TestResultBuilder':
        """Mark the test as successful"""
        self.status = TestResultStatus.PASSED
        return self
    
    def set_failure(self, message: str, traceback_str: Optional[str] = None) -> 'TestResultBuilder':
        """Mark the test as failed"""
        self.status = TestResultStatus.FAILED
        self.error_message = message
        self.error_traceback = traceback_str
        return self
    
    def set_error(self, message: str, traceback_str: Optional[str] = None) -> 'TestResultBuilder':
        """Mark the test as error"""
        self.status = TestResultStatus.ERROR
        self.error_message = message
        self.error_traceback = traceback_str
        return self
    
    def set_skipped(self, reason: Optional[str] = None) -> 'TestResultBuilder':
        """Mark the test as skipped"""
        self.status = TestResultStatus.SKIPPED
        if reason:
            self.error_message = reason
        return self
    
    def add_metadata(self, key: str, value: Any) -> 'TestResultBuilder':
        """Add metadata to the test result"""
        self.metadata[key] = value
        return self
    
    def build(self) -> TestResult:
        """Build the final test result"""
        end_time = time.time()
        duration = end_time - self.start_time
        
        return TestResult(
            test_name=self.test_name,
            status=self.status,
            duration=duration,
            error_message=self.error_message,
            error_traceback=self.error_traceback,
            metadata=self.metadata
        )
