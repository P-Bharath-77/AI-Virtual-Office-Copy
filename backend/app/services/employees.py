"""Employee read queries."""

import sqlite3

from app.schemas import EmployeeRecord


def list_employees(connection: sqlite3.Connection) -> list[EmployeeRecord]:
    rows = connection.execute(
        "SELECT id, name, role, availability FROM employees ORDER BY id"
    ).fetchall()
    return [EmployeeRecord(**dict(row)) for row in rows]
