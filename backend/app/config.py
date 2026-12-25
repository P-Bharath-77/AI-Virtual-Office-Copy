"""Backend settings anchored to the existing project database."""

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = Path(
    os.environ.get("AI_OFFICE_DATABASE_PATH", PROJECT_ROOT / "data" / "office.db")
).expanduser().resolve()

VITE_ORIGINS = (
    "http://localhost:5173",
    "http://127.0.0.1:5173",
)
