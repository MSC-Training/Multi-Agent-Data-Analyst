
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI

from .db.connection import open_pool, close_pool


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Manage the database connection pool during application lifespan."""

    open_pool()

    try:
        yield
    finally:
        close_pool()


app = FastAPI(
    title="Multi-Agent Data Analyst",
    description="A multi-agent system for answering business data questions.",
    version="0.1.0",
    lifespan=lifespan,
)
