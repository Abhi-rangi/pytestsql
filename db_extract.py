"""
Data extraction from MySQL for use in pytest (PDE: Parameterized Data Extraction).
Provides connection fixture and helpers to run queries and get rows for parametrized tests.
"""
import pymysql
from typing import Any

from config import MYSQL_CONFIG


def get_connection(**overrides):
    """Create a new MySQL connection. Overrides can override MYSQL_CONFIG keys."""
    cfg = {**MYSQL_CONFIG, **overrides}
    return pymysql.connect(
        host=cfg["host"],
        port=cfg["port"],
        user=cfg["user"],
        password=cfg["password"],
        database=cfg["database"],
        charset=cfg["charset"],
        cursorclass=pymysql.cursors.DictCursor,
    )


def execute_query(conn, sql: str, args: tuple = ()) -> list[dict[str, Any]]:
    """Execute a SELECT and return all rows as list of dicts."""
    with conn.cursor() as cur:
        cur.execute(sql, args or ())
        return cur.fetchall()


def execute_scalar(conn, sql: str, args: tuple = ()) -> Any:
    """Execute a query and return the single value of the first row, first column."""
    rows = execute_query(conn, sql, args)
    if not rows:
        return None
    first_row = rows[0]
    return first_row[list(first_row.keys())[0]] if first_row else None


def extract_rows_for_parametrize(conn, sql: str, args: tuple = ()) -> list[tuple]:
    """
    Extract rows from MySQL and return them as list of tuples for @pytest.mark.parametrize.
    Each row becomes one test case. Column names become parameter names if you use
    a single tuple of (row_dict,) or unpack columns explicitly.
    """
    rows = execute_query(conn, sql, args)
    return [tuple(r.values()) for r in rows]


def extract_row_dicts_for_parametrize(conn, sql: str, args: tuple = ()) -> list[tuple]:
    """
    Extract rows as list of (row_dict,) for parametrize. In the test, receive one arg: the row dict.
    """
    rows = execute_query(conn, sql, args)
    return [(r,) for r in rows]
