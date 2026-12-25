
from contextlib import contextmanager
from typing import Iterator

from psycopg import Connection
from psycopg.conninfo import make_conninfo
from psycopg_pool import ConnectionPool

from ..core.config import settings


def build_connection_string() -> str:
    """Build a PostgreSQL connection string from application settings."""
    return make_conninfo(
        host=settings.POSTGRES_HOST,
        port=settings.POSTGRES_PORT,
        dbname=settings.POSTGRES_DB,
        user=settings.POSTGRES_USER,
        password=settings.AGENT_DB_PASSWORD.get_secret_value(),
    )


connection_pool = ConnectionPool(
    conninfo=build_connection_string(),
    min_size=1,
    max_size=5,
    open=False,
)


def open_pool() -> None:
    """Open the PostgreSQL connection pool and wait for initialization."""
    connection_pool.open(wait=True)


def close_pool() -> None:
    """Close all connections managed by the pool."""
    connection_pool.close()


@contextmanager
def get_connection() -> Iterator[Connection]:
    """Get a connection from the pool and return it after use."""
    with connection_pool.connection() as connection:
        yield connection
