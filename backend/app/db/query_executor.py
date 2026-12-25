
from dataclasses import dataclass
from typing import Any

from psycopg.rows import dict_row

from ..core.config import settings
from ..security.sql_validator import validate_read_only_query
from .connection import get_connection


@dataclass
class QueryResult:
    """Represent the result of a read-only SQL query."""

    columns: list[str]
    rows: list[dict[str, Any]]
    row_count: int
    truncated: bool


def execute_query(query: str) -> QueryResult:
    """Validate and execute a read-only SQL query.

    Args:
        query: SQL SELECT query to execute.

    Returns:
        QueryResult containing column names and returned rows.

    Raises:
        SQLValidationError: If the query violates SQL safety rules.
        psycopg.Error: If PostgreSQL reports an execution error.
    """
    validate_read_only_query(query)

    clean_query = query.strip().rstrip(";")

    limited_query = f"""
        SELECT *
        FROM ({clean_query}) AS query_result
        LIMIT %s
    """

    with get_connection() as connection:
        with connection.transaction():
            connection.execute("SET TRANSACTION READ ONLY")

            connection.execute(
                "SELECT set_config('statement_timeout', %s, true)",
                (f"{settings.QUERY_TIMEOUT}s",),
            )

            with connection.cursor(row_factory=dict_row) as cursor:
                cursor.execute(
                    limited_query,
                    (settings.MAX_ROWS + 1,),
                )

                columns = [
                    column.name
                    for column in cursor.description
                ]

                rows = cursor.fetchmany(settings.MAX_ROWS + 1)

                truncated = len(rows) > settings.MAX_ROWS
                rows = rows[:settings.MAX_ROWS]

    return QueryResult(
        columns=columns,
        rows=rows,
        row_count=len(rows),
        truncated=truncated,
    )
