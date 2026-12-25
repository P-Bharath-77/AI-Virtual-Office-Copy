"""Task read endpoints with optional employee filtering."""

import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Query

from app.database import get_connection
from app.schemas import TaskListResponse
from app.services.tasks import employee_exists, list_tasks

router = APIRouter()


@router.get("/tasks", response_model=TaskListResponse)
def get_tasks(
    employee_id: int | None = Query(default=None, gt=0),
    connection: sqlite3.Connection = Depends(get_connection),
) -> TaskListResponse:
    if employee_id is not None and not employee_exists(connection, employee_id):
        raise HTTPException(status_code=404, detail=f"Employee {employee_id} was not found")
    tasks = list_tasks(connection, employee_id)
    return TaskListResponse(items=tasks, count=len(tasks))
