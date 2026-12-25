"""Read-only FastAPI application for the existing office database."""

import sqlite3

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import VITE_ORIGINS
from app.routes import employees, health, tasks

app = FastAPI(title="AI Virtual Office API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(VITE_ORIGINS),
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["Content-Type"],
)


@app.exception_handler(sqlite3.Error)
async def sqlite_error_handler(_request: Request, _error: sqlite3.Error) -> JSONResponse:
    return JSONResponse(status_code=503, content={"detail": "Could not read the office database"})


app.include_router(health.router, prefix="/api/v1", tags=["health"])
app.include_router(employees.router, prefix="/api/v1", tags=["employees"])
app.include_router(tasks.router, prefix="/api/v1", tags=["tasks"])
