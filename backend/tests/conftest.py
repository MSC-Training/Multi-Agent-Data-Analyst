from collections.abc import Generator

import pytest

from backend.app.db.connection import close_pool, open_pool


@pytest.fixture(scope="session")
def database_pool() -> Generator[None, None, None]:
    """Keep one PostgreSQL connection pool open for database tests."""
    open_pool()
    try:
        yield
    finally:
        close_pool()
