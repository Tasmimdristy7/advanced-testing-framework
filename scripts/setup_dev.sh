#!/bin/bash
# Development environment setup script for Advanced Testing Framework

set -e

echo "Setting up Advanced Testing Framework development environment..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is required but not installed."
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
REQUIRED_VERSION="3.8"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "ERROR: Python 3.8+ is required, but found $PYTHON_VERSION"
    exit 1
fi

echo "SUCCESS: Python $PYTHON_VERSION found"

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Install in development mode
echo "Installing package in development mode..."
pip install -e .

# Install development dependencies
echo "Installing development dependencies..."
pip install -e ".[dev]"

# Create necessary directories
echo "Creating necessary directories..."
mkdir -p screenshots
mkdir -p coverage
mkdir -p logs

# Run basic tests to verify installation
echo "Running basic tests to verify installation..."
python examples/basic_tests.py

echo ""
echo "Development environment setup complete!"
echo ""
echo "Next steps:"
echo "  • Activate the virtual environment: source venv/bin/activate"
echo "  • Run tests: make test"
echo "  • Run examples: make run-examples"
echo "  • Check code quality: make lint"
echo "  • Format code: make format"
echo ""
echo "Happy testing!"
