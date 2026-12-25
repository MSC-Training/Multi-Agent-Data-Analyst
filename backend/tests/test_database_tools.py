
import json

import pytest

from backend.app.core.config import settings
from backend.app.db.connection import open_pool, close_pool
from backend.app.security.sql_validator import SQLValidationError
from backend.app.tools.database_tools import (
    get_database_schema,
    run_sql_query,
)


@pytest.fixture(scope="module", autouse=True)
def database_pool():
    """Open and close the database connection pool for these tests."""
    open_pool()
    yield
    close_pool()


def test_get_database_schema() -> None:
    """Return database tables and their structural information."""
    result = get_database_schema.invoke({})
    schema = json.loads(result)

    table_names = {
        table["table_name"]
        for table in schema
    }

    assert "customers" in table_names
    assert "orders" in table_names
    assert "products" in table_names

    customers_table = next(
        table for table in schema
        if table["table_name"] == "customers"
    )

    assert "customer_id" in customers_table["columns"]


def test_run_sql_query() -> None:
    """Execute a SELECT query and return structured results."""
    result = run_sql_query.invoke(
        {"query": "SELECT COUNT(*) AS customer_count FROM customers"}
    )

    data = json.loads(result)

    assert data["columns"] == ["customer_count"]
    assert data["rows"][0]["customer_count"] == 91
    assert data["row_count"] == 1
    assert data["truncated"] is False


def test_run_sql_query_respects_max_rows() -> None:
    """Limit the number of rows returned by the database tool."""
    query = (
        f"SELECT generate_series(1, {settings.MAX_ROWS + 10}) AS number"
    )

    result = run_sql_query.invoke({"query": query})
    data = json.loads(result)

    assert data["row_count"] == settings.MAX_ROWS
    assert data["truncated"] is True


@pytest.mark.parametrize(
    "query",
    [
        "DELETE FROM customers",
        "UPDATE customers SET city = 'London'",
        "INSERT INTO customers (customer_id) VALUES ('TEST')",
    ],
)
def test_run_sql_query_rejects_unsafe_queries(query: str) -> None:
    """Reject write operations passed to the database tool."""
    with pytest.raises(SQLValidationError):
        run_sql_query.invoke({"query": query})
