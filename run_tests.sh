#!/bin/bash
# One-click test runner for mini_sql_executor TRIM tests
# Usage: bash run_tests.sh

set -e

echo "Installing development dependencies..."
pip install -q -r requirements-dev.txt

echo ""
echo "Running tests..."
pytest tests/test_bigquery_trim.py -v --tb=short

echo ""
echo "All tests passed!"
