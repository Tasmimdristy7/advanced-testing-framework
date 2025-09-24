# Advanced Testing Framework

A modern, comprehensive Python testing framework that provides powerful testing capabilities with a clean, professional interface. Built for developers who need robust testing tools with advanced features like web testing, API testing, database testing, and parallel execution.

## Features

### Core Testing
- **TestCase & AsyncTestCase** - Base classes for synchronous and asynchronous tests
- **TestSuite** - Organize and manage multiple test cases
- **TestRunner** - Execute tests with rich reporting and progress tracking
- **Comprehensive Assertions** - 20+ assertion methods for thorough testing
- **Rich Console Output** - Beautiful progress bars and detailed reporting

### Advanced Features
- **Modern Web Testing** - Playwright integration (3-5x faster than Selenium)
- **API Testing** - HTTP client with comprehensive response assertions
- **Database Testing** - SQLAlchemy integration for database testing
- **Parallel Execution** - Run tests concurrently for faster execution
- **Code Coverage** - Built-in coverage analysis and reporting
- **Multiple Output Formats** - JSON, XML, HTML report generation
- **Async Support** - Full async/await compatibility
- **Flexible Configuration** - YAML/TOML configuration support

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup
```bash
# Clone or download the framework
cd Advanced Testing Framework

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -e .
```

## Quick Start

### Basic Test Example
```python
from advanced_testing_framework import TestCase, TestSuite, TestRunner
from advanced_testing_framework.features.reporting import RichReporter

class MyTest(TestCase):
    def test_basic_functionality(self):
        """Test basic functionality"""
        self.assertEqual(2 + 2, 4)
        self.assert_true(True)
        self.assert_in("test", "testing framework")
    
    def test_string_operations(self):
        """Test string operations"""
        text = "Hello World"
        self.assert_equal(len(text), 11)
        self.assert_not_in("fail", text)

def run_tests():
    # Create test suite
    suite = TestSuite("My Tests")
    suite.add_test_case(MyTest())
    
    # Create runner with rich reporting
    runner = TestRunner()
    runner.add_reporter(RichReporter())
    
    # Run tests
    result = runner.run(suite)
    
    print(f"Success Rate: {result.success_rate:.1f}%")
    return result

if __name__ == "__main__":
    run_tests()
```

### Web Testing with Playwright
```python
import asyncio
from advanced_testing_framework.specialized.web import WebTestCase
from advanced_testing_framework import TestSuite, TestRunner
from advanced_testing_framework.features.reporting import RichReporter

class GoogleSearchTest(WebTestCase):
    async def test_google_search(self):
        """Test Google search functionality"""
        await self.navigate_to("https://www.google.com")
        await self.assert_title_contains("Google")
        
        # Search for something
        await self.fill('input[name="q"]', "Playwright testing")
        await self.press('input[name="q"]', "Enter")
        
        # Wait for results
        await self.page.wait_for_load_state("networkidle")
        await self.assert_title_contains("Playwright testing")

async def run_web_tests():
    suite = TestSuite("Web Tests")
    suite.add_test_case(GoogleSearchTest())
    
    runner = TestRunner()
    runner.add_reporter(RichReporter())
    
    result = await runner.run_async(suite)
    return result

if __name__ == "__main__":
    asyncio.run(run_web_tests())
```

### API Testing
```python
from advanced_testing_framework.specialized.api import APITestCase
from advanced_testing_framework import TestSuite, TestRunner
from advanced_testing_framework.features.reporting import RichReporter

class APITest(APITestCase):
    def setUp(self):
        super().setUp()
        self.set_base_url("https://jsonplaceholder.typicode.com")
    
    def test_get_posts(self):
        """Test GET /posts endpoint"""
        response = self.get("/posts")
        self.assert_status_success()
        self.assert_content_type("application/json")
        
        # Test JSON response
        data = self.assert_json_response()
        self.assert_json_field_exists("id")
        self.assert_greater(len(data), 0)
    
    def test_create_post(self):
        """Test POST /posts endpoint"""
        post_data = {
            "title": "Test Post",
            "body": "This is a test post",
            "userId": 1
        }
        
        response = self.post("/posts", json_data=post_data)
        self.assert_status_code(201)
        self.assert_json_field_value("title", "Test Post")

def run_api_tests():
    suite = TestSuite("API Tests")
    suite.add_test_case(APITest())
    
    runner = TestRunner()
    runner.add_reporter(RichReporter())
    
    result = runner.run(suite)
    return result

if __name__ == "__main__":
    run_api_tests()
```

## Running Examples

