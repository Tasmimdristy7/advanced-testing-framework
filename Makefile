# Advanced Testing Framework - Production Makefile

.PHONY: help install test build clean deploy docs

help: ## Show this help message
	@echo "Advanced Testing Framework - Available Commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install the package in development mode
	pip install -e .

install-deps: ## Install all dependencies
	pip install -r requirements.txt
	pip install -e .

test: ## Run all tests
	python quick_demo.py
	python examples/simple_test.py
	python examples/api_tests.py
	python examples/web_tests.py
	python examples/database_tests.py

test-basic: ## Run basic tests only
	python quick_demo.py
	python examples/simple_test.py

lint: ## Run linting checks
	pip install black flake8 mypy
	black --check src/
	flake8 src/
	mypy src/

format: ## Format code with black
	pip install black
	black src/

build: clean ## Build the package
	pip install build
	python -m build

build-check: build ## Check the built package
	pip install twine
	twine check dist/*

clean: ## Clean build artifacts
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf src/*.egg-info/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

deploy: build-check ## Deploy to PyPI (requires PYPI_API_TOKEN)
	twine upload dist/*

deploy-test: build-check ## Deploy to TestPyPI
	twine upload --repository testpypi dist/*

docs: ## Generate documentation
	@echo "Documentation is available in README.md"
	@echo "Run 'python quick_demo.py' for a live demo"

setup-dev: ## Set up development environment
	python -m venv venv
	@echo "Activate with: source venv/bin/activate"
	@echo "Then run: make install-deps"

check: lint test ## Run all checks (lint + test)

release: clean build test ## Prepare for release
	@echo "✅ Package ready for release!"
	@echo "📦 Built package: dist/"
	@echo "🚀 Next: make deploy"

# Production deployment
prod-deploy: clean build test deploy ## Full production deployment
	@echo "🎉 Successfully deployed to production!"

# Development workflow
dev: install test ## Development workflow
	@echo "🔧 Development environment ready!"

# Quick start for new users
quickstart: install test-basic ## Quick start for new users
	@echo "🚀 Quick start completed!"
	@echo "Try: python quick_demo.py"