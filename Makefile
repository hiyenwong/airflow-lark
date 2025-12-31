.PHONY: help install test clean format lint check coverage

# Default target
help:  ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# Installation targets
install:  ## Install the package in development mode
	pip install -e .

dev-install:  ## Install the package with development dependencies
	pip install -e .[dev]

# Testing targets
test:  ## Run unit tests
	pytest tests/ -v

cov-test:  ## Run tests with coverage
	pytest tests/ --cov=airflow_lark_provider --cov-report=html --cov-report=term

coverage: cov-test  ## Alias for cov-test

clean-cov:  ## Remove coverage files
	find . -name ".coverage*" -type f -delete
	find . -name "htmlcov" -type d -exec rm -rf {} + 2>/dev/null || true

# Code quality targets
format:  ## Format code with black
	black airflow_lark_provider/ tests/

lint:  ## Run linting with flake8
	flake8 airflow_lark_provider/ tests/

check: format lint  ## Run all code quality checks

# Build and distribution
build: clean  ## Build distribution package
	python setup.py sdist bdist_wheel

dist: build  ## Alias for build

clean:  ## Clean build artifacts
	find . -name "*.pyc" -delete
	find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.egg-info" -type d -exec rm -rf {} + 2>/dev/null || true
	find . -name "build" -type d -exec rm -rf {} + 2>/dev/null || true
	find . -name "dist" -type d -exec rm -rf {} + 2>/dev/null || true

# Documentation
docs:  ## Generate documentation (placeholder)
	@echo "Documentation generation not implemented yet"

# Verification
test-connection:  ## Test Lark webhook connection
	python test_connection.py

validate: test lint  ## Run all validation checks

# Git hooks setup
setup-git-hooks:  ## Set up pre-commit hooks
	echo "#!/bin/bash" > .git/hooks/pre-commit
	echo "make check" >> .git/hooks/pre-commit
	chmod +x .git/hooks/pre-commit

# Example DAG testing
run-example:  ## Test the example DAG (requires Airflow)
	airflow dags test example_lark_webhook send_simple_message $(date -d "yesterday" +%Y-%m-%d)