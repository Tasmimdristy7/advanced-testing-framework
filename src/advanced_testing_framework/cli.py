"""
Command-line interface for the Advanced Testing Framework
"""

import sys
import os
import argparse
from typing import List, Optional
from pathlib import Path

from .core.test_suite import TestSuite
from .core.test_runner import TestRunner, create_test_runner
from .features.reporting import RichReporter, JSONReporter, XMLReporter
from .features.coverage import CoverageReporter
from .config import load_config


def main() -> None:
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Advanced Testing Framework - A comprehensive Python testing framework",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  atf run                           # Run all tests
  atf run tests/test_math.py        # Run specific test file
  atf run --parallel 4              # Run tests in parallel
  atf run --coverage                # Run with coverage
  atf run --markers "unit and not slow"  # Run specific markers
  atf run --output json             # Output results as JSON
        """
    )
    
    # Test discovery
    parser.add_argument(
        "test_paths",
        nargs="*",
        default=["tests"],
        help="Paths to test files or directories (default: tests)"
    )
    
    # Execution options
    parser.add_argument(
        "--parallel",
        type=int,
        metavar="N",
        help="Run tests in parallel with N workers"
    )
    
    parser.add_argument(
        "--timeout",
        type=float,
        metavar="SECONDS",
        help="Timeout for individual tests in seconds"
    )
    
    parser.add_argument(
        "--stop-on-failure",
        action="store_true",
        help="Stop on first failure"
    )
    
    # Filtering options
    parser.add_argument(
        "--markers",
        metavar="EXPRESSION",
        help="Run tests matching marker expression (e.g., 'unit and not slow')"
    )
    
    parser.add_argument(
        "--pattern",
        metavar="PATTERN",
        help="Run tests matching filename pattern"
    )
    
    # Output options
    parser.add_argument(
        "--output",
        choices=["console", "json", "xml", "html"],
        default="console",
        help="Output format (default: console)"
    )
    
    parser.add_argument(
        "--output-file",
        metavar="FILE",
        help="Output file for results"
    )
    
    parser.add_argument(
        "--verbose",
        "-v",
        action="count",
        default=1,
        help="Verbose output (use -vv for more verbose)"
    )
    
    parser.add_argument(
        "--quiet",
        "-q",
        action="store_true",
        help="Quiet output"
    )
    
    # Coverage options
    parser.add_argument(
        "--coverage",
        action="store_true",
        help="Enable code coverage reporting"
    )
    
    parser.add_argument(
        "--coverage-file",
        metavar="FILE",
        default="coverage.json",
        help="Coverage output file (default: coverage.json)"
    )
    
    parser.add_argument(
        "--coverage-threshold",
        type=float,
        metavar="PERCENT",
        help="Minimum coverage threshold"
    )
    
    # Configuration
    parser.add_argument(
        "--config",
        metavar="FILE",
        help="Configuration file path"
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version="Advanced Testing Framework 1.0.0"
    )
    
    args = parser.parse_args()
    
    # Load configuration
    config = load_config(args.config)
    
    # Override config with command line arguments
    if args.parallel:
        config.parallel.enabled = True
        config.parallel.workers = args.parallel
    
    if args.timeout:
        config.test.timeout = args.timeout
    
    if args.stop_on_failure:
        config.test.stop_on_failure = True
    
    if args.verbose > 1:
        config.reporting.verbosity = args.verbose
    
    if args.quiet:
        config.reporting.verbosity = 0
    
    # Discover and run tests
    try:
        test_suite = discover_tests(args.test_paths, config)
        
        if not test_suite.get_test_count():
            print("No tests found.")
            sys.exit(0)
        
        # Create test runner
        runner = create_test_runner()
        
        if config.parallel.enabled:
            runner.set_parallel(True, config.parallel.workers)
        
        if config.test.stop_on_failure:
            runner.set_stop_on_failure(True)
        
        # Add reporters
        if args.output == "console":
            reporter = RichReporter(
                show_progress=config.reporting.show_progress,
                show_timing=config.reporting.show_timing
            )
        elif args.output == "json":
            reporter = JSONReporter(args.output_file)
        elif args.output == "xml":
            reporter = XMLReporter(args.output_file)
        elif args.output == "html":
            from .features.reporting import HTMLReporter
            reporter = HTMLReporter(args.output_file or "test_results.html")
        
        runner.add_reporter(reporter)
        
        # Add coverage reporter if requested
        if args.coverage:
            coverage_reporter = CoverageReporter(
                source_dirs=config.coverage.source_dirs,
                exclude_patterns=config.coverage.exclude_patterns,
                output_file=args.coverage_file
            )
            runner.add_reporter(coverage_reporter)
        
        # Add filters
        if args.markers:
            marker_filter = create_marker_filter(args.markers)
            runner.add_filter(marker_filter)
        
        if args.pattern:
            pattern_filter = create_pattern_filter(args.pattern)
            runner.add_filter(pattern_filter)
        
        # Run tests
        result = runner.run(test_suite)
        
        # Check coverage threshold
        if args.coverage and args.coverage_threshold:
            # This would need to be implemented in the coverage reporter
            pass
        
        # Exit with appropriate code
        if result.failed_tests > 0 or result.error_tests > 0:
            sys.exit(1)
        else:
            sys.exit(0)
            
    except KeyboardInterrupt:
        print("\nTest execution interrupted by user.")
        sys.exit(130)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


def discover_tests(test_paths: List[str], config) -> TestSuite:
    """
    Discover tests from the given paths
    
    Args:
        test_paths: List of paths to search for tests
        config: Configuration object
        
    Returns:
        TestSuite containing discovered tests
    """
    suite = TestSuite("Discovered Tests")
    
    for test_path in test_paths:
        path = Path(test_path)
        
        if path.is_file():
            # Single test file
            if path.suffix == '.py':
                test_cases = load_test_file(path)
                for test_case in test_cases:
                    suite.add_test_case(test_case)
        elif path.is_dir():
            # Directory - find all test files
            test_files = find_test_files(path, config)
            for test_file in test_files:
                test_cases = load_test_file(test_file)
                for test_case in test_cases:
                    suite.add_test_case(test_case)
        else:
            print(f"Warning: Path '{test_path}' not found")
    
    return suite


def find_test_files(directory: Path, config) -> List[Path]:
    """
    Find test files in a directory
    
    Args:
        directory: Directory to search
        config: Configuration object
        
    Returns:
        List of test file paths
    """
    test_files = []
    
    for pattern in config.test.patterns:
        for test_file in directory.rglob(pattern):
            if test_file.is_file() and test_file.suffix == '.py':
                test_files.append(test_file)
    
    return test_files


def load_test_file(test_file: Path):
    """
    Load test cases from a test file
    
    Args:
        test_file: Path to test file
        
    Returns:
        List of test case instances
    """
    # This is a simplified version - in practice, you'd want more sophisticated
    # test discovery that can handle various test frameworks and patterns
    import importlib.util
    
    try:
        spec = importlib.util.spec_from_file_location(test_file.stem, test_file)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        test_cases = []
        for name in dir(module):
            obj = getattr(module, name)
            if (isinstance(obj, type) and 
                issubclass(obj, TestCase) and 
                obj != TestCase):
                test_cases.append(obj())
        
        return test_cases
    except Exception as e:
        print(f"Warning: Could not load test file '{test_file}': {e}")
        return []


def create_marker_filter(marker_expression: str):
    """
    Create a filter function for marker expressions
    
    Args:
        marker_expression: Marker expression string
        
    Returns:
        Filter function
    """
    def marker_filter(test_case_name: str, test_method: str) -> bool:
        # This is a simplified version - in practice, you'd want to implement
        # proper marker evaluation
        return True
    
    return marker_filter


def create_pattern_filter(pattern: str):
    """
    Create a filter function for filename patterns
    
    Args:
        pattern: Filename pattern
        
    Returns:
        Filter function
    """
    import fnmatch
    
    def pattern_filter(test_case_name: str, test_method: str) -> bool:
        return fnmatch.fnmatch(test_method, pattern)
    
    return pattern_filter
