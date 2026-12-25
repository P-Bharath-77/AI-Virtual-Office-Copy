"""API contract and read-only guarantees against the existing database."""

import sqlite3
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient

from app.config import DATABASE_PATH
from app.database import get_connection
from app.main import app

client = TestClient(app)


def test_health_and_employee_response_match_sqlite() -> None:
    assert client.get("/api/v1/health").json() == {"status": "ok"}
    with sqlite3.connect(f"{DATABASE_PATH.as_uri()}?mode=ro", uri=True) as connection:
        expected = [
            {"id": row[0], "name": row[1], "role": row[2], "availability": row[3]}
            for row in connection.execute(
                "SELECT id,name,role,availability FROM employees ORDER BY id"
            )
        ]
    response = client.get("/api/v1/employees")
    assert response.status_code == 200
    assert response.json() == {"items": expected, "count": len(expected)}
    assert all(isinstance(item["id"], int) for item in response.json()["items"])


def test_task_response_and_employee_filter_match_sqlite() -> None:
    connection = sqlite3.connect(f"{DATABASE_PATH.as_uri()}?mode=ro", uri=True)
    try:
        expected = [
            {
                "id": row[0], "title": row[1], "description": row[2],
                "employee_id": row[3], "employee_name": row[4], "status": row[5],
                "workflow_stage": row[6], "qa_result": row[7],
            }
            for row in connection.execute(
                """SELECT t.id,t.title,t.description,t.employee_id,e.name,t.status,
                          t.workflow_stage,t.qa_result FROM tasks t JOIN employees e
                          ON e.id=t.employee_id ORDER BY t.id"""
            )
        ]
    finally:
        connection.close()
    all_tasks = client.get("/api/v1/tasks")
    filtered = client.get("/api/v1/tasks", params={"employee_id": 2})
    assert all_tasks.status_code == filtered.status_code == 200
    assert all_tasks.json() == {"items": expected, "count": len(expected)}
    assert filtered.json()["count"] >= 1
    assert all(task["employee_id"] == 2 for task in filtered.json()["items"])
    assert all(isinstance(task["employee_id"], int) for task in all_tasks.json()["items"])


def test_invalid_employee_filters_are_rejected() -> None:
    assert client.get("/api/v1/tasks", params={"employee_id": 0}).status_code == 422
    assert client.get("/api/v1/tasks", params={"employee_id": 99999}).status_code == 404
    assert client.get("/api/v1/tasks", params={"employee_id": "nope"}).status_code == 422


def test_read_only_connection_and_no_write_endpoint() -> None:
    dependency = get_connection()
    connection = next(dependency)
    try:
        assert connection.execute("PRAGMA query_only").fetchone()[0] == 1
        with pytest.raises(sqlite3.OperationalError, match="readonly"):
            connection.execute("UPDATE employees SET name='Changed' WHERE id=1")
    finally:
        dependency.close()
    assert client.post("/api/v1/tasks", json={}).status_code == 405


def test_cors_allows_only_configured_local_vite_origins() -> None:
    allowed = client.options(
        "/api/v1/employees",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert allowed.status_code == 200
    assert allowed.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_parallel_read_requests_succeed() -> None:
    def read_pair(_index: int) -> tuple[int, int]:
        return (
            client.get("/api/v1/employees").status_code,
            client.get("/api/v1/tasks").status_code,
        )

    with ThreadPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(read_pair, range(8)))
    assert all(result == (200, 200) for result in results)

