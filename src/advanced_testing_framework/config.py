"""
Configuration management for the Advanced Testing Framework
"""

import os
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from pathlib import Path

try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False

try:
    import toml
    TOML_AVAILABLE = True
except ImportError:
    TOML_AVAILABLE = False


@dataclass
class ParallelConfig:
    """Parallel execution configuration"""
    enabled: bool = False
    workers: int = 4
    strategy: str = "thread"  # thread, process, async


@dataclass
class TestConfig:
    """Test execution configuration"""
    timeout: float = 30.0
    stop_on_failure: bool = False
    patterns: List[str] = field(default_factory=lambda: ["test_*.py", "*_test.py"])
    markers: Dict[str, str] = field(default_factory=dict)


@dataclass
class ReportingConfig:
    """Reporting configuration"""
    format: str = "rich"  # rich, json, xml, html
    output: str = "console"  # console, file, both
    verbosity: int = 1
    show_progress: bool = True
    show_timing: bool = True
    show_coverage: bool = False


@dataclass
class CoverageConfig:
    """Coverage configuration"""
    enabled: bool = False
    threshold: float = 80.0
    source_dirs: List[str] = field(default_factory=lambda: ["src", "lib"])
    exclude_patterns: List[str] = field(default_factory=lambda: [
        "*/test*",
        "*/tests/*",
        "*/__pycache__/*",
        "*/venv/*",
        "*/env/*"
    ])
    output_file: str = "coverage.json"


@dataclass
class DatabaseConfig:
    """Database testing configuration"""
    url: Optional[str] = None
    echo: bool = False
    pool_size: int = 5
    max_overflow: int = 10


@dataclass
class WebConfig:
    """Web testing configuration"""
    browser: str = "chrome"
    headless: bool = False
    implicit_wait: int = 10
    window_size: tuple = (1920, 1080)
    screenshot_dir: str = "screenshots"


