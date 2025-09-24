#!/bin/bash
# Production deployment script for Advanced Testing Framework

set -e

echo "Deploying Advanced Testing Framework to Production"

# Check if we're in the right directory
if [ ! -f "setup.py" ]; then
    echo "Error: setup.py not found. Please run from project root."
    exit 1
fi

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf build/
rm -rf dist/
rm -rf *.egg-info/
rm -rf src/*.egg-info/

# Install build dependencies
echo "Installing build dependencies..."
pip install --upgrade pip
pip install build twine

# Build the package
echo "Building package..."
python -m build

# Check the build
echo "Checking package..."
twine check dist/*

# Test installation
echo "Testing installation..."
pip install dist/*.whl

# Run basic tests
echo "Running basic tests..."
python quick_demo.py

echo "Build successful!"
echo ""
echo "Next steps:"
echo "1. Test the package: pip install dist/*.whl"
echo "2. Upload to PyPI: twine upload dist/*"
echo "3. Create GitHub release"
echo ""
echo "Advanced Testing Framework is ready for production!"
