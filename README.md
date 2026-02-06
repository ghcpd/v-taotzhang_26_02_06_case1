# BigQuery `TRIM()` in AST Mini SQL Executor

A lightweight SQL executor with layered architecture (Parser → AST → Evaluator) supporting BigQuery `TRIM()` function and other string operations.

## Overview

This project implements a minimal SQL engine that:
- Parses SELECT statements into an Abstract Syntax Tree (AST)
- Evaluates expressions using a dialect-specific function resolver
- Supports BigQuery TRIM with multiple syntax variants

**Key Components:**
- **Parser** (`MiniParser`): Converts SQL strings into AST nodes
- **Evaluator** (`Evaluator`): Executes AST against a function registry
- **Resolver** (`FunctionResolver`): Maps function names to implementations per dialect

## Supported TRIM Forms

BigQuery `TRIM()` supports the following signatures:

### 1. Basic Whitespace Trimming
```sql
SELECT TRIM(" hello ") AS result;
-- Returns: "hello"
```
Removes leading and trailing whitespace from both ends.

### 2. Custom Character Trimming
```sql
SELECT TRIM("xxhelloxx", "x") AS result;
-- Returns: "hello"

SELECT TRIM("##hello##", "#") AS result;
-- Returns: "hello"
```
Removes any occurrence of characters in the second argument from both ends.
- If the second argument is an empty string, no trimming occurs.

### 3. Directional Trimming with FROM Syntax
```sql
SELECT TRIM(BOTH "x" FROM "xxhelloxx") AS result;
-- Returns: "hello" (trim both ends)

SELECT TRIM(LEADING "x" FROM "xxhelloxx") AS result;
-- Returns: "helloxx" (trim left only)

SELECT TRIM(TRAILING "x" FROM "xxhelloxx") AS result;
-- Returns: "xxhello" (trim right only)
```

**Modes:**
- `BOTH`: Trim from both ends (default)
- `LEADING`: Trim from left end only
- `TRAILING`: Trim from right end only

### 4. Combining with Other Functions
```sql
SELECT UPPER(TRIM("  hello  ")) AS result;
-- Returns: "HELLO"

SELECT TRIM(LOWER("  HELLO  ")) AS result;
-- Returns: "hello"
```

## Usage

### Basic Example
```python
from mini_sql_executor import MiniExecutor

executor = MiniExecutor()
result = executor.execute('SELECT TRIM("  hello  ") AS greeting', read='bigquery')
print(result.columns)  # ['greeting']
print(result.rows)     # [('hello',)]
```

### Error Handling
```python
try:
    result = executor.execute('SELECT TRIM() AS bad_call', read='bigquery')
except ExecuteError as e:
    print(f"Error: {e}")  # "Error: TRIM requires arguments"
```

## Running Tests

### Prerequisites
```bash
pip install -r requirements-dev.txt
```

### Run All Tests
**Windows (PowerShell):**
```powershell
.\run_tests.ps1
```

**macOS/Linux (Bash):**
```bash
bash run_tests.sh
```

### Manual Test Execution
```bash
pytest tests/test_bigquery_trim.py -v
```

### Test Coverage
The test suite covers:
- ✓ Basic whitespace trimming (leading, trailing, both)
- ✓ Custom character trimming
- ✓ Directional modes (BOTH, LEADING, TRAILING)
- ✓ Edge cases (empty strings, no matches, internal whitespace preservation)
- ✓ Error handling (invalid arity, unknown modes)
- ✓ Integration with other functions (UPPER, LOWER)
- ✓ Multiple projections

Example test runs:
```bash
pytest tests/test_bigquery_trim.py::TestBasicTrim::test_trim_both_ends_whitespace -v
pytest tests/test_bigquery_trim.py::TestTrimWithModes -v
pytest tests/test_bigquery_trim.py -v --tb=short
```

## Architecture

### Parser Flow
```
SQL String
  ↓
MiniParser.parse_select()
  ↓
Parse projections (expr AS alias)
  ↓
parse_expr() for each projection
  ↓
AST: Literal | FuncCall | TrimCall
```

### Evaluator Flow
```
AST Expression
  ↓
Evaluator.eval(expr)
  ├─ Literal → return value
  ├─ FuncCall → resolve function, eval args, call
  └─ TrimCall → _eval_trim(mode, target, chars)
```

### TRIM Implementation Details
- All inputs are coerced to strings via `str()`
- Uses Python's native `str.strip()`, `str.lstrip()`, `str.rstrip()`
- Whitespace trimming uses default Python whitespace character set when no `chars` specified
- Custom character trimming uses the full set of characters in the `chars` string

## Limitations & Scope

**Out of Scope:**
- FROM/WHERE/JOIN clauses
- Subqueries
- Aggregation functions
- Other dialects (only BigQuery tested)
- Complex data types (only strings and literals)

**Known Limitations:**
- Parser only supports double-quoted string literals
- No prepared statement support
- Single row result set (no table joins)

## Implementation Notes

### TRIM Evaluation (`Evaluator._eval_trim`)
The implementation handles three cases:
1. **Whitespace trimming** (no `chars` specified)
   - `BOTH`: `str.strip()`
   - `LEADING`: `str.lstrip()`
   - `TRAILING`: `str.rstrip()`

2. **Custom character trimming** (with `chars` specified)
   - `BOTH`: `str.strip(chars_str)`
   - `LEADING`: `str.lstrip(chars_str)`
   - `TRAILING`: `str.rstrip(chars_str)`

3. **Empty `chars` string**
   - Returns target unchanged (no trimming)

### Error Handling
Invalid operations raise `ExecuteError` with descriptive messages:
- `TRIM()` → "TRIM requires arguments"
- `TRIM(a,b,c)` → "Unsupported TRIM signature: TRIM(a,b,c)"
- Invalid mode → "Invalid TRIM mode: INVALID"

## Files

- **mini_sql_executor.py**: Main engine with Parser, Evaluator, Resolver
- **tests/test_bigquery_trim.py**: Comprehensive test suite (100+ test cases)
- **requirements.txt**: Runtime dependencies (none)
- **requirements-dev.txt**: Development dependencies (pytest)
- **run_tests.sh**: Bash test runner
- **run_tests.ps1**: PowerShell test runner
- **README.md**: This file

## License

This is a demonstration implementation for educational purposes.
