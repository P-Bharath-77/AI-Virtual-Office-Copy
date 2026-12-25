"""SQLite persistence and safe schema migration for the office app."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

from app.models import Activity, Employee, Task

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "office.db"
VALID_STATUSES = {"Pending", "In Progress", "Completed"}
VALID_QA_RESULTS = {"Approved", "Needs Changes"}
EMPLOYEE_PROFILES = (
    (1, "Morgan", "Manager", "Available"),
    (2, "Devon", "Developer", "Available"),
    (3, "Quinn", "QA Tester", "Available"),
    (4, "Avery", "UI/UX Designer", "Available"),
)


def _connect(db_path: str | Path = DATABASE_PATH) -> sqlite3.Connection:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


@contextmanager
def _session(db_path: str | Path):
    connection = _connect(db_path)
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def _table_exists(connection: sqlite3.Connection, name: str) -> bool:
    return connection.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)
    ).fetchone() is not None


def _create_tasks_table(connection: sqlite3.Connection, table: str = "tasks") -> None:
    connection.execute(
        f"""CREATE TABLE {table} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            employee_id INTEGER NOT NULL REFERENCES employees(id),
            status TEXT NOT NULL DEFAULT 'Pending'
                CHECK (status IN ('Pending', 'In Progress', 'Completed')),
            workflow_stage TEXT NOT NULL DEFAULT 'Assigned',
            qa_result TEXT CHECK (qa_result IN ('Approved', 'Needs Changes') OR qa_result IS NULL)
        )"""
    )


def initialize_database(db_path: str | Path = DATABASE_PATH) -> None:
    """Create or migrate the database in a single transaction, retaining tasks."""
    connection = _connect(db_path)
    try:
        connection.execute("BEGIN IMMEDIATE")
        connection.execute(
            """CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                role TEXT NOT NULL UNIQUE,
                availability TEXT NOT NULL DEFAULT 'Available'
            )"""
        )
        for employee_id, name, role, availability in EMPLOYEE_PROFILES:
            connection.execute(
                "INSERT OR IGNORE INTO employees (id, name, role, availability) VALUES (?, ?, ?, ?)",
                (employee_id, name, role, availability),
            )

        connection.execute(
            """CREATE TABLE IF NOT EXISTS activity (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER,
                task_title TEXT NOT NULL,
                event_type TEXT NOT NULL,
                details TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )"""
        )

        if not _table_exists(connection, "tasks"):
            _create_tasks_table(connection)
            connection.execute(
                "INSERT INTO tasks (title, description, employee_id, status) VALUES (?, ?, ?, ?)",
                (
                    "Prepare the daily office summary",
                    "Review the assigned work and prepare a short daily summary.",
                    1,
                    "Pending",
                ),
            )
        else:
            columns = {row["name"] for row in connection.execute("PRAGMA table_info(tasks)")}
            needs_migration = "employee_id" not in columns or "workstation" in columns
            if needs_migration:
                connection.execute("ALTER TABLE tasks RENAME TO tasks_legacy_migration")
                _create_tasks_table(connection)
                legacy_columns = {
                    row["name"]
                    for row in connection.execute("PRAGMA table_info(tasks_legacy_migration)")
                }
                old_status = "status" if "status" in legacy_columns else "'Pending'"
                connection.execute(
                    f"""INSERT INTO tasks (id, title, description, employee_id, status)
                        SELECT id, title, description, 1,
                            CASE WHEN {old_status} IN ('Pending', 'Completed')
                                 THEN {old_status} ELSE 'Pending' END
                        FROM tasks_legacy_migration"""
                )
                connection.execute("DROP TABLE tasks_legacy_migration")

            # Workflow columns are additive so existing task rows and values remain intact.
            columns = {row["name"] for row in connection.execute("PRAGMA table_info(tasks)")}
            if "workflow_stage" not in columns:
                connection.execute(
                    "ALTER TABLE tasks ADD COLUMN workflow_stage TEXT NOT NULL DEFAULT 'Assigned'"
                )
                connection.execute(
                    """UPDATE tasks SET workflow_stage = CASE status
                           WHEN 'In Progress' THEN 'In Progress'
                           WHEN 'Completed' THEN 'Completed'
                           ELSE 'Assigned' END"""
                )
            if "qa_result" not in columns:
                connection.execute(
                    "ALTER TABLE tasks ADD COLUMN qa_result TEXT "
                    "CHECK (qa_result IN ('Approved', 'Needs Changes') OR qa_result IS NULL)"
                )
            connection.execute(
                """UPDATE tasks SET workflow_stage = CASE status
                       WHEN 'In Progress' THEN 'In Progress'
                       WHEN 'Completed' THEN 'Completed'
                       ELSE 'Assigned' END
                   WHERE workflow_stage = 'Assigned' AND status IN ('In Progress', 'Completed')"""
            )

        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def create_employee(
    name: str,
    role: str,
    availability: str = "Available",
    db_path: str | Path = DATABASE_PATH,
) -> Employee:
    initialize_database(db_path)
    with _session(db_path) as connection:
        cursor = connection.execute(
            "INSERT INTO employees (name, role, availability) VALUES (?, ?, ?)",
            (name.strip(), role.strip(), availability),
        )
        employee_id = cursor.lastrowid
    employee = get_employee(employee_id, db_path)
    if employee is None:
        raise RuntimeError("Employee was not saved")
    return employee


def list_employees(db_path: str | Path = DATABASE_PATH) -> list[Employee]:
    initialize_database(db_path)
    with _session(db_path) as connection:
        rows = connection.execute("SELECT * FROM employees ORDER BY id").fetchall()
    return [Employee(**dict(row)) for row in rows]


def get_employee(employee_id: int, db_path: str | Path = DATABASE_PATH) -> Employee | None:
    initialize_database(db_path)
    with _session(db_path) as connection:
        row = connection.execute("SELECT * FROM employees WHERE id=?", (employee_id,)).fetchone()
    return Employee(**dict(row)) if row else None


def create_task(
    title: str,
    description: str,
    employee_id: int = 1,
    db_path: str | Path = DATABASE_PATH,
) -> Task:
    initialize_database(db_path)
    with _session(db_path) as connection:
        cursor = connection.execute(
            "INSERT INTO tasks (title, description, employee_id, status, workflow_stage) "
            "VALUES (?, ?, ?, 'Pending', 'Assigned')",
            (title.strip(), description.strip(), employee_id),
        )
        task_id = cursor.lastrowid
        connection.execute(
            "INSERT INTO activity (task_id, task_title, event_type, details) VALUES (?, ?, ?, ?)",
            (task_id, title.strip(), "Task created", f"Task created and assigned to employee {employee_id}."),
        )
        assignee = connection.execute(
            "SELECT name FROM employees WHERE id=?", (employee_id,)
        ).fetchone()
        connection.execute(
            "INSERT INTO activity (task_id, task_title, event_type, details) VALUES (?, ?, ?, ?)",
            (task_id, title.strip(), "Task assigned",
             f"Initially assigned to {assignee['name'] if assignee else employee_id}."),
        )
    task = get_task(task_id, db_path)
    if task is None:
        raise RuntimeError("Task was not saved")
    return task


def assign_task(task_id: int, employee_id: int, db_path: str | Path = DATABASE_PATH) -> Task:
    initialize_database(db_path)
    with _session(db_path) as connection:
        previous = connection.execute(
            """SELECT t.title, e.id AS employee_id, e.name AS employee_name
               FROM tasks t JOIN employees e ON e.id=t.employee_id WHERE t.id=?""",
            (task_id,),
        ).fetchone()
        if previous is None:
            raise ValueError(f"Task {task_id} was not found")
        new_employee = connection.execute(
            "SELECT name FROM employees WHERE id=?", (employee_id,)
        ).fetchone()
        if new_employee is None:
            raise ValueError(f"Employee {employee_id} was not found")
        cursor = connection.execute(
            "UPDATE tasks SET employee_id=?, workflow_stage='Assigned', qa_result=NULL WHERE id=?",
            (employee_id, task_id),
        )
        if cursor.rowcount == 0:
            raise ValueError(f"Task {task_id} was not found")
        event = "Task reassigned" if previous["employee_id"] != employee_id else "Task assigned"
        connection.execute(
            "INSERT INTO activity (task_id, task_title, event_type, details) VALUES (?, ?, ?, ?)",
            (task_id, previous["title"], event,
             f"Assigned to {new_employee['name']} (previously {previous['employee_name']})."),
        )
    task = get_task(task_id, db_path)
    if task is None:
        raise RuntimeError("Task was not found after assignment")
    return task


def list_tasks(db_path: str | Path = DATABASE_PATH) -> list[Task]:
    initialize_database(db_path)
    with _session(db_path) as connection:
        rows = connection.execute(
            """SELECT t.id, t.title, t.description, t.employee_id,
                      e.name AS employee_name, t.status, t.workflow_stage, t.qa_result
               FROM tasks t JOIN employees e ON e.id=t.employee_id ORDER BY t.id"""
        ).fetchall()
    return [Task(**dict(row)) for row in rows]


def get_task(task_id: int, db_path: str | Path = DATABASE_PATH) -> Task | None:
    initialize_database(db_path)
    with _session(db_path) as connection:
        row = connection.execute(
            """SELECT t.id, t.title, t.description, t.employee_id,
                      e.name AS employee_name, t.status, t.workflow_stage, t.qa_result
               FROM tasks t JOIN employees e ON e.id=t.employee_id WHERE t.id=?""",
            (task_id,),
        ).fetchone()
    return Task(**dict(row)) if row else None


def load_task(db_path: str | Path = DATABASE_PATH) -> Task | None:
    """Compatibility helper returning the first task for Milestone 1 callers."""
    tasks = list_tasks(db_path)
    return tasks[0] if tasks else None


def update_task_status(
    task_id: int | str,
    status: str | Path,
    db_path: str | Path = DATABASE_PATH,
) -> Task:
    """Set one task status. Also accepts the Milestone 1 (status, db_path) call."""
    if isinstance(task_id, str) and task_id in VALID_STATUSES:
        # Old callers passed (status, optional_db_path); keep their behavior.
        old_status = task_id
        old_path = status if isinstance(status, Path) else db_path
        initialize_database(old_path)
        task = load_task(old_path)
        if task is None:
            raise ValueError("No task exists")
        task_id, status, db_path = task.id, old_status, old_path
    if status not in VALID_STATUSES:
        raise ValueError(f"Status must be one of: {', '.join(sorted(VALID_STATUSES))}")
    initialize_database(db_path)
    with _session(db_path) as connection:
        previous = connection.execute(
            "SELECT title, status FROM tasks WHERE id=?", (task_id,)
        ).fetchone()
        if previous is None:
            raise ValueError(f"Task {task_id} was not found")
        next_stage = {
            "Pending": "Assigned",
            "In Progress": "In Progress",
            "Completed": "Completed",
        }[status]
        connection.execute(
            "UPDATE tasks SET status=?, workflow_stage=? WHERE id=?",
            (status, next_stage, task_id),
        )
        if previous["status"] != status:
            connection.execute(
                "INSERT INTO activity (task_id, task_title, event_type, details) VALUES (?, ?, ?, ?)",
                (task_id, previous["title"], "Status changed",
                 f"Status changed from {previous['status']} to {status}."),
            )
    task = get_task(int(task_id), db_path)
    if task is None:
        raise RuntimeError("Task was not found after status update")
    return task


def apply_qa_review(
    task_id: int, result: str, db_path: str | Path = DATABASE_PATH
) -> Task:
    """Save a QA outcome; rejected work returns to the Developer in progress."""
    if result not in VALID_QA_RESULTS:
        raise ValueError(f"QA result must be one of: {', '.join(sorted(VALID_QA_RESULTS))}")
    initialize_database(db_path)
    with _session(db_path) as connection:
        row = connection.execute(
            """SELECT t.status, e.role FROM tasks t
               JOIN employees e ON e.id=t.employee_id WHERE t.id=?""",
            (task_id,),
        ).fetchone()
        if row is None:
            raise ValueError(f"Task {task_id} was not found")
        if row["status"] != "Completed" or row["role"] != "Developer":
            raise ValueError("Only completed tasks assigned to the Developer can be reviewed by QA")
        if result == "Approved":
            connection.execute(
                "UPDATE tasks SET qa_result=?, workflow_stage='QA Approved' WHERE id=?",
                (result, task_id),
            )
            event_type = "QA approved"
            details = "QA approved the completed task."
        else:
            developer_id = connection.execute(
                "SELECT id FROM employees WHERE role='Developer'"
            ).fetchone()["id"]
            connection.execute(
                """UPDATE tasks SET qa_result=?, employee_id=?, status='In Progress',
                          workflow_stage='Returned to Developer' WHERE id=?""",
                (result, developer_id, task_id),
            )
            event_type = "QA rejected"
            details = "QA requested changes and returned the task to the Developer."
        task_title = connection.execute("SELECT title FROM tasks WHERE id=?", (task_id,)).fetchone()["title"]
        connection.execute(
            "INSERT INTO activity (task_id, task_title, event_type, details) VALUES (?, ?, ?, ?)",
            (task_id, task_title, event_type, details),
        )
    task = get_task(task_id, db_path)
    if task is None:
        raise RuntimeError("Task was not found after QA review")
    return task


def dashboard_summary(db_path: str | Path = DATABASE_PATH) -> dict[str, object]:
    """Return task totals, status counts, and employee workloads from SQLite."""
    initialize_database(db_path)
    with _session(db_path) as connection:
        totals = connection.execute(
            """SELECT COUNT(*) AS total,
                      SUM(CASE WHEN status='Pending' THEN 1 ELSE 0 END) AS pending,
                      SUM(CASE WHEN status='In Progress' THEN 1 ELSE 0 END) AS in_progress,
                      SUM(CASE WHEN status='Completed' THEN 1 ELSE 0 END) AS completed
               FROM tasks"""
        ).fetchone()
        workload_rows = connection.execute(
            """SELECT e.id, e.name, e.role, e.availability,
                      COUNT(t.id) AS total_tasks,
                      SUM(CASE WHEN t.status='Pending' THEN 1 ELSE 0 END) AS pending,
                      SUM(CASE WHEN t.status='In Progress' THEN 1 ELSE 0 END) AS in_progress,
                      SUM(CASE WHEN t.status='Completed' THEN 1 ELSE 0 END) AS completed
               FROM employees e LEFT JOIN tasks t ON t.employee_id=e.id
               GROUP BY e.id ORDER BY e.id"""
        ).fetchall()
    return {
        "totals": {key: int(totals[key] or 0) for key in ("total", "pending", "in_progress", "completed")},
        "workloads": [dict(row) for row in workload_rows],
    }


def recent_activity(
    limit: int = 12, db_path: str | Path = DATABASE_PATH
) -> list[Activity]:
    initialize_database(db_path)
    with _session(db_path) as connection:
        rows = connection.execute(
            """SELECT id, task_id, task_title, event_type, details, created_at
               FROM activity ORDER BY id DESC LIMIT ?""",
            (limit,),
        ).fetchall()
    return [Activity(**dict(row)) for row in rows]
