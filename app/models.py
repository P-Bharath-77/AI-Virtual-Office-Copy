"""Data models used by the office application."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Employee:
    id: int
    name: str
    role: str
    availability: str


@dataclass(frozen=True)
class Task:
    id: int
    title: str
    description: str
    employee_id: int
    employee_name: str
    status: str
    workflow_stage: str
    qa_result: str | None


@dataclass(frozen=True)
class Activity:
    id: int
    task_id: int | None
    task_title: str
    event_type: str
    details: str
    created_at: str
