"""
Code coverage reporting capabilities
"""

import ast
import sys
import os
from typing import Dict, List, Set, Optional, Any
from ..core.test_result import TestSuiteResult, TestResult
from ..core.test_suite import TestSuite
from ..core.test_runner import TestReporter


class CoverageReporter(TestReporter):
    """
    Code coverage reporter that tracks which lines of code are executed during tests
    """
    
    def __init__(self, 
                 source_dirs: List[str] = None,
                 exclude_patterns: List[str] = None,
                 output_file: Optional[str] = None):
        self.source_dirs = source_dirs or ["src", "lib"]
        self.exclude_patterns = exclude_patterns or [
            "*/test*",
            "*/tests/*",
            "*/__pycache__/*",
            "*/venv/*",
            "*/env/*"
        ]
        self.output_file = output_file
        self.coverage_data: Dict[str, Set[int]] = {}
        self.original_trace = None
        self._setup_tracing()
    
    def _setup_tracing(self) -> None:
        """Setup line tracing for coverage collection"""
        self.original_trace = sys.gettrace()
    
    def start_coverage(self) -> None:
        """Start collecting coverage data"""
        sys.settrace(self._trace_calls)
    
    def stop_coverage(self) -> None:
        """Stop collecting coverage data"""
        sys.settrace(self.original_trace)
    
    def _trace_calls(self, frame, event, arg):
        """Trace function calls to collect coverage data"""
        if event == 'line':
            filename = frame.f_code.co_filename
            lineno = frame.f_lineno
            
            # Only track files in source directories
            if self._should_track_file(filename):
                if filename not in self.coverage_data:
                    self.coverage_data[filename] = set()
                self.coverage_data[filename].add(lineno)
        
        return self._trace_calls
    
    def _should_track_file(self, filename: str) -> bool:
        """Check if a file should be tracked for coverage"""
        # Skip non-Python files
        if not filename.endswith('.py'):
            return False
        
        # Skip files in excluded patterns
        for pattern in self.exclude_patterns:
            if self._matches_pattern(filename, pattern):
                return False
        
        # Only track files in source directories
        for source_dir in self.source_dirs:
            if filename.startswith(os.path.abspath(source_dir)):
                return True
        
        return False
    
    def _matches_pattern(self, filename: str, pattern: str) -> bool:
        """Check if filename matches exclusion pattern"""
        import fnmatch
        return fnmatch.fnmatch(filename, pattern)
    
    def on_test_suite_start(self, test_suite: TestSuite) -> None:
        """Called when test suite starts"""
        self.start_coverage()
        self.coverage_data.clear()
    
    def on_test_suite_complete(self, result: TestSuiteResult) -> None:
        """Called when test suite completes"""
        self.stop_coverage()
        
        coverage_report = self._generate_coverage_report()
        
        if self.output_file:
            self._save_coverage_report(coverage_report)
        else:
            self._print_coverage_report(coverage_report)
    
    def _generate_coverage_report(self) -> Dict[str, Any]:
        """Generate comprehensive coverage report"""
        total_lines = 0
        covered_lines = 0
        file_coverage = {}
        
        for filename, covered_line_numbers in self.coverage_data.items():
            try:
                with open(filename, 'r') as f:
                    lines = f.readlines()
                
                # Count executable lines (non-empty, non-comment lines)
                executable_lines = []
                for i, line in enumerate(lines, 1):
                    stripped = line.strip()
                    if stripped and not stripped.startswith('#'):
                        executable_lines.append(i)
                
                total_file_lines = len(executable_lines)
                covered_file_lines = len([line for line in executable_lines if line in covered_line_numbers])
                
                file_coverage[filename] = {
                    'total_lines': total_file_lines,
                    'covered_lines': covered_file_lines,
                    'coverage_percentage': (covered_file_lines / total_file_lines * 100) if total_file_lines > 0 else 0,
                    'covered_line_numbers': sorted(covered_line_numbers),
                    'missing_line_numbers': sorted(set(executable_lines) - covered_line_numbers)
                }
                
                total_lines += total_file_lines
                covered_lines += covered_file_lines
                
            except Exception as e:
                print(f"Warning: Could not analyze {filename}: {e}")
        
        overall_coverage = (covered_lines / total_lines * 100) if total_lines > 0 else 0
        
        return {
            'overall_coverage': overall_coverage,
            'total_lines': total_lines,
            'covered_lines': covered_lines,
            'file_coverage': file_coverage
        }
    
    def _save_coverage_report(self, coverage_report: Dict[str, Any]) -> None:
        """Save coverage report to file"""
        import json
        
        with open(self.output_file, 'w') as f:
            json.dump(coverage_report, f, indent=2)
        
        print(f"Coverage report saved to: {self.output_file}")
    
    def _print_coverage_report(self, coverage_report: Dict[str, Any]) -> None:
        """Print coverage report to console"""
        print("\n" + "=" * 60)
        print("CODE COVERAGE REPORT")
        print("=" * 60)
        
        print(f"Overall Coverage: {coverage_report['overall_coverage']:.1f}%")
        print(f"Total Lines: {coverage_report['total_lines']}")
        print(f"Covered Lines: {coverage_report['covered_lines']}")
        
        print("\nFile Coverage:")
        print("-" * 40)
        
        for filename, file_data in coverage_report['file_coverage'].items():
            coverage_pct = file_data['coverage_percentage']
            status_text = "GOOD" if coverage_pct >= 80 else "WARN" if coverage_pct >= 60 else "POOR"
            
            print(f"{status_text}: {os.path.basename(filename)}: {coverage_pct:.1f}% "
                  f"({file_data['covered_lines']}/{file_data['total_lines']})")
    
    def on_test_start(self, test_name: str) -> None:
        """Called when a test starts"""
        pass
    
    def on_test_complete(self, result: TestResult) -> None:
        """Called when a test completes"""
        pass


