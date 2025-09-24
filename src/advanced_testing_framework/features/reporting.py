"""
Advanced reporting capabilities
"""

import json
import xml.etree.ElementTree as ET
from typing import Dict, Any, Optional, List
from datetime import datetime
from ..core.test_result import TestSuiteResult, TestResult, TestResultStatus
from ..core.test_suite import TestSuite
from ..core.test_runner import TestReporter


class RichReporter(TestReporter):
    """
    Rich console reporter with colored output and progress indicators
    """
    
    def __init__(self, 
                 show_progress: bool = True,
                 show_timing: bool = True,
                 show_coverage: bool = False):
        self.show_progress = show_progress
        self.show_timing = show_timing
        self.show_coverage = show_coverage
        self._test_count = 0
        self._current_test = 0
        self._start_time = None
    
    def on_test_suite_start(self, test_suite: TestSuite) -> None:
        """Called when test suite starts"""
        self._start_time = datetime.now()
        self._test_count = test_suite.get_test_count()
        self._current_test = 0
        
        print(f"\nRunning {self._test_count} tests in '{test_suite.name}'")
        print("=" * 60)
    
    def on_test_suite_complete(self, result: TestSuiteResult) -> None:
        """Called when test suite completes"""
        duration = result.duration
        success_rate = result.success_rate
        
        print("\n" + "=" * 60)
        print("TEST RESULTS")
        print("=" * 60)
        
        # Summary statistics
        print(f"Total Tests: {result.total_tests}")
        print(f"Passed: {result.passed_tests}")
        print(f"Failed: {result.failed_tests}")
        print(f"Errors: {result.error_tests}")
        print(f"Skipped: {result.skipped_tests}")
        print(f"Success Rate: {success_rate:.1f}%")
        print(f"Duration: {duration:.2f}s")
        
        # Show failures and errors
        if result.failed_tests > 0 or result.error_tests > 0:
            print("\nFAILURES AND ERRORS:")
            print("-" * 40)
            
            for test_result in result.get_failures() + result.get_errors():
                print(f"\nFAILED: {test_result.test_name}")
                print(f"   Status: {test_result.status.value}")
                print(f"   Duration: {test_result.duration:.3f}s")
                if test_result.error_message:
                    print(f"   Message: {test_result.error_message}")
                if test_result.error_traceback:
                    print(f"   Traceback:\n{test_result.error_traceback}")
        
        # Final status
        if result.failed_tests == 0 and result.error_tests == 0:
            print(f"\nAll tests passed! ({result.passed_tests} tests)")
        else:
            print(f"\n{result.failed_tests + result.error_tests} test(s) failed")
    
    def on_test_start(self, test_name: str) -> None:
        """Called when a test starts"""
        self._current_test += 1
        if self.show_progress:
            progress = (self._current_test / self._test_count) * 100
            print(f"[{self._current_test}/{self._test_count}] {progress:.1f}% - {test_name}")
    
    def on_test_complete(self, result: TestResult) -> None:
        """Called when a test completes"""
        status_text = {
            TestResultStatus.PASSED: "PASS",
            TestResultStatus.FAILED: "FAIL",
            TestResultStatus.ERROR: "ERROR",
            TestResultStatus.SKIPPED: "SKIP"
        }.get(result.status, "UNKNOWN")
        
        if self.show_timing:
            print(f"  {status_text}: {result.test_name} ({result.duration:.3f}s)")
        else:
            print(f"  {status_text}: {result.test_name}")


class JSONReporter(TestReporter):
    """
    JSON reporter for programmatic consumption
    """
    
    def __init__(self, output_file: Optional[str] = None):
        self.output_file = output_file
        self.results = []
    
    def on_test_suite_start(self, test_suite: TestSuite) -> None:
        """Called when test suite starts"""
        self.results = []
    
    def on_test_suite_complete(self, result: TestSuiteResult) -> None:
        """Called when test suite completes"""
        report = {
            "suite_name": result.suite_name,
            "start_time": result.start_time,
            "end_time": result.end_time,
            "duration": result.duration,
            "summary": {
                "total_tests": result.total_tests,
                "passed_tests": result.passed_tests,
                "failed_tests": result.failed_tests,
                "error_tests": result.error_tests,
                "skipped_tests": result.skipped_tests,
                "success_rate": result.success_rate
            },
            "test_results": [
                {
                    "test_name": tr.test_name,
                    "status": tr.status.value,
                    "duration": tr.duration,
                    "error_message": tr.error_message,
                    "error_traceback": tr.error_traceback,
                    "metadata": tr.metadata
                }
                for tr in result.test_results
            ]
        }
        
        json_output = json.dumps(report, indent=2, default=str)
        
        if self.output_file:
            with open(self.output_file, 'w') as f:
                f.write(json_output)
        else:
            print(json_output)
    
    def on_test_start(self, test_name: str) -> None:
        """Called when a test starts"""
        pass
    
    def on_test_complete(self, result: TestResult) -> None:
        """Called when a test completes"""
        pass


