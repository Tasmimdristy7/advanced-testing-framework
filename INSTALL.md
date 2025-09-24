# Installation Guide

## Quick Installation

### From PyPI (Recommended)
```bash
pip install advanced-testing-framework
```

### From Source
```bash
git clone https://github.com/advanced-testing-framework/advanced-testing-framework.git
cd advanced-testing-framework
pip install -e .
```

## Development Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager
- Git (for development)

### Setup Development Environment

1. **Clone the repository:**
   ```bash
   git clone https://github.com/advanced-testing-framework/advanced-testing-framework.git
   cd advanced-testing-framework
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   pip install -e .
   ```

4. **Run tests:**
   ```bash
   make test
   # or
   python quick_demo.py
   ```

## Optional Dependencies

### Web Testing (Playwright)
```bash
pip install playwright
playwright install
```

### Database Testing
```bash
pip install sqlalchemy pymongo
```

### API Testing
```bash
pip install httpx fastapi
```

## Verification

After installation, verify everything works:

```bash
# Quick demo
python quick_demo.py

# Run examples
python examples/simple_test.py
python examples/api_tests.py
python examples/web_tests.py
python examples/database_tests.py
```

## Troubleshooting

### Common Issues

1. **Permission Errors:**
   ```bash
   pip install --user advanced-testing-framework
   ```

2. **Virtual Environment Issues:**
   ```bash
   python -m venv --clear venv
   source venv/bin/activate
   pip install --upgrade pip
   ```

3. **Playwright Installation:**
   ```bash
   playwright install chromium
   ```

### Getting Help

- Check the [README.md](README.md) for usage examples
- Run `python quick_demo.py` for a live demonstration
- Review examples in the `examples/` directory

## Production Deployment

For production environments:

```bash
# Install with production dependencies only
pip install advanced-testing-framework

# Or install with all optional features
pip install advanced-testing-framework[all]
```

## Docker Installation

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
RUN pip install -e .

CMD ["python", "quick_demo.py"]
```
