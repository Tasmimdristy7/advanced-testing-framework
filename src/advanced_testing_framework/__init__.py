"""
Advanced Testing Framework - A comprehensive Python testing framework
"""

__version__ = "1.0.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

# Core framework imports
from .core.test_case import TestCase, AsyncTestCase
from .core.test_suite import TestSuite
from .core.test_runner import TestRunner
from .core.test_result import TestResult, TestResultStatus
from .core.assertions import AssertionError, assert_that

# Advanced features
from .features.parallel import ParallelTestRunner
from .features.coverage import CoverageReporter
from .features.reporting import RichReporter, JSONReporter, XMLReporter

# Specialized test cases
from .specialized.database import DatabaseTestCase, SQLiteTestCase
from .specialized.api import APITestCase
from .specialized.web import WebTestCase

# Configuration
from .config import Config, load_config

# CLI
from .cli import main

__all__ = [
    # Core
    "TestCase",
    "AsyncTestCase", 
    "TestSuite",
    "TestRunner",
    "TestResult",
    "TestResultStatus",
    "AssertionError",
    "assert_that",
    
    # Advanced features
    "ParallelTestRunner",
    "CoverageReporter",
    "RichReporter",
    "JSONReporter", 
    "XMLReporter",
    
    # Specialized
    "DatabaseTestCase",
    "SQLiteTestCase",
    "APITestCase",
    "WebTestCase",
    
    # Configuration
    "Config",
    "load_config",
    
    # CLI
    "main",
]
