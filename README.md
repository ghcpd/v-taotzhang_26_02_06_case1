# Mini SQL Executor - BigQuery TRIM Support

A minimal SQL execution engine that supports:
- SELECT statements with expressions
- String literals
- Functions: LOWER, UPPER, TRIM
- Dialect: BigQuery

## Features

### Supported Syntax

#### Basic SELECT
```sql
SELECT <expression> AS <alias>
```

Multiple expressions:
```sql
SELECT TRIM("  hello  ") AS field1, UPPER("world") AS field2
```

#### TRIM Function

The engine now supports BigQuery's TRIM function with multiple variants:

##### TRIM with whitespace (default)
```sql
SELECT TRIM("  hello  ") AS result
-- Returns: "hello"
```

##### TRIM with custom characters
```sql
SELECT TRIM("xxhelloxx", "x") AS result
-- Returns: "hello"
```

##### TRIM with explicit mode and custom characters
```sql
SELECT TRIM(BOTH "x" FROM "xxhelloxx") AS result
-- Returns: "hello"
```

##### TRIM LEADING
```sql
SELECT TRIM(LEADING "x" FROM "xxhelloxx") AS result
-- Returns: "helloxx"
```

##### TRIM TRAILING
```sql
SELECT TRIM(TRAILING "x" FROM "xxhelloxx") AS result
-- Returns: "xxhello"
```

##### TRIM with empty characters (no-op)
```sql
SELECT TRIM("hello", "") AS result
-- Returns: "hello"
```

### Other Functions

- `LOWER("STRING")` - Convert to lowercase
- `UPPER("STRING")` - Convert to uppercase

## Usage

```python
from mini_sql_executor import MiniExecutor

executor = MiniExecutor()

# Execute a SQL query
result = executor.execute(
    "SELECT TRIM(BOTH 'x' FROM 'xxhelloxx') AS cleaned",
    read="bigquery"
)

print(result.columns)  # ['cleaned']
print(result.rows)      # [('hello',)]
```

## Running Tests

### Prerequisites
- Python 3.6+
- pytest

### Run all tests
```bash
pytest tests/
```

Or use the provided test runners:

```bash
./run_tests.sh
```

On Windows:
```powershell
./run_tests.ps1
```

## Implementation Details

The engine has a layered architecture:

1. **Parser**: Converts SQL to Abstract Syntax Tree (AST)
2. **Function Resolver**: Maps function names to implementations per dialect
3. **Evaluator**: Executes AST nodes

TRIM is implemented as a special AST node (`TrimCall`) that:
- Is parsed by the `MiniParser._parse_trim()` method
- Is evaluated by the `Evaluator._eval_trim()` method
- Supports all three BigQuery TRIM forms

## Error Handling

The engine raises `ExecuteError` for:
- Unsupported SQL syntax
- Invalid function arguments
- Unsupported TRIM modes
- TRIM with incorrect number of arguments

## Architecture

```
SQL String
   ↓
Parser (MiniParser)
   ↓
AST (FuncCall, TrimCall, Literal)
   ↓
Evaluator
   ↓
Result
```

## Limitations

- Only supports SELECT statements (no FROM, WHERE, JOIN)
- Only supports string literals in double quotes
- No table references or column names
- Limited function support (LOWER, UPPER, TRIM)
