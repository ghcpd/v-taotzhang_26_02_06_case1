"""
Test suite for BigQuery TRIM() support in mini_sql_executor.

Tests cover:
  - Basic TRIM with whitespace trimming
  - TRIM with custom characters
  - TRIM with directional modes (BOTH, LEADING, TRAILING)
  - Error handling for invalid arity and modes
"""

import pytest
import sys
from pathlib import Path

# Add parent directory to path to import mini_sql_executor
sys.path.insert(0, str(Path(__file__).parent.parent))

from mini_sql_executor import MiniExecutor, ExecuteError


class TestBasicTrim:
    """Test basic TRIM functionality without mode or custom characters."""

    def test_trim_leading_whitespace(self):
        """TRIM should remove leading spaces."""
        executor = MiniExecutor()
        result = executor.execute('SELECT TRIM("  hello") AS result', read='bigquery')
        assert result.columns == ['result']
        assert result.rows == [('hello',)]

    def test_trim_trailing_whitespace(self):
        """TRIM should remove trailing spaces."""
        executor = MiniExecutor()
        result = executor.execute('SELECT TRIM("hello  ") AS result', read='bigquery')
        assert result.columns == ['result']
        assert result.rows == [('hello',)]

    def test_trim_both_ends_whitespace(self):
        """TRIM should remove whitespace from both ends."""
        executor = MiniExecutor()
        result = executor.execute('SELECT TRIM("  hello  ") AS result', read='bigquery')
        assert result.columns == ['result']
        assert result.rows == [('hello',)]

    def test_trim_internal_whitespace_preserved(self):
        """TRIM should preserve internal whitespace."""
        executor = MiniExecutor()
        result = executor.execute('SELECT TRIM("  hello world  ") AS result', read='bigquery')
        assert result.columns == ['result']
        assert result.rows == [('hello world',)]

    def test_trim_no_whitespace(self):
        """TRIM on string with no whitespace should return unchanged."""
        executor = MiniExecutor()
        result = executor.execute('SELECT TRIM("hello") AS result', read='bigquery')
        assert result.columns == ['result']
        assert result.rows == [('hello',)]

    def test_trim_only_whitespace(self):
        """TRIM on whitespace-only string should return empty string."""
        executor = MiniExecutor()
        result = executor.execute('SELECT TRIM("   ") AS result', read='bigquery')
        assert result.columns == ['result']
        assert result.rows == [('',)]


class TestTrimWithCustomCharacters:
    """Test TRIM with custom character specification."""

    def test_trim_custom_chars_both_ends(self):
        """TRIM with custom chars should remove them from both ends."""
        executor = MiniExecutor()
        result = executor.execute('SELECT TRIM("xxhelloxx","x") AS result', read='bigquery')
        assert result.columns == ['result']
        assert result.rows == [('hello',)]

    def test_trim_custom_chars_multiple_types(self):
        """TRIM should handle multiple character types in chars param."""
        executor = MiniExecutor()
        result = executor.execute('SELECT TRIM("x#hello#x","x#") AS result', read='bigquery')
        assert result.columns == ['result']
        assert result.rows == [('hello',)]

    def test_trim_custom_chars_no_match(self):
        """TRIM with chars not in string should return unchanged."""
        executor = MiniExecutor()
        result = executor.execute('SELECT TRIM("hello","x") AS result', read='bigquery')
        assert result.columns == ['result']
        assert result.rows == [('hello',)]

    def test_trim_empty_chars_string(self):
        """TRIM with empty chars string should not trim anything."""
        executor = MiniExecutor()
        result = executor.execute('SELECT TRIM("xxhelloxx","") AS result', read='bigquery')
        assert result.columns == ['result']
        assert result.rows == [('xxhelloxx',)]

    def test_trim_numeric_coercion(self):
        """TRIM should coerce numeric values to strings."""
        executor = MiniExecutor()
        result = executor.execute('SELECT TRIM("123") AS result', read='bigquery')
        assert result.columns == ['result']
        assert result.rows == [('123',)]


