"""Employee read endpoints."""

import sqlite3

from fastapi import APIRouter, Depends

from app.database import get_connection
from app.schemas import EmployeeListResponse
from app.services.employees import list_employees

router = APIRouter()


@router.get("/employees", response_model=EmployeeListResponse)
def get_employees(
    connection: sqlite3.Connection = Depends(get_connection),
) -> EmployeeListResponse:
    employees = list_employees(connection)
    return EmployeeListResponse(items=employees, count=len(employees))