The framework includes several working examples:

```bash
# Basic functionality test
python examples/simple_test.py

# API testing example
python examples/api_tests.py

# Web testing with Playwright
python examples/web_tests.py

# Database testing
python examples/database_tests.py

# Custom test example
python my_test.py

# Framework demonstration
python quick_demo.py
```

## Configuration

### YAML Configuration
Create `atf.config.yaml`:
```yaml
# Advanced Testing Framework Configuration
framework:
  name: "Advanced Testing Framework"
  version: "1.0.0"
  
# Test execution settings
execution:
  parallel: true
  max_workers: 4
  timeout: 300
  
# Reporting settings
reporting:
  console: true
  json: true
  html: true
  output_dir: "test_reports"
  
# Coverage settings
coverage:
  enabled: true
  threshold: 80
  exclude_patterns:
    - "*/tests/*"
    - "*/venv/*"
```

### Environment Variables
Create `.env` file:
```bash
# Test configuration
ATF_PARALLEL=true
ATF_MAX_WORKERS=4
ATF_TIMEOUT=300

# Reporting
ATF_OUTPUT_DIR=test_reports
ATF_VERBOSE=true

# Coverage
ATF_COVERAGE_THRESHOLD=80
```

## Advanced Usage

### Parallel Test Execution
```python
from advanced_testing_framework import create_test_runner

# Create runner with parallel execution
runner = create_test_runner() \
    .set_parallel(True, max_workers=4) \
    .add_reporter(RichReporter()) \
    .build()

result = runner.run(test_suite)
```

### Code Coverage Analysis
```python
from advanced_testing_framework.features.coverage import CoverageReporter

runner = TestRunner()
runner.add_reporter(CoverageReporter(threshold=80))
result = runner.run(test_suite)
```

### Multiple Output Formats
```python
from advanced_testing_framework.features.reporting import (
    RichReporter, JSONReporter, HTMLReporter
)

runner = TestRunner()
runner.add_reporter(RichReporter())           # Console output
runner.add_reporter(JSONReporter("results.json"))  # JSON report
runner.add_reporter(HTMLReporter("report.html"))   # HTML report

result = runner.run(test_suite)
```

### Custom Assertions
```python
from advanced_testing_framework import assert_that

# Fluent assertions
assert_that(42).is_greater_than(40)
assert_that("hello").contains("ell")
assert_that([1, 2, 3]).contains(2)
assert_that({"key": "value"}).contains_key("key")
```

## Project Structure

```
Advanced Testing Framework/
├── src/advanced_testing_framework/     # Main framework code
│   ├── core/                          # Core testing infrastructure
│   │   ├── test_case.py              # TestCase & AsyncTestCase
│   │   ├── test_suite.py             # TestSuite management
│   │   ├── test_runner.py            # Test execution
│   │   ├── test_result.py            # Result handling
│   │   └── assertions.py             # Assertion library
│   ├── features/                      # Advanced features
│   │   ├── parallel.py               # Parallel execution
│   │   ├── reporting.py              # Report generation
│   │   └── coverage.py                # Code coverage
│   ├── specialized/                   # Specialized testing
│   │   ├── web.py                     # Web testing (Playwright)
│   │   ├── api.py                     # API testing
│   │   └── database.py                # Database testing
│   ├── cli.py                         # Command-line interface
│   └── config.py                      # Configuration management
├── examples/                          # Working examples
│   ├── simple_test.py                # Basic functionality
│   ├── api_tests.py                   # API testing
│   ├── web_tests.py                   # Web testing
│   └── database_tests.py              # Database testing
├── scripts/                           # Setup scripts
├── requirements.txt                   # Dependencies
├── setup.py                          # Package configuration
├── pyproject.toml                     # Modern Python config
└── README.md                          # This file
```

## Dependencies

### Core Dependencies
- `rich` - Rich console output and progress bars
- `pyyaml` - YAML configuration support
- `toml` - TOML configuration support

### Optional Dependencies
- `playwright` - Web testing (install with `playwright install`)
- `requests` - HTTP client for API testing
- `sqlalchemy` - Database testing
- `coverage` - Code coverage analysis

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Built with modern Python best practices
- Inspired by pytest, unittest, and other testing frameworks
- Uses Playwright for fast, reliable web testing
- Leverages Rich for beautiful console output

## Support

For questions, issues, or contributions:
- Create an issue on GitHub
- Check the examples directory for usage patterns
- Review the configuration options in `atf.config.yaml`

---

**Advanced Testing Framework** - Modern Python testing made simple and powerful!