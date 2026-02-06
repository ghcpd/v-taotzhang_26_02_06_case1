#!/bin/bash
# Test runner for mini_sql_executor
# Installs development dependencies and runs pytest

set -e

echo "Installing test dependencies..."
pip install -q -r requirements-dev.txt

echo "Running tests..."
python -m pytest tests/ -v

echo "All tests passed!"
