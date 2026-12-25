import type { OfficeEmployee } from '../data/employees'

interface EmployeePanelProps {
  employee: OfficeEmployee
  onClose: () => void
}

export function EmployeePanel({ employee, onClose }: EmployeePanelProps) {
  return (
    <aside className="employee-panel" aria-labelledby="employee-panel-title">
      <div className="panel-heading">
        <div className="panel-identity">
          <div className="employee-avatar-mark" style={{ backgroundColor: employee.color }} aria-hidden="true">
            {employee.name.split(' ').map((part) => part[0]).join('')}
          </div>
          <div>
            <span className="panel-eyebrow">{employee.workstation} · {employee.id}</span>
            <h2 id="employee-panel-title">{employee.name}</h2>
            <p>{employee.role}</p>
          </div>
        </div>
        <button type="button" className="close-panel" onClick={onClose} aria-label="Close employee panel">
          ×
        </button>
      </div>

      <div className="availability-row">
        <span className="panel-section-label">AVAILABILITY</span>
        <span className={`availability-pill availability-${employee.availability.toLowerCase()}`}>
          <i />{employee.availability}
        </span>
      </div>

      <div className="assigned-tasks-heading">
        <span className="panel-section-label">ASSIGNED TASKS</span>
        <span className="task-count">{employee.assignedTasks.length}</span>
      </div>
      <ul className="assigned-task-list">
        {employee.assignedTasks.map((task) => (
          <li key={task.id}>
            <span className="task-mark" />
            <span className="task-title">{task.title}</span>
            <span className={`task-status task-status-${task.status.toLowerCase().replace(' ', '-')}`}>
              {task.status}
            </span>
          </li>
        ))}
      </ul>
      {employee.assignedTasks.length === 0 && (
        <p className="empty-tasks-message">No tasks are currently assigned to this employee.</p>
      )}
      <p className="panel-note">Live records · read-only SQLite API</p>
    </aside>
  )
}
