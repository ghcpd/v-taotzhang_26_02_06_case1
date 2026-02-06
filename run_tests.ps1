<#
.Test runner for mini_sql_executor on Windows
.Installs development dependencies and runs pytest
#>

# Require exit on error
$ErrorActionPreference = "Stop"

Write-Host "Installing test dependencies..."
pip install -q -r requirements-dev.txt

Write-Host "Running tests..."
python -m pytest tests/ -v

Write-Host "All tests passed!"
