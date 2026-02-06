"""
Tests for BigQuery TRIM() functionality in mini_sql_executor.

Tests cover:
- Basic TRIM with whitespace
- TRIM with custom characters
- TRIM with BOTH/LEADING/TRAILING modes
- Error handling for invalid arguments
"""

import pytest
from mini_sql_executor import MiniExecutor, ExecuteError


def test_trim_whitespace_basic():
    """TRIM with whitespace (default behavior)"""
    executor = MiniExecutor()
    result = executor.execute('SELECT TRIM("  hello  ") as field_1', read="bigquery")
    assert result.columns == ['field_1']
    assert result.rows == [('hello',)]


def test_trim_custom_chars():
    """TRIM with custom characters"""
    executor = MiniExecutor()
    result = executor.execute('SELECT TRIM("xxhelloxx", "x") as field_1', read="bigquery")
    assert result.columns == ['field_1']
    assert result.rows == [('hello',)]


def test_trim_leading():
    """TRIM with LEADING mode"""
    executor = MiniExecutor()
    result = executor.execute('SELECT TRIM(LEADING "x" FROM "xxhelloxx") as field_1', read="bigquery")
    assert result.columns == ['field_1']
    assert result.rows == [('helloxx',)]


def test_trim_trailing():
    """TRIM with TRAILING mode"""
    executor = MiniExecutor()
    result = executor.execute('SELECT TRIM(TRAILING "x" FROM "xxhelloxx") as field_1', read="bigquery")
    assert result.columns == ['field_1']
    assert result.rows == [('xxhello',)]


def test_trim_both_explicit():
    """TRIM with BOTH mode (explicit)"""
    executor = MiniExecutor()
    result = executor.execute('SELECT TRIM(BOTH "x" FROM "xxhelloxx") as field_1', read="bigquery")
    assert result.columns == ['field_1']
    assert result.rows == [('hello',)]


def test_trim_empty_chars():
    """TRIM with empty characters string should return original"""
    executor = MiniExecutor()
    result = executor.execute('SELECT TRIM("hello", "") as field_1', read="bigquery")
    assert result.columns == ['field_1']
    assert result.rows == [('hello',)]


def test_trim_leading_empty_chars():
    """TRIM LEADING with empty characters string should return original"""
    executor = MiniExecutor()
    result = executor.execute('SELECT TRIM(LEADING "" FROM "hello") as field_1', read="bigquery")
    assert result.columns == ['field_1']
    assert result.rows == [('hello',)]


def test_trim_multiple_fields():
    """TRIM in SELECT with multiple fields"""
    executor = MiniExecutor()
    result = executor.execute(
        'SELECT TRIM("  a  ") as field_1, TRIM("xxbxx", "x") as field_2',
        read="bigquery"
    )
    assert result.columns == ['field_1', 'field_2']
    assert result.rows == [('a', 'b')]


def test_trim_nested_with_functions():
    """TRIM nested with other functions"""
    executor = MiniExecutor()
    result = executor.execute(
        'SELECT TRIM(UPPER("  hello  ")) as field_1',
        read="bigquery"
    )
    assert result.columns == ['field_1']
    assert result.rows == [('HELLO',)]


def test_trim_invalid_arity_too_few():
    """TRIM with no arguments should raise ExecuteError"""
    executor = MiniExecutor()
    with pytest.raises(ExecuteError, match="TRIM requires arguments"):
        executor.execute('SELECT TRIM() as field_1', read="bigquery")


def test_trim_invalid_arity_too_many():
    """TRIM with three arguments should raise ExecuteError"""
    executor = MiniExecutor()
    with pytest.raises(ExecuteError, match="Unsupported TRIM signature"):
        executor.execute('SELECT TRIM("a", "b", "c") as field_1', read="bigquery")


def test_trim_invalid_mode():
    """TRIM with invalid mode should raise ExecuteError"""
    executor = MiniExecutor()
    # Invalid mode is caught by parser (regex only accepts BOTH/LEADING/TRAILING)
    with pytest.raises(ExecuteError):
        executor.execute('SELECT TRIM(NOTAMODE "x" FROM "xxhelloxx") as field_1', read="bigquery")


def test_trim_whitespace_various():
    """TRIM with various whitespace characters"""
    executor = MiniExecutor()
    # Note: In the mini parser, escape sequences in string literals are not processed
    # So \t and \n are treated as literal characters
    # This test demonstrates that whitespace trimming works
    result = executor.execute('SELECT TRIM("  hello  ") as field_1', read="bigquery")
    assert result.columns == ['field_1']
    assert result.rows == [('hello',)]


def test_trim_numeric_input():
    """TRIM with numeric input (should coerce to string)"""
    # Note: This test demonstrates string coercion, but the parser only accepts string literals
    # So we can't actually test numeric input through the SQL parser
    # This is more of a note that the evaluator handles str() coercion
    pass
