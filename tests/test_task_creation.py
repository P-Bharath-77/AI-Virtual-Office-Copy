"""Task creation duplicate and assignment confirmation tests."""

import unittest
from unittest.mock import Mock

from app.models import Employee, Task
from app.task_creation import create_task_after_confirmation, matching_title_tasks


class TaskCreationConfirmationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.developer = Employee(2, "Devon", "Developer", "Available")
        self.designer = Employee(4, "Avery", "UI/UX Designer", "Available")
        self.existing = Task(
            7, "Build login page", "Implement it", 4, "Avery", "Pending", "Assigned", None
        )
        self.create = Mock(return_value="created-task")

    def test_duplicate_title_warning_matches_case_and_surrounding_whitespace(self) -> None:
        matches = matching_title_tasks("  BUILD LOGIN PAGE  ", [self.existing])
        self.assertEqual(matches, [self.existing])

    def test_duplicate_confirmation_decline_prevents_creation(self) -> None:
        confirm_duplicate = Mock(return_value=False)
        confirm_override = Mock(return_value=True)

        result = create_task_after_confirmation(
            "Build login page", "", self.developer, "Developer", [self.existing],
            confirm_duplicate, confirm_override, self.create,
        )

        self.assertIsNone(result)
        confirm_duplicate.assert_called_once_with([self.existing])
        confirm_override.assert_not_called()
        self.create.assert_not_called()

    def test_duplicate_confirmation_allows_creation(self) -> None:
        confirm_duplicate = Mock(return_value=True)

        result = create_task_after_confirmation(
            " Build login page ", " Implement it ", self.developer, "Developer", [self.existing],
            confirm_duplicate, Mock(return_value=True), self.create,
        )

        self.assertEqual(result, "created-task")
        confirm_duplicate.assert_called_once_with([self.existing])
        self.create.assert_called_once_with("Build login page", "Implement it", 2)

    def test_role_override_requires_confirmation_and_can_be_approved(self) -> None:
        confirm_override = Mock(return_value=True)

        result = create_task_after_confirmation(
            "Build login page", "", self.designer, "Developer", [], Mock(),
            confirm_override, self.create,
        )

        self.assertEqual(result, "created-task")
        confirm_override.assert_called_once_with("Developer", self.designer)
        self.create.assert_called_once_with("Build login page", "", 4)

    def test_role_override_decline_prevents_creation(self) -> None:
        confirm_override = Mock(return_value=False)

        result = create_task_after_confirmation(
            "Build login page", "", self.designer, "Developer", [], Mock(),
            confirm_override, self.create,
        )

        self.assertIsNone(result)
        confirm_override.assert_called_once_with("Developer", self.designer)
        self.create.assert_not_called()

    def test_normal_creation_needs_no_confirmation(self) -> None:
        confirm_duplicate = Mock()
        confirm_override = Mock()

        result = create_task_after_confirmation(
            "Build login page", "Implement it", self.developer, "Developer", [],
            confirm_duplicate, confirm_override, self.create,
        )

        self.assertEqual(result, "created-task")
        confirm_duplicate.assert_not_called()
        confirm_override.assert_not_called()
        self.create.assert_called_once_with("Build login page", "Implement it", 2)


if __name__ == "__main__":
    unittest.main()
