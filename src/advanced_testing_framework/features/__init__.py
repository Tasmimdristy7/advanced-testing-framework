"""
Advanced framework features
"""

from .parallel import ParallelTestRunner
from .coverage import CoverageReporter
from .reporting import RichReporter, JSONReporter, XMLReporter

__all__ = [
    "ParallelTestRunner",
    "CoverageReporter", 
    "RichReporter",
    "JSONReporter",
    "XMLReporter",
]
