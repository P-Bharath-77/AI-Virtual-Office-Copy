"""Task read queries."""

import sqlite3

from app.schemas import TaskRecord


def employee_exists(connection: sqlite3.Connection, employee_id: int) -> bool:
    return connection.execute(
        "SELECT 1 FROM employees WHERE id=?", (employee_id,)
    ).fetchone() is not None


def list_tasks(
    connection: sqlite3.Connection, employee_id: int | None = None
) -> list[TaskRecord]:
    sql = """SELECT t.id, t.title, t.description, t.employee_id,
                    e.name AS employee_name, t.status, t.workflow_stage, t.qa_result
             FROM tasks t JOIN employees e ON e.id=t.employee_id"""
    parameters: tuple[int, ...] = ()
    if employee_id is not None:
        sql += " WHERE t.employee_id=?"
        parameters = (employee_id,)
    sql += " ORDER BY t.id"
    rows = connection.execute(sql, parameters).fetchall()
    return [TaskRecord(**dict(row)) for row in rows]