@dataclass
class Config:
    """Main configuration class"""
    parallel: ParallelConfig = field(default_factory=ParallelConfig)
    test: TestConfig = field(default_factory=TestConfig)
    reporting: ReportingConfig = field(default_factory=ReportingConfig)
    coverage: CoverageConfig = field(default_factory=CoverageConfig)
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    web: WebConfig = field(default_factory=WebConfig)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary"""
        return {
            "parallel": {
                "enabled": self.parallel.enabled,
                "workers": self.parallel.workers,
                "strategy": self.parallel.strategy
            },
            "test": {
                "timeout": self.test.timeout,
                "stop_on_failure": self.test.stop_on_failure,
                "patterns": self.test.patterns,
                "markers": self.test.markers
            },
            "reporting": {
                "format": self.reporting.format,
                "output": self.reporting.output,
                "verbosity": self.reporting.verbosity,
                "show_progress": self.reporting.show_progress,
                "show_timing": self.reporting.show_timing,
                "show_coverage": self.reporting.show_coverage
            },
            "coverage": {
                "enabled": self.coverage.enabled,
                "threshold": self.coverage.threshold,
                "source_dirs": self.coverage.source_dirs,
                "exclude_patterns": self.coverage.exclude_patterns,
                "output_file": self.coverage.output_file
            },
            "database": {
                "url": self.database.url,
                "echo": self.database.echo,
                "pool_size": self.database.pool_size,
                "max_overflow": self.database.max_overflow
            },
            "web": {
                "browser": self.web.browser,
                "headless": self.web.headless,
                "implicit_wait": self.web.implicit_wait,
                "window_size": self.web.window_size,
                "screenshot_dir": self.web.screenshot_dir
            }
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Config':
        """Create configuration from dictionary"""
        config = cls()
        
        # Update parallel config
        if "parallel" in data:
            parallel_data = data["parallel"]
            config.parallel.enabled = parallel_data.get("enabled", config.parallel.enabled)
            config.parallel.workers = parallel_data.get("workers", config.parallel.workers)
            config.parallel.strategy = parallel_data.get("strategy", config.parallel.strategy)
        
        # Update test config
        if "test" in data:
            test_data = data["test"]
            config.test.timeout = test_data.get("timeout", config.test.timeout)
            config.test.stop_on_failure = test_data.get("stop_on_failure", config.test.stop_on_failure)
            config.test.patterns = test_data.get("patterns", config.test.patterns)
            config.test.markers = test_data.get("markers", config.test.markers)
        
        # Update reporting config
        if "reporting" in data:
            reporting_data = data["reporting"]
            config.reporting.format = reporting_data.get("format", config.reporting.format)
            config.reporting.output = reporting_data.get("output", config.reporting.output)
            config.reporting.verbosity = reporting_data.get("verbosity", config.reporting.verbosity)
            config.reporting.show_progress = reporting_data.get("show_progress", config.reporting.show_progress)
            config.reporting.show_timing = reporting_data.get("show_timing", config.reporting.show_timing)
            config.reporting.show_coverage = reporting_data.get("show_coverage", config.reporting.show_coverage)
        
        # Update coverage config
        if "coverage" in data:
            coverage_data = data["coverage"]
            config.coverage.enabled = coverage_data.get("enabled", config.coverage.enabled)
            config.coverage.threshold = coverage_data.get("threshold", config.coverage.threshold)
            config.coverage.source_dirs = coverage_data.get("source_dirs", config.coverage.source_dirs)
            config.coverage.exclude_patterns = coverage_data.get("exclude_patterns", config.coverage.exclude_patterns)
            config.coverage.output_file = coverage_data.get("output_file", config.coverage.output_file)
        
        # Update database config
        if "database" in data:
            db_data = data["database"]
            config.database.url = db_data.get("url", config.database.url)
            config.database.echo = db_data.get("echo", config.database.echo)
            config.database.pool_size = db_data.get("pool_size", config.database.pool_size)
            config.database.max_overflow = db_data.get("max_overflow", config.database.max_overflow)
        
        # Update web config
        if "web" in data:
            web_data = data["web"]
            config.web.browser = web_data.get("browser", config.web.browser)
            config.web.headless = web_data.get("headless", config.web.headless)
            config.web.implicit_wait = web_data.get("implicit_wait", config.web.implicit_wait)
            config.web.window_size = tuple(web_data.get("window_size", config.web.window_size))
            config.web.screenshot_dir = web_data.get("screenshot_dir", config.web.screenshot_dir)
        
        return config


def load_config(config_file: Optional[str] = None) -> Config:
    """
    Load configuration from file or environment
    
    Args:
        config_file: Optional path to configuration file
        
    Returns:
        Config object
    """
    config = Config()
    
    # Try to find configuration file
    if config_file is None:
        config_file = find_config_file()
    
    if config_file and os.path.exists(config_file):
        config = load_config_from_file(config_file)
    
    # Override with environment variables
    config = apply_env_overrides(config)
    
    return config


def find_config_file() -> Optional[str]:
    """
    Find configuration file in common locations
    
    Returns:
        Path to configuration file or None
    """
    config_files = [
        "atf.config.yaml",
        "atf.config.yml", 
        "atf.config.toml",
        "pyproject.toml",
        ".atf.yaml",
        ".atf.yml",
        ".atf.toml"
    ]
    
    for config_file in config_files:
        if os.path.exists(config_file):
            return config_file
    
    return None


def load_config_from_file(config_file: str) -> Config:
    """
    Load configuration from a specific file
    
    Args:
        config_file: Path to configuration file
        
    Returns:
        Config object
    """
    config_path = Path(config_file)
    
    if config_path.suffix in ['.yaml', '.yml']:
        if not YAML_AVAILABLE:
            raise ImportError("PyYAML is required for YAML configuration files. Install with: pip install pyyaml")
        with open(config_file, 'r') as f:
            data = yaml.safe_load(f)
    elif config_path.suffix == '.toml':
        if not TOML_AVAILABLE:
            raise ImportError("toml is required for TOML configuration files. Install with: pip install toml")
        with open(config_file, 'r') as f:
            data = toml.load(f)
    else:
        raise ValueError(f"Unsupported configuration file format: {config_file}")
    
    # Handle pyproject.toml format
    if config_path.name == "pyproject.toml" and "tool" in data and "advanced-testing-framework" in data["tool"]:
        data = data["tool"]["advanced-testing-framework"]
    
    return Config.from_dict(data)


def apply_env_overrides(config: Config) -> Config:
    """
    Apply environment variable overrides to configuration
    
    Args:
        config: Configuration object
        
    Returns:
        Updated configuration object
    """
    # Parallel configuration
    if os.getenv("ATF_PARALLEL_ENABLED"):
        config.parallel.enabled = os.getenv("ATF_PARALLEL_ENABLED").lower() == "true"
    
    if os.getenv("ATF_PARALLEL_WORKERS"):
        config.parallel.workers = int(os.getenv("ATF_PARALLEL_WORKERS"))
    
    if os.getenv("ATF_PARALLEL_STRATEGY"):
        config.parallel.strategy = os.getenv("ATF_PARALLEL_STRATEGY")
    
    # Test configuration
    if os.getenv("ATF_TEST_TIMEOUT"):
        config.test.timeout = float(os.getenv("ATF_TEST_TIMEOUT"))
    
    if os.getenv("ATF_TEST_STOP_ON_FAILURE"):
        config.test.stop_on_failure = os.getenv("ATF_TEST_STOP_ON_FAILURE").lower() == "true"
    
    # Reporting configuration
    if os.getenv("ATF_REPORTING_FORMAT"):
        config.reporting.format = os.getenv("ATF_REPORTING_FORMAT")
    
    if os.getenv("ATF_REPORTING_VERBOSITY"):
        config.reporting.verbosity = int(os.getenv("ATF_REPORTING_VERBOSITY"))
    
    # Coverage configuration
    if os.getenv("ATF_COVERAGE_ENABLED"):
        config.coverage.enabled = os.getenv("ATF_COVERAGE_ENABLED").lower() == "true"
    
    if os.getenv("ATF_COVERAGE_THRESHOLD"):
        config.coverage.threshold = float(os.getenv("ATF_COVERAGE_THRESHOLD"))
    
    # Database configuration
    if os.getenv("ATF_DATABASE_URL"):
        config.database.url = os.getenv("ATF_DATABASE_URL")
    
    # Web configuration
    if os.getenv("ATF_WEB_BROWSER"):
        config.web.browser = os.getenv("ATF_WEB_BROWSER")
    
    if os.getenv("ATF_WEB_HEADLESS"):
        config.web.headless = os.getenv("ATF_WEB_HEADLESS").lower() == "true"
    
    return config


def save_config(config: Config, config_file: str) -> None:
    """
    Save configuration to file
    
    Args:
        config: Configuration object
        config_file: Path to save configuration
    """
    config_path = Path(config_file)
    data = config.to_dict()
    
    if config_path.suffix in ['.yaml', '.yml']:
        if not YAML_AVAILABLE:
            raise ImportError("PyYAML is required for YAML configuration files. Install with: pip install pyyaml")
        with open(config_file, 'w') as f:
            yaml.dump(data, f, default_flow_style=False, indent=2)
    elif config_path.suffix == '.toml':
        if not TOML_AVAILABLE:
            raise ImportError("toml is required for TOML configuration files. Install with: pip install toml")
        with open(config_file, 'w') as f:
            toml.dump(data, f)
    else:
        raise ValueError(f"Unsupported configuration file format: {config_file}")


def create_default_config_file(config_file: str = "atf.config.yaml") -> None:
    """
    Create a default configuration file
    
    Args:
        config_file: Path to create configuration file
    """
    config = Config()
    save_config(config, config_file)
    print(f"Default configuration created: {config_file}")