class XMLReporter(TestReporter):
    """
    XML reporter for JUnit-compatible output
    """
    
    def __init__(self, output_file: Optional[str] = None):
        self.output_file = output_file
        self.root = None
        self.suite_element = None
    
    def on_test_suite_start(self, test_suite: TestSuite) -> None:
        """Called when test suite starts"""
        self.root = ET.Element("testsuites")
        self.suite_element = ET.SubElement(self.root, "testsuite")
        self.suite_element.set("name", test_suite.name)
        self.suite_element.set("tests", str(test_suite.get_test_count()))
    
    def on_test_suite_complete(self, result: TestSuiteResult) -> None:
        """Called when test suite completes"""
        if self.suite_element is not None:
            self.suite_element.set("time", str(result.duration))
            self.suite_element.set("failures", str(result.failed_tests))
            self.suite_element.set("errors", str(result.error_tests))
            self.suite_element.set("skipped", str(result.skipped_tests))
        
        xml_output = ET.tostring(self.root, encoding='unicode')
        
        if self.output_file:
            with open(self.output_file, 'w') as f:
                f.write(xml_output)
        else:
            print(xml_output)
    
    def on_test_start(self, test_name: str) -> None:
        """Called when a test starts"""
        pass
    
    def on_test_complete(self, result: TestResult) -> None:
        """Called when a test completes"""
        if self.suite_element is not None:
            test_element = ET.SubElement(self.suite_element, "testcase")
            test_element.set("name", result.test_name)
            test_element.set("time", str(result.duration))
            
            if result.is_failure:
                failure_element = ET.SubElement(test_element, "failure")
                failure_element.set("message", result.error_message or "")
                if result.error_traceback:
                    failure_element.text = result.error_traceback
            elif result.is_error:
                error_element = ET.SubElement(test_element, "error")
                error_element.set("message", result.error_message or "")
                if result.error_traceback:
                    error_element.text = result.error_traceback
            elif result.is_skipped:
                skipped_element = ET.SubElement(test_element, "skipped")
                if result.error_message:
                    skipped_element.set("message", result.error_message)


class HTMLReporter(TestReporter):
    """
    HTML reporter for web-based test results
    """
    
    def __init__(self, output_file: str = "test_results.html", title: str = "Test Results"):
        self.output_file = output_file
        self.title = title
        self.results = []
    
    def on_test_suite_start(self, test_suite: TestSuite) -> None:
        """Called when test suite starts"""
        self.results = []
    
    def on_test_suite_complete(self, result: TestSuiteResult) -> None:
        """Called when test suite completes"""
        html = self._generate_html(result)
        
        with open(self.output_file, 'w') as f:
            f.write(html)
        
        print(f"HTML report generated: {self.output_file}")
    
    def _generate_html(self, result: TestSuiteResult) -> str:
        """Generate HTML report"""
        status_color = {
            TestResultStatus.PASSED: "#28a745",
            TestResultStatus.FAILED: "#dc3545", 
            TestResultStatus.ERROR: "#fd7e14",
            TestResultStatus.SKIPPED: "#6c757d"
        }
        
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>{self.title}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .summary {{ background: #f8f9fa; padding: 20px; border-radius: 5px; margin-bottom: 20px; }}
        .test-result {{ margin: 10px 0; padding: 10px; border-radius: 3px; }}
        .passed {{ background: #d4edda; border-left: 4px solid #28a745; }}
        .failed {{ background: #f8d7da; border-left: 4px solid #dc3545; }}
        .error {{ background: #fff3cd; border-left: 4px solid #fd7e14; }}
        .skipped {{ background: #e2e3e5; border-left: 4px solid #6c757d; }}
        .details {{ margin-top: 10px; font-family: monospace; white-space: pre-wrap; }}
    </style>
</head>
<body>
    <h1>{self.title}</h1>
    
    <div class="summary">
        <h2>Summary</h2>
        <p><strong>Total Tests:</strong> {result.total_tests}</p>
        <p><strong>Passed:</strong> {result.passed_tests}</p>
        <p><strong>Failed:</strong> {result.failed_tests}</p>
        <p><strong>Errors:</strong> {result.error_tests}</p>
        <p><strong>Skipped:</strong> {result.skipped_tests}</p>
        <p><strong>Success Rate:</strong> {result.success_rate:.1f}%</p>
        <p><strong>Duration:</strong> {result.duration:.2f}s</p>
    </div>
    
    <h2>Test Results</h2>
"""
        
        for test_result in result.test_results:
            status_class = test_result.status.value
            html += f"""
    <div class="test-result {status_class}">
        <h3>{test_result.test_name}</h3>
        <p><strong>Status:</strong> {test_result.status.value}</p>
        <p><strong>Duration:</strong> {test_result.duration:.3f}s</p>
"""
            
            if test_result.error_message:
                html += f"<p><strong>Message:</strong> {test_result.error_message}</p>"
            
            if test_result.error_traceback:
                html += f'<div class="details">{test_result.error_traceback}</div>'
            
            html += "</div>"
        
        html += """
</body>
</html>
"""
        return html
    
    def on_test_start(self, test_name: str) -> None:
        """Called when a test starts"""
        pass
    
    def on_test_complete(self, result: TestResult) -> None:
        """Called when a test completes"""
        pass
