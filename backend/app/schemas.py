"""Typed, read-only API response shapes."""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str


class EmployeeRecord(BaseModel):
    id: int
    name: str
    role: str
    availability: str


class EmployeeListResponse(BaseModel):
    items: list[EmployeeRecord]
    count: int


class TaskRecord(BaseModel):
    id: int
    title: str
    description: str
    employee_id: int
    employee_name: str
    status: str
    workflow_stage: str
    qa_result: str | None


class TaskListResponse(BaseModel):
    items: list[TaskRecord]
    count: int
