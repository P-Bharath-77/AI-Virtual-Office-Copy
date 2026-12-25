"""Confirmation rules for creating and assigning a task from the desktop UI."""

from collections.abc import Callable, Sequence

from app.models import Employee, Task


def matching_title_tasks(title: str, tasks: Sequence[Task]) -> list[Task]:
    """Return tasks whose titles match after trimming and case folding."""
    normalized_title = title.strip().casefold()
    if not normalized_title:
        return []
    return [task for task in tasks if task.title.strip().casefold() == normalized_title]


def create_task_after_confirmation(
    title: str,
    description: str,
    selected_employee: Employee,
    suggested_role: str,
    existing_tasks: Sequence[Task],
    confirm_duplicates: Callable[[Sequence[Task]], bool],
    confirm_role_override: Callable[[str, Employee], bool],
    create: Callable[[str, str, int], Task],
) -> Task | None:
    """Ask for needed confirmations, then create; return None when declined."""
    duplicates = matching_title_tasks(title, existing_tasks)
    if duplicates and not confirm_duplicates(duplicates):
        return None
    if selected_employee.role != suggested_role and not confirm_role_override(
        suggested_role, selected_employee
    ):
        return None
    return create(title.strip(), description.strip(), selected_employee.id)
