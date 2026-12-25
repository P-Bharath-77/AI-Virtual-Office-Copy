"""Rule-based employee behavior for the first milestone."""

from app.models import Task


class Agent:
    """A single employee that can complete its assigned task."""

    name = "Alex (AI Employee)"
    workstation = "Workstation 1"

    def complete_task(self, task: Task) -> str:
        """Return the task's completed status."""
        return "Completed"

    def reopen_task(self, task: Task) -> str:
        """Return the task's pending status."""
        return "Pending"
