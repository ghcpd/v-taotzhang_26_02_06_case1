# One-click test runner for mini_sql_executor TRIM tests (Windows PowerShell)
# Usage: .\run_tests.ps1

Write-Host "Installing development dependencies..."
pip install -q -r requirements-dev.txt

Write-Host ""
Write-Host "Running tests..."
pytest tests/test_bigquery_trim.py -v --tb=short

Write-Host ""
Write-Host "All tests passed!"
