# Mini SQL Executor

A minimal SQL executor supporting basic SELECT statements with string functions for BigQuery dialect.

## Features

- Supports `SELECT <expr> AS <alias>` statements
- String literals and functions: `LOWER`, `UPPER`, `TRIM`
- BigQuery dialect

## TRIM Support

The executor supports BigQuery `TRIM()` function in the following forms:

- `TRIM(value)`: Trims whitespace from both ends of the value.
- `TRIM(value, chars)`: Trims any characters in `chars` from both ends. If `chars` is empty, no trimming occurs.
- `TRIM(BOTH|LEADING|TRAILING chars FROM value)`: Trims based on the mode.
  - `BOTH`: Trim from both ends (default).
  - `LEADING`: Trim from the left only.
  - `TRAILING`: Trim from the right only.

All inputs are coerced to strings before trimming.

### Examples

```python
from mini_sql_executor import MiniExecutor

executor = MiniExecutor()

# Trim whitespace
result = executor.execute('SELECT TRIM(" hello ") AS field_1', read="bigquery")
print(result.rows[0][0])  # "hello"

# Trim specific characters
result = executor.execute('SELECT TRIM("xxhelloxx", "x") AS field_1', read="bigquery")
print(result.rows[0][0])  # "hello"

# Trim with mode
result = executor.execute('SELECT TRIM(LEADING "x" FROM "xxhelloxx") AS field_1', read="bigquery")
print(result.rows[0][0])  # "helloxx"
```

## Running Tests

To run the tests, use the provided scripts:

### Windows (PowerShell)
```powershell
.\run_tests.ps1
```

### Linux/Mac (Bash)
```bash
./run_tests.sh
```

Or manually:
```bash
pip install -r requirements-dev.txt
pytest tests/
```

## Error Handling

- Invalid TRIM signatures raise `ExecuteError`.
- Unknown TRIM modes raise `ExecuteError`.