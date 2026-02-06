import os
import sys
import pytest

# Ensure project root is on sys.path so tests can import the module directly
ROOT = os.path.dirname(os.path.dirname(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from mini_sql_executor import MiniExecutor, ExecuteError


def execute_scalar(sql: str):
    res = MiniExecutor().execute(sql, read="bigquery")
    return res.rows[0][0]


def test_trim_whitespace():
    assert execute_scalar('SELECT TRIM(" hello ") as field_1') == "hello"


def test_trim_chars():
    assert execute_scalar('SELECT TRIM("xxhelloxx","x") as field_1') == "hello"


def test_trim_leading():
    assert execute_scalar('SELECT TRIM(LEADING "x" FROM "xxhelloxx") as field_1') == "helloxx"


def test_trim_trailing():
    assert execute_scalar('SELECT TRIM(TRAILING "x" FROM "xxhelloxx") as field_1') == "xxhello"


def test_trim_both():
    assert execute_scalar('SELECT TRIM(BOTH "x" FROM "xxhelloxx") as field_1') == "hello"


def test_trim_empty_chars_noop():
    assert execute_scalar('SELECT TRIM("abc", "") as field_1') == "abc"


def test_trim_no_args_raises():
    with pytest.raises(ExecuteError):
        MiniExecutor().execute('SELECT TRIM() as field_1', read="bigquery")


def test_trim_too_many_args_raises():
    with pytest.raises(ExecuteError):
        MiniExecutor().execute('SELECT TRIM("a","b","c") as field_1', read="bigquery")
