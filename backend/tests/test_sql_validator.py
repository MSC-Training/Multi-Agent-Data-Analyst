
import pytest

from backend.app.security.sql_validator import (
    SQLValidationError,
    validate_read_only_query,
)


@pytest.mark.parametrize(
    "query",
    [
        "SELECT * FROM customers",
        "SELECT * FROM orders WHERE order_id = 1",
        """
        SELECT c.company_name, o.order_id
        FROM customers AS c
        JOIN orders AS o
            ON c.customer_id = o.customer_id
        """,
        """
        WITH customer_orders AS (
            SELECT customer_id, COUNT(*) AS order_count
            FROM orders
            GROUP BY customer_id
        )
        SELECT * FROM customer_orders
        """,
        """
        SELECT customer_id FROM customers
        UNION
        SELECT customer_id FROM orders
        """,
    ],
)
def test_accept_valid_select_queries(query: str) -> None:
    """Accept valid read-only SELECT queries."""
    validate_read_only_query(query)


@pytest.mark.parametrize(
    "query",
    [
        "DELETE FROM customers",
        "INSERT INTO customers (customer_id) VALUES ('TEST')",
        "UPDATE customers SET city = 'London'",
        "DROP TABLE customers",
        "ALTER TABLE customers ADD COLUMN test_column TEXT",
        "CREATE TABLE test_table (id INT)",
        "SELECT * INTO customers_backup FROM customers",
        "SELECT * FROM customers; DELETE FROM customers",
        """
        WITH deleted AS (
            DELETE FROM customers
            RETURNING *
        )
        SELECT * FROM deleted
        """,
        "SELECT * FROM customers FOR UPDATE",
        "SELECT * FROM customers FOR SHARE",
        "SELECT * FROM customers FOR NO KEY UPDATE",
        "SELECT * FROM customers FOR KEY SHARE",
    ],
)
def test_reject_unsafe_queries(query: str) -> None:
    """Reject queries containing forbidden SQL operations."""
    with pytest.raises(SQLValidationError):
        validate_read_only_query(query)


@pytest.mark.parametrize(
    "query",
    [
        "",
        "   ",
        "SELECT FROM",
    ],
)
def test_reject_empty_or_invalid_queries(query: str) -> None:
    """Reject empty queries and invalid SQL syntax."""
    with pytest.raises(SQLValidationError):
        validate_read_only_query(query)