class CoverageAnalyzer:
    """
    Advanced coverage analysis tools
    """
    
    def __init__(self, coverage_data: Dict[str, Set[int]]):
        self.coverage_data = coverage_data
    
    def get_least_covered_functions(self, min_coverage: float = 50.0) -> List[Dict[str, Any]]:
        """Find functions with coverage below threshold"""
        least_covered = []
        
        for filename, covered_lines in self.coverage_data.items():
            try:
                with open(filename, 'r') as f:
                    source = f.read()
                
                tree = ast.parse(source)
                
                for node in ast.walk(tree):
                    if isinstance(node, ast.FunctionDef):
                        func_lines = list(range(node.lineno, node.end_lineno + 1))
                        covered_func_lines = [line for line in func_lines if line in covered_lines]
                        coverage_pct = (len(covered_func_lines) / len(func_lines)) * 100
                        
                        if coverage_pct < min_coverage:
                            least_covered.append({
                                'filename': filename,
                                'function_name': node.name,
                                'line_number': node.lineno,
                                'coverage_percentage': coverage_pct,
                                'total_lines': len(func_lines),
                                'covered_lines': len(covered_func_lines)
                            })
            except Exception as e:
                print(f"Warning: Could not analyze {filename}: {e}")
        
        return sorted(least_covered, key=lambda x: x['coverage_percentage'])
    
    def get_missing_branches(self) -> List[Dict[str, Any]]:
        """Find uncovered code branches"""
        missing_branches = []
        
        for filename, covered_lines in self.coverage_data.items():
            try:
                with open(filename, 'r') as f:
                    source = f.read()
                
                tree = ast.parse(source)
                
                for node in ast.walk(tree):
                    if isinstance(node, (ast.If, ast.While, ast.For)):
                        # Check if both branches are covered
                        if hasattr(node, 'orelse') and node.orelse:
                            else_lines = list(range(node.orelse[0].lineno, node.orelse[-1].end_lineno + 1))
                            covered_else_lines = [line for line in else_lines if line in covered_lines]
                            
                            if not covered_else_lines:
                                missing_branches.append({
                                    'filename': filename,
                                    'line_number': node.lineno,
                                    'type': 'else_branch',
                                    'description': f"Else branch at line {node.lineno}"
                                })
            except Exception as e:
                print(f"Warning: Could not analyze {filename}: {e}")
        
        return missing_branches
    
    def generate_coverage_html(self, output_file: str = "coverage_report.html") -> None:
        """Generate HTML coverage report with syntax highlighting"""
        html_content = self._generate_html_report()
        
        with open(output_file, 'w') as f:
            f.write(html_content)
        
        print(f"HTML coverage report generated: {output_file}")
    
    def _generate_html_report(self) -> str:
        """Generate HTML coverage report"""
        # This is a simplified version - in practice, you'd want more sophisticated HTML generation
        html = """
<!DOCTYPE html>
<html>
<head>
    <title>Code Coverage Report</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .covered { background-color: #d4edda; }
        .uncovered { background-color: #f8d7da; }
        .line-number { color: #6c757d; }
    </style>
</head>
<body>
    <h1>Code Coverage Report</h1>
    <p>This is a simplified coverage report. In practice, you'd want more detailed HTML generation.</p>
</body>
</html>
"""
        return html
