"""Read-only SQLite connection dependency. This module never initializes schema."""

import sqlite3
from collections.abc import Generator

from fastapi import HTTPException

from app.config import DATABASE_PATH


def get_connection() -> Generator[sqlite3.Connection, None, None]:
    """Yield a query-only connection to the existing SQLite file."""
    if not DATABASE_PATH.is_file():
        raise HTTPException(status_code=503, detail="Existing office database is unavailable")

    connection: sqlite3.Connection | None = None
    try:
        # FastAPI may create and close a sync dependency on different worker threads.
        connection = sqlite3.connect(
            f"{DATABASE_PATH.as_uri()}?mode=ro",
            uri=True,
            timeout=5,
            check_same_thread=False,
        )
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA query_only=ON")
        yield connection
    except sqlite3.Error as error:
        raise HTTPException(status_code=503, detail="Could not read the office database") from error
    finally:
        if connection is not None:
            connection.close()
