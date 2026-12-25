"""Tkinter dashboard and task management views."""

import tkinter as tk
from tkinter import messagebox, ttk
from collections.abc import Sequence

from app.database import (
    apply_qa_review,
    create_task,
    dashboard_summary,
    list_employees,
    list_tasks,
    recent_activity,
    update_task_status,
)
from app.models import Employee, Task
from app.task_creation import create_task_after_confirmation
from app.workflow import suggest_employee_role

STATUSES = ("Pending", "In Progress", "Completed")


class OfficeApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        root.title("AI Virtual Office")
        root.geometry("1100x700")
        root.minsize(900, 560)
        self.employees = list_employees()
        self.employee_by_label = self._employee_labels()
        self._configure_style()

        shell = ttk.Frame(root)
        shell.pack(fill="both", expand=True)
        sidebar = ttk.Frame(shell, style="Sidebar.TFrame", padding=(14, 20))
        sidebar.pack(side="left", fill="y")
        ttk.Label(sidebar, text="AI OFFICE", style="Brand.TLabel").pack(anchor="w", pady=(0, 24))
        self.dashboard_button = ttk.Button(
            sidebar, text="Dashboard", style="Nav.TButton", command=lambda: self.show_view("dashboard")
        )
        self.dashboard_button.pack(fill="x", pady=3)
        self.tasks_button = ttk.Button(
            sidebar, text="Tasks", style="Nav.TButton", command=lambda: self.show_view("tasks")
        )
        self.tasks_button.pack(fill="x", pady=3)

        self.content = ttk.Frame(shell, padding=(24, 20))
        self.content.pack(side="left", fill="both", expand=True)
        self.dashboard_view = ttk.Frame(self.content)
        self.tasks_view = ttk.Frame(self.content)
        self.build_dashboard()
        self.build_tasks()
        self.refresh_all()
        self.show_view("dashboard")

    def _configure_style(self) -> None:
        style = ttk.Style(self.root)
        style.configure("Sidebar.TFrame", background="#172033")
        style.configure("Brand.TLabel", background="#172033", foreground="#ffffff",
                        font=("Segoe UI", 11, "bold"))
        style.configure("Nav.TButton", font=("Segoe UI", 10), padding=(12, 9))
        style.configure("PageTitle.TLabel", font=("Segoe UI", 21, "bold"), foreground="#182235")
        style.configure("SubTitle.TLabel", font=("Segoe UI", 10), foreground="#667085")
        style.configure("Card.TLabelframe", padding=12)
        style.configure("Metric.TLabel", font=("Segoe UI", 21, "bold"), foreground="#2055a5")
        style.configure("Treeview", rowheight=26, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

    def _employee_labels(self) -> dict[str, object]:
        return {f"{employee.name} - {employee.role}": employee for employee in self.employees}

    def show_view(self, view: str) -> None:
        self.dashboard_view.pack_forget()
        self.tasks_view.pack_forget()
        target = self.dashboard_view if view == "dashboard" else self.tasks_view
        target.pack(fill="both", expand=True)
        self.refresh_all()

    def build_dashboard(self) -> None:
        view = self.dashboard_view
        ttk.Label(view, text="Dashboard", style="PageTitle.TLabel").pack(anchor="w")
        ttk.Label(view, text="Overview of your employees and current work", style="SubTitle.TLabel").pack(
            anchor="w", pady=(2, 16)
        )

        metrics = ttk.Frame(view)
        metrics.pack(fill="x", pady=(0, 14))
        self.metric_values: dict[str, tk.StringVar] = {}
        for key, label in (("total", "Total tasks"), ("pending", "Pending"),
                           ("in_progress", "In Progress"), ("completed", "Completed")):
            card = ttk.LabelFrame(metrics, text=label, style="Card.TLabelframe")
            card.pack(side="left", fill="both", expand=True, padx=(0, 8))
            value = tk.StringVar(value="0")
            self.metric_values[key] = value
            ttk.Label(card, textvariable=value, style="Metric.TLabel").pack(anchor="w")

        upper = ttk.Frame(view)
        upper.pack(fill="both", expand=True)
        employees_box = ttk.LabelFrame(upper, text="Employee overview and workload", padding=8)
        employees_box.pack(side="left", fill="both", expand=True, padx=(0, 8))
        self.workload_tree = ttk.Treeview(
            employees_box, columns=("name", "role", "availability", "total", "active", "completed"),
            show="headings", height=6,
        )
        for col, label, width in (
            ("name", "Employee", 105), ("role", "Role", 115),
            ("availability", "Availability", 90),
            ("total", "Tasks", 55), ("active", "Active", 55), ("completed", "Done", 55),
        ):
            self.workload_tree.heading(col, text=label)
            self.workload_tree.column(col, width=width, anchor="w")
        self.workload_tree.pack(fill="both", expand=True)

        activity_box = ttk.LabelFrame(upper, text="Recent activity", padding=8)
        activity_box.pack(side="left", fill="both", expand=True)
        self.activity_tree = ttk.Treeview(
            activity_box, columns=("event", "task", "time"), show="headings", height=6
        )
        for col, label, width in (("event", "Event", 110), ("task", "Task / details", 270), ("time", "Time (UTC)", 135)):
            self.activity_tree.heading(col, text=label)
            self.activity_tree.column(col, width=width, anchor="w")
        self.activity_tree.pack(fill="both", expand=True)

        workflow_box = ttk.LabelFrame(view, text="Task workflow progress", padding=8)
        workflow_box.pack(fill="both", expand=True, pady=(14, 0))
        self.workflow_tree = ttk.Treeview(
            workflow_box, columns=("employee", "status", "stage", "qa"),
            show="headings", height=5,
        )
        for col, label, width in (("employee", "Assigned employee", 170), ("status", "Status", 110),
                                  ("stage", "Workflow stage", 180), ("qa", "QA result", 130)):
            self.workflow_tree.heading(col, text=label)
            self.workflow_tree.column(col, width=width, anchor="w")
        self.workflow_tree.pack(fill="both", expand=True)
        ttk.Button(view, text="Open task management", command=lambda: self.show_view("tasks")).pack(
            anchor="e", pady=(10, 0)
        )

    def build_tasks(self) -> None:
        view = self.tasks_view
        heading = ttk.Frame(view)
        heading.pack(fill="x")
        ttk.Label(heading, text="Task management", style="PageTitle.TLabel").pack(side="left")
        ttk.Button(heading, text="Back to dashboard", command=lambda: self.show_view("dashboard")).pack(side="right")
        ttk.Label(view, text="Assign work, update status, and review completed development tasks",
                  style="SubTitle.TLabel").pack(anchor="w", pady=(2, 14))
        task_box = ttk.LabelFrame(view, text="Tasks", padding=8)
        task_box.pack(fill="both", expand=True, pady=(0, 12))
        self.task_tree = ttk.Treeview(
            task_box, columns=("employee", "status", "stage", "qa", "description"),
            show="headings", height=12,
        )
        for col, label, width in (("employee", "Assigned employee", 160), ("status", "Status", 105),
                                  ("stage", "Workflow stage", 150), ("qa", "QA result", 115),
                                  ("description", "Description", 360)):
            self.task_tree.heading(col, text=label)
            self.task_tree.column(col, width=width, anchor="w")
        self.task_tree.pack(fill="both", expand=True)
        controls = ttk.Frame(view)
        controls.pack(fill="x")
        ttk.Button(controls, text="Assign task", command=self.open_assign_dialog).pack(side="left")
        ttk.Label(controls, text="Selected status:").pack(side="left", padx=(16, 6))
        self.status = tk.StringVar(value=STATUSES[0])
        self.status_box = ttk.Combobox(controls, textvariable=self.status, values=STATUSES,
                                       state="readonly", width=14)
        self.status_box.pack(side="left")
        ttk.Button(controls, text="Save status", command=self.save_status).pack(side="left", padx=6)
        ttk.Button(controls, text="QA: Approved", command=lambda: self.review_task("Approved")).pack(
            side="left", padx=(12, 4)
        )
        ttk.Button(controls, text="QA: Needs Changes", command=lambda: self.review_task("Needs Changes")).pack(
            side="left", padx=4
        )
        self.task_tree.bind("<<TreeviewSelect>>", self.on_task_selected)

    def refresh_dashboard(self) -> None:
        summary = dashboard_summary()
        for key, value in summary["totals"].items():
            self.metric_values[key].set(str(value))
        self.workload_tree.delete(*self.workload_tree.get_children())
        for employee in summary["workloads"]:
            active = employee["pending"] + employee["in_progress"]
            self.workload_tree.insert(
                "", "end", iid=str(employee["id"]),
                values=(employee["name"], employee["role"], employee["availability"], employee["total_tasks"],
                        active, employee["completed"]),
            )
        self.activity_tree.delete(*self.activity_tree.get_children())
        for activity in recent_activity(10):
            self.activity_tree.insert(
                "", "end", iid=str(activity.id),
                values=(activity.event_type, f"{activity.task_title}: {activity.details}", activity.created_at),
            )
        self.workflow_tree.delete(*self.workflow_tree.get_children())
        for task in list_tasks():
            self.workflow_tree.insert(
                "", "end", iid=str(task.id),
                values=(task.employee_name, task.status, task.workflow_stage, task.qa_result or "—"),
            )

    def refresh_tasks(self) -> None:
        self.employees = list_employees()
        self.employee_by_label = self._employee_labels()
        self.task_tree.delete(*self.task_tree.get_children())
        for task in list_tasks():
            self.task_tree.insert(
                "", "end", iid=str(task.id),
                values=(task.employee_name, task.status, task.workflow_stage,
                        task.qa_result or "—", task.description),
            )
        if self.task_tree.get_children():
            self.task_tree.selection_set(self.task_tree.get_children()[0])
            self.on_task_selected()

    def refresh_all(self) -> None:
        self.refresh_dashboard()
        self.refresh_tasks()

    def on_task_selected(self, _event: object = None) -> None:
        selected = self.task_tree.selection()
        if selected:
            self.status.set(self.task_tree.item(selected[0], "values")[1])

    def save_status(self) -> None:
        selected = self.task_tree.selection()
        if not selected:
            messagebox.showinfo("Select a task", "Select a task before updating its status.", parent=self.root)
            return
        try:
            update_task_status(int(selected[0]), self.status.get())
            self.refresh_all()
        except (OSError, ValueError, RuntimeError) as error:
            messagebox.showerror("Could not save status", str(error), parent=self.root)

    def review_task(self, result: str) -> None:
        selected = self.task_tree.selection()
        if not selected:
            messagebox.showinfo("Select a task", "Select a task before submitting QA review.", parent=self.root)
            return
        try:
            apply_qa_review(int(selected[0]), result)
            self.refresh_all()
        except (OSError, ValueError, RuntimeError) as error:
            messagebox.showerror("Could not review task", str(error), parent=self.root)

    def open_assign_dialog(self) -> None:
        dialog = tk.Toplevel(self.root)
        dialog.title("Assign task")
        dialog.transient(self.root)
        dialog.grab_set()
        body = ttk.Frame(dialog, padding=16)
        body.pack(fill="both", expand=True)
        ttk.Label(body, text="Task title").grid(row=0, column=0, sticky="w", pady=5)
        title = tk.StringVar()
        ttk.Entry(body, textvariable=title, width=42).grid(row=0, column=1, pady=5)
        ttk.Label(body, text="Description").grid(row=1, column=0, sticky="w", pady=5)
        description = tk.StringVar()
        ttk.Entry(body, textvariable=description, width=42).grid(row=1, column=1, pady=5)
        ttk.Label(body, text="Assign to").grid(row=2, column=0, sticky="w", pady=5)
        employee = tk.StringVar(value=next(iter(self.employee_by_label)))
        ttk.Combobox(body, textvariable=employee, values=tuple(self.employee_by_label),
                     state="readonly", width=39).grid(row=2, column=1, pady=5)
        suggestion = tk.StringVar(value="Suggested role: Manager")
        suggestion_label = ttk.Label(body, textvariable=suggestion)
        suggestion_label.grid(row=3, column=1, sticky="w", pady=5)

        def update_suggestion(*_args: object) -> None:
            role = suggest_employee_role(title.get(), description.get())
            suggestion.set("Suggested employee role: " + role)
            employee.set(next(label for label, item in self.employee_by_label.items() if item.role == role))

        title.trace_add("write", update_suggestion)
        description.trace_add("write", update_suggestion)

        def save_assignment() -> None:
            if not title.get().strip():
                messagebox.showerror("Task title required", "Enter a task title.", parent=dialog)
                return
            try:
                assigned_employee = self.employee_by_label[employee.get()]
                suggested_role = suggest_employee_role(title.get(), description.get())

                def confirm_duplicates(matches: Sequence[Task]) -> bool:
                    details = "\n".join(
                        f"#{task.id}: {task.title} — {task.employee_name}; "
                        f"{task.status}; {task.workflow_stage}; QA: {task.qa_result or 'None'}"
                        for task in matches
                    )
                    return messagebox.askyesno(
                        "Task title already exists",
                        f"A task with this title already exists:\n\n{details}\n\n"
                        "Create another task with this title?",
                        parent=dialog,
                    )

                def confirm_role_override(role: str, selected: Employee) -> bool:
                    return messagebox.askyesno(
                        "Confirm role override",
                        f"The suggested employee role is {role}, but the selected employee is "
                        f"{selected.name} ({selected.role}). Assign the task to this employee anyway?",
                        parent=dialog,
                    )

                created = create_task_after_confirmation(
                    title.get(),
                    description.get(),
                    assigned_employee,
                    suggested_role,
                    list_tasks(),
                    confirm_duplicates,
                    confirm_role_override,
                    create_task,
                )
                if created is None:
                    return
                self.refresh_all()
                dialog.destroy()
            except (OSError, ValueError, RuntimeError) as error:
                messagebox.showerror("Could not assign task", str(error), parent=dialog)

        ttk.Button(body, text="Create and assign", command=save_assignment).grid(
            row=4, column=1, sticky="e", pady=(12, 0)
        )


def run_app() -> None:
    root = tk.Tk()
    OfficeApp(root)
    root.mainloop()
