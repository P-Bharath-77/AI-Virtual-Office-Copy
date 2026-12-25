"""API and read-only database health check."""

import sqlite3

from fastapi import APIRouter, Depends

from app.database import get_connection
from app.schemas import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health(connection: sqlite3.Connection = Depends(get_connection)) -> HealthResponse:
    connection.execute("SELECT 1").fetchone()
    return HealthResponse(status="ok")
