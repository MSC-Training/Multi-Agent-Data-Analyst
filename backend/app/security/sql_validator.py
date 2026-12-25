
from sqlglot import parse
from sqlglot.errors import ParseError


class SQLValidationError(ValueError):
    """Raised when an SQL query violates read-only query rules."""


ALLOWED_QUERY_TYPES = {
    "select",
    "union",
    "intersect",
    "except",
}

FORBIDDEN_NODE_TYPES = {
    "insert",
    "update",
    "delete",
    "merge",
    "create",
    "drop",
    "alter",
    "command",
    "into",
    "lock",
}


def validate_read_only_query(query: str) -> None:
    """Validate that SQL contains exactly one read-only query.

    Args:
        query: SQL query written for PostgreSQL.

    Raises:
        SQLValidationError: If the query is empty, invalid,
            contains multiple statements, or includes forbidden operations.
    """
    if not query or not query.strip():
        raise SQLValidationError("SQL query cannot be empty.")

    try:
        statements = parse(query, read="postgres")
    except ParseError as exc:
        raise SQLValidationError(
            "SQL query contains invalid syntax."
        ) from exc

    if len(statements) != 1 or statements[0] is None:
        raise SQLValidationError(
            "Only one SQL statement is allowed."
        )

    statement = statements[0]

    if statement.key not in ALLOWED_QUERY_TYPES:
        raise SQLValidationError(
            "Only SELECT queries are allowed."
        )

    for node in statement.walk():
        if node.key in FORBIDDEN_NODE_TYPES:
            raise SQLValidationError(
                f"Forbidden SQL operation detected: {node.key}."
            )