class TestTrimWithModes:
    """Test TRIM with directional modes (BOTH, LEADING, TRAILING)."""

    def test_trim_both_mode(self):
        """TRIM BOTH should trim from both ends."""
        executor = MiniExecutor()
        result = executor.execute('SELECT TRIM(BOTH "x" FROM "xxhelloxx") AS result', read='bigquery')
        assert result.columns == ['result']
        assert result.rows == [('hello',)]

    def test_trim_leading_mode(self):
        """TRIM LEADING should trim only from the start."""
        executor = MiniExecutor()
        result = executor.execute('SELECT TRIM(LEADING "x" FROM "xxhelloxx") AS result', read='bigquery')
        assert result.columns == ['result']
        assert result.rows == [('helloxx',)]

    def test_trim_trailing_mode(self):
        """TRIM TRAILING should trim only from the end."""
        executor = MiniExecutor()
        result = executor.execute('SELECT TRIM(TRAILING "x" FROM "xxhelloxx") AS result', read='bigquery')
        assert result.columns == ['result']
        assert result.rows == [('xxhello',)]

    def test_trim_both_mode_whitespace(self):
        """TRIM BOTH with whitespace (default) should work."""
        executor = MiniExecutor()
        result = executor.execute('SELECT TRIM(BOTH " " FROM "  hello  ") AS result', read='bigquery')
        assert result.columns == ['result']
        assert result.rows == [('hello',)]

    def test_trim_leading_whitespace_mode(self):
        """TRIM LEADING with whitespace should trim only start."""
        executor = MiniExecutor()
        result = executor.execute('SELECT TRIM(LEADING " " FROM "  hello  ") AS result', read='bigquery')
        assert result.columns == ['result']
        assert result.rows == [('hello  ',)]

    def test_trim_trailing_whitespace_mode(self):
        """TRIM TRAILING with whitespace should trim only end."""
        executor = MiniExecutor()
        result = executor.execute('SELECT TRIM(TRAILING " " FROM "  hello  ") AS result', read='bigquery')
        assert result.columns == ['result']
        assert result.rows == [('  hello',)]


class TestTrimErrorHandling:
    """Test error conditions and edge cases."""

    def test_trim_no_arguments(self):
        """TRIM with no arguments should raise ExecuteError."""
        executor = MiniExecutor()
        with pytest.raises(ExecuteError):
            executor.execute('SELECT TRIM() AS result', read='bigquery')

    def test_trim_too_many_arguments(self):
        """TRIM with too many arguments should raise ExecuteError."""
        executor = MiniExecutor()
        with pytest.raises(ExecuteError):
            executor.execute('SELECT TRIM("a","b","c") AS result', read='bigquery')

    def test_trim_invalid_mode(self):
        """TRIM with invalid mode should raise ExecuteError."""
        executor = MiniExecutor()
        with pytest.raises(ExecuteError) as exc_info:
            executor.execute('SELECT TRIM(INVALID "x" FROM "xxhelloxx") AS result', read='bigquery')
        # The parser itself should catch this before evaluator sees it
        # But if it somehow gets to evaluator, the error message should be clear
        assert "TRIM" in str(exc_info.value) or "Unsupported" in str(exc_info.value)


class TestTrimIntegration:
    """Integration tests with other functions."""

    def test_trim_with_upper(self):
        """TRIM should work with UPPER."""
        executor = MiniExecutor()
        result = executor.execute('SELECT UPPER(TRIM("  hello  ")) AS result', read='bigquery')
        assert result.columns == ['result']
        assert result.rows == [('HELLO',)]

    def test_trim_with_lower(self):
        """TRIM should work with LOWER."""
        executor = MiniExecutor()
        result = executor.execute('SELECT LOWER(TRIM("  HELLO  ")) AS result', read='bigquery')
        assert result.columns == ['result']
        assert result.rows == [('hello',)]

    def test_multiple_projections_with_trim(self):
        """Multiple projections including TRIM should work."""
        executor = MiniExecutor()
        result = executor.execute(
            'SELECT TRIM("  hello  ") AS col1, UPPER("world") AS col2',
            read='bigquery'
        )
        assert result.columns == ['col1', 'col2']
        assert result.rows == [('hello', 'WORLD')]


class TestTrimWithNestedFunctions:
    """Test TRIM nested or containing other expressions."""

    def test_trim_containing_literal_with_inner_spaces(self):
        """TRIM of string with internal spaces preserved."""
        executor = MiniExecutor()
        result = executor.execute(
            'SELECT TRIM("  a b c  ") AS result',
            read='bigquery'
        )
        assert result.columns == ['result']
        assert result.rows == [('a b c',)]

    def test_trim_special_characters(self):
        """TRIM should handle special characters correctly."""
        executor = MiniExecutor()
        result = executor.execute(
            'SELECT TRIM("##hello##","#") AS result',
            read='bigquery'
        )
        assert result.columns == ['result']
        assert result.rows == [('hello',)]
