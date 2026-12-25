"""Simple rule-based assignment and QA workflow."""

from app.database import assign_task, list_employees
from app.models import Employee, Task


def suggest_employee_role(title: str, description: str = "") -> str:
    """Suggest a role using specific actions before broad task context."""
    text = f"{title} {description}".casefold()
    design_terms = ("design", "mockup", "wireframe", "prototype", "visual layout")
    qa_terms = ("qa", "quality assurance", "test", "testing", "verify", "validate")
    development_terms = (
        "build", "code", "coding", "implement", "develop", "development", "fix",
        "integrate", "integration", "bug", "feature", "program", "api", "database", "script",
    )
    if any(term in text for term in design_terms):
        return "UI/UX Designer"
    if any(term in text for term in qa_terms):
        return "QA Tester"
    if any(term in text for term in development_terms):
        return "Developer"
    return "Manager"


def employee_for_role(role: str, employees: list[Employee]) -> Employee:
    for employee in employees:
        if employee.role == role:
            return employee
    raise ValueError(f"No employee has the role {role!r}")


def assign_by_role(
    task_id: int, title: str, description: str = "", db_path: str | None = None
) -> Task:
    """Assign a task to the employee selected by the simple role rules."""
    role = suggest_employee_role(title, description)
    employee = employee_for_role(role, list_employees(db_path) if db_path else list_employees())
    return assign_task(task_id, employee.id, db_path) if db_path else assign_task(task_id, employee.id)
