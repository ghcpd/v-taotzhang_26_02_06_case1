# Quick Start Guide

## Installation & Testing

### Option 1: Windows PowerShell (One-Click)
```powershell
.\run_tests.ps1
```

### Option 2: Linux/macOS Bash (One-Click)
```bash
bash run_tests.sh
```

### Option 3: Manual (All Platforms)
```bash
# Install test dependencies
pip install -r requirements-dev.txt

# Run tests
pytest tests/test_bigquery_trim.py -v
```

## Quick Examples

```python
from mini_sql_executor import MiniExecutor

executor = MiniExecutor()

# Example 1: Whitespace trimming
result = executor.execute('SELECT TRIM("  hello  ") AS word', read='bigquery')
print(result.rows[0][0])  # 'hello'

# Example 2: Custom character trimming
result = executor.execute('SELECT TRIM("xxhelloxx","x") AS word', read='bigquery')
print(result.rows[0][0])  # 'hello'

# Example 3: Directional trimming
result = executor.execute('SELECT TRIM(LEADING "x" FROM "xxhelloxx") AS word', read='bigquery')
print(result.rows[0][0])  # 'helloxx'

# Example 4: With other functions
result = executor.execute('SELECT UPPER(TRIM("  hello  ")) AS word', read='bigquery')
print(result.rows[0][0])  # 'HELLO'
```

## Test Statistics

- **Total Tests**: 25
- **Pass Rate**: 100% ✅
- **Coverage Areas**:
  - Basic whitespace trimming
  - Custom character trimming
  - Directional modes (BOTH, LEADING, TRAILING)
  - Error handling
  - Function integration

## Supported TRIM Variants

| Syntax | Example | Result |
|--------|---------|--------|
| Basic | `TRIM("  hello  ")` | `"hello"` |
| Custom chars | `TRIM("xxhelloxx","x")` | `"hello"` |
| BOTH | `TRIM(BOTH "x" FROM "xxhelloxx")` | `"hello"` |
| LEADING | `TRIM(LEADING "x" FROM "xxhelloxx")` | `"helloxx"` |
| TRAILING | `TRIM(TRAILING "x" FROM "xxhelloxx")` | `"xxhello"` |

## Documentation Files

- [README.md](README.md) - Full documentation
- [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - Implementation details
- [mini_sql_executor.py](mini_sql_executor.py) - Source code
- [tests/test_bigquery_trim.py](tests/test_bigquery_trim.py) - Test suite
