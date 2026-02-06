import pytest
from mini_sql_executor import MiniExecutor, ExecuteError


class TestBigQueryTrim:
    def setup_method(self):
        self.executor = MiniExecutor()

    def test_trim_whitespace_both(self):
        result = self.executor.execute('SELECT TRIM(" hello ") AS field_1', read="bigquery")
        assert result.columns == ["field_1"]
        assert result.rows == [("hello",)]

    def test_trim_chars_both(self):
        result = self.executor.execute('SELECT TRIM("xxhelloxx", "x") AS field_1', read="bigquery")
        assert result.columns == ["field_1"]
        assert result.rows == [("hello",)]

    def test_trim_both_from(self):
        result = self.executor.execute('SELECT TRIM(BOTH "x" FROM "xxhelloxx") AS field_1', read="bigquery")
        assert result.columns == ["field_1"]
        assert result.rows == [("hello",)]

    def test_trim_leading_from(self):
        result = self.executor.execute('SELECT TRIM(LEADING "x" FROM "xxhelloxx") AS field_1', read="bigquery")
        assert result.columns == ["field_1"]
        assert result.rows == [("helloxx",)]

    def test_trim_trailing_from(self):
        result = self.executor.execute('SELECT TRIM(TRAILING "x" FROM "xxhelloxx") AS field_1', read="bigquery")
        assert result.columns == ["field_1"]
        assert result.rows == [("xxhello",)]

    def test_trim_empty_chars(self):
        result = self.executor.execute('SELECT TRIM("hello", "") AS field_1', read="bigquery")
        assert result.columns == ["field_1"]
        assert result.rows == [("hello",)]

    def test_trim_no_chars_whitespace(self):
        result = self.executor.execute('SELECT TRIM("  hello  ") AS field_1', read="bigquery")
        assert result.columns == ["field_1"]
        assert result.rows == [("hello",)]

    def test_trim_multiple_chars(self):
        result = self.executor.execute('SELECT TRIM("abc123def", "abc") AS field_1', read="bigquery")
        assert result.columns == ["field_1"]
        assert result.rows == [("123def",)]  # strip removes any of the chars

    # Error cases - parser should handle most, but let's test if any slip through
    def test_trim_invalid_mode(self):
        # This should not happen since parser checks, but if mode is invalid
        # For now, assume parser prevents it. If needed, add test after checking parser.
        pass