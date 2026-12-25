
import pytest

from backend.app.core.config import settings
from backend.app.db.connection import open_pool, close_pool
from backend.app.db.query_executor import execute_query
from backend.app.security.sql_validator import SQLValidationError


@pytest.fixture(scope="module", autouse=True)
def database_pool():
    """Open the database connection pool for this test module."""
    open_pool()
    yield
    close_pool()


def test_execute_select_query() -> None:
    """Execute a SELECT query and return its results."""
    result = execute_query(
        "SELECT COUNT(*) AS customer_count FROM customers"
    )

    assert result.columns == ["customer_count"]
    assert result.rows[0]["customer_count"] == 91
    assert result.row_count == 1
    assert result.truncated is False


def test_execute_query_respects_max_rows() -> None:
    """Return no more than the configured maximum number of rows."""
    query = f"SELECT generate_series(1, {settings.MAX_ROWS + 10}) AS number"

    result = execute_query(query)

    assert result.row_count == settings.MAX_ROWS
    assert len(result.rows) == settings.MAX_ROWS
    assert result.truncated is True


@pytest.mark.parametrize(
    "query",
    [
        "DELETE FROM customers",
        "UPDATE customers SET city = 'London'",
        "INSERT INTO customers (customer_id) VALUES ('TEST')",
    ],
)
def test_reject_unsafe_queries(query: str) -> None:
    """Reject write operations before executing them."""
    with pytest.raises(SQLValidationError):
        execute_query(query)
