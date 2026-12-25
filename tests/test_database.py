"""Employee, assignment, status and persistence tests."""

import sqlite3
import tempfile
import unittest
from pathlib import Path

from app.database import (
    apply_qa_review,
    assign_task,
    create_employee,
    create_task,
    dashboard_summary,
    initialize_database,
    list_employees,
    list_tasks,
    recent_activity,
    update_task_status,
)
from app.workflow import assign_by_role, suggest_employee_role


class OfficeDatabaseTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "office.db"
        initialize_database(self.db_path)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_employee_creation_and_unique_role(self) -> None:
        employee = create_employee("Riley", "Analyst", db_path=self.db_path)
        self.assertGreater(employee.id, 4)
        self.assertEqual(employee.name, "Riley")
        self.assertEqual(employee.availability, "Available")
        with self.assertRaises(sqlite3.IntegrityError):
            create_employee("Another Riley", "Analyst", db_path=self.db_path)

    def test_task_assignment_and_status_update(self) -> None:
        employees = list_employees(self.db_path)
        task = create_task("Build feature", "Implement a small feature", employees[1].id, self.db_path)
        self.assertEqual(task.employee_id, employees[1].id)
        reassigned = assign_task(task.id, employees[2].id, self.db_path)
        self.assertEqual(reassigned.employee_id, employees[2].id)
        updated = update_task_status(task.id, "In Progress", self.db_path)
        self.assertEqual(updated.status, "In Progress")
        completed = update_task_status(task.id, "Completed", self.db_path)
        self.assertEqual(completed.status, "Completed")

    def test_employees_and_tasks_persist_after_reopening_database(self) -> None:
        original_task = list_tasks(self.db_path)[0]
        update_task_status(original_task.id, "In Progress", self.db_path)
        # Reinitialize/reopen to model a fresh application start.
        initialize_database(self.db_path)
        employees = list_employees(self.db_path)
        tasks = list_tasks(self.db_path)
        self.assertEqual(len(employees), 4)
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0].title, "Prepare the daily office summary")
        self.assertEqual(tasks[0].status, "In Progress")

    def test_migration_preserves_legacy_task(self) -> None:
        legacy_path = Path(self.temp_dir.name) / "legacy.db"
        connection = sqlite3.connect(legacy_path)
        try:
            connection.execute(
                """CREATE TABLE tasks (
                    id INTEGER PRIMARY KEY CHECK (id = 1), title TEXT NOT NULL,
                    description TEXT NOT NULL, employee TEXT NOT NULL,
                    workstation TEXT NOT NULL,
                    status TEXT NOT NULL CHECK (status IN ('Pending', 'Completed'))
                )"""
            )
            connection.execute(
                "INSERT INTO tasks VALUES (1, 'Old task', 'Keep me', 'Alex', 'Desk', 'Completed')"
            )
            connection.commit()
        finally:
            connection.close()
        initialize_database(legacy_path)
        tasks = list_tasks(legacy_path)
        self.assertEqual(len(tasks), 1)
        self.assertEqual((tasks[0].title, tasks[0].description, tasks[0].status),
                         ("Old task", "Keep me", "Completed"))
        self.assertEqual(tasks[0].employee_id, 1)

    def test_role_based_assignment(self) -> None:
        task = create_task("Implement login feature", "Code authentication", 1, self.db_path)
        assigned = assign_by_role(task.id, task.title, task.description, self.db_path)
        self.assertEqual(assigned.employee_name, "Devon")
        design_task = create_task("Create interface wireframe", "UI design", 1, self.db_path)
        designed = assign_by_role(design_task.id, design_task.title, design_task.description, self.db_path)
        self.assertEqual(designed.employee_name, "Avery")
        self.assertEqual(suggest_employee_role("Review release plan"), "Manager")

    def test_role_keyword_priority_examples(self) -> None:
        developer_examples = (
            "Build login page",
            "Code the dashboard",
            "Implement website navigation",
            "Develop account page",
            "Fix login page styling bug",
            "Integrate website sign in",
        )
        for title in developer_examples:
            with self.subTest(title=title):
                self.assertEqual(suggest_employee_role(title), "Developer")

        design_examples = (
            "Design login page",
            "Create a mockup",
            "Prepare a wireframe",
            "Prototype the dashboard",
            "Create a visual layout",
        )
        for title in design_examples:
            with self.subTest(title=title):
                self.assertEqual(suggest_employee_role(title), "UI/UX Designer")

        qa_examples = ("QA the login page", "Test dashboard", "Verify website fixes")
        for title in qa_examples:
            with self.subTest(title=title):
                self.assertEqual(suggest_employee_role(title), "QA Tester")

        self.assertEqual(suggest_employee_role("Plan next quarter goals"), "Manager")

    def test_qa_approval_requires_completed_developer_task(self) -> None:
        dev = list_employees(self.db_path)[1]
        task = create_task("Implement search", "Develop search", dev.id, self.db_path)
        with self.assertRaises(ValueError):
            apply_qa_review(task.id, "Approved", self.db_path)
        update_task_status(task.id, "Completed", self.db_path)
        reviewed = apply_qa_review(task.id, "Approved", self.db_path)
        self.assertEqual(reviewed.status, "Completed")
        self.assertEqual(reviewed.workflow_stage, "QA Approved")
        self.assertEqual(reviewed.qa_result, "Approved")

    def test_needs_changes_returns_task_to_developer_and_persists(self) -> None:
        employees = list_employees(self.db_path)
        task = create_task("Implement report", "Code the report", employees[1].id, self.db_path)
        update_task_status(task.id, "Completed", self.db_path)
        returned = apply_qa_review(task.id, "Needs Changes", self.db_path)
        self.assertEqual(returned.employee_id, employees[1].id)
        self.assertEqual(returned.status, "In Progress")
        self.assertEqual(returned.workflow_stage, "Returned to Developer")
        self.assertEqual(returned.qa_result, "Needs Changes")
        reopened = list_tasks(self.db_path)[-1]
        self.assertEqual(reopened.qa_result, "Needs Changes")
        self.assertEqual(reopened.workflow_stage, "Returned to Developer")

    def test_activity_history_and_dashboard_data_persist(self) -> None:
        employees = list_employees(self.db_path)
        task = create_task("Build dashboard", "Implement dashboard", employees[1].id, self.db_path)
        assign_task(task.id, employees[0].id, self.db_path)
        update_task_status(task.id, "In Progress", self.db_path)
        assign_task(task.id, employees[1].id, self.db_path)
        update_task_status(task.id, "Completed", self.db_path)
        apply_qa_review(task.id, "Approved", self.db_path)

        summary = dashboard_summary(self.db_path)
        self.assertEqual(summary["totals"]["total"], 2)
        self.assertEqual(summary["totals"]["completed"], 1)
        self.assertEqual(len(summary["workloads"]), 4)
        self.assertEqual(summary["workloads"][1]["completed"], 1)

        events_before_restart = recent_activity(20, self.db_path)
        event_types = {event.event_type for event in events_before_restart}
        self.assertTrue({"Task created", "Task assigned", "Task reassigned", "Status changed", "QA approved"}
                        .issubset(event_types))
        self.assertTrue(all(event.created_at for event in events_before_restart))

        initialize_database(self.db_path)
        events_after_restart = recent_activity(20, self.db_path)
        self.assertEqual(len(events_after_restart), len(events_before_restart))
        self.assertEqual(events_after_restart[0].event_type, "QA approved")

    def test_qa_rejection_is_recorded_in_activity_feed(self) -> None:
        developer = list_employees(self.db_path)[1]
        task = create_task("Fix page", "Fix implementation", developer.id, self.db_path)
        update_task_status(task.id, "Completed", self.db_path)
        apply_qa_review(task.id, "Needs Changes", self.db_path)
        self.assertEqual(recent_activity(1, self.db_path)[0].event_type, "QA rejected")


if __name__ == "__main__":
    unittest.main()
