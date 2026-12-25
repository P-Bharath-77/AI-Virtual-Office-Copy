import { useCallback, useEffect, useState } from 'react'
import { fetchEmployees, fetchTasks } from './api/client'
import { EmployeePanel } from './components/EmployeePanel'
import { OfficeScene } from './components/OfficeScene'
import { buildOfficeEmployees } from './data/adaptApiData'
import type { OfficeEmployee } from './data/employees'
import './App.css'

function App() {
  const [employees, setEmployees] = useState<OfficeEmployee[]>([])
  const [selectedEmployeeId, setSelectedEmployeeId] = useState<number | null>(null)
  const [resetToken, setResetToken] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const selectedEmployee = employees.find((employee) => employee.id === selectedEmployeeId)

  const loadOfficeData = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const [employeeResponse, taskResponse] = await Promise.all([fetchEmployees(), fetchTasks()])
      setEmployees(buildOfficeEmployees(employeeResponse.items, taskResponse.items))
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : 'Could not load office data.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { void loadOfficeData() }, [loadOfficeData])

  return (
    <main className="app-shell">
      <header className="topbar">
        <div className="brand-mark" aria-hidden="true">V</div>
        <div className="brand-copy">
          <span className="eyebrow">AI VIRTUAL OFFICE</span>
          <h1>Workspace</h1>
        </div>
        <div className="scene-hint"><span className="live-dot" /> 3D OFFICE <span className="hint-divider">·</span> DRAG TO ORBIT</div>
      </header>
      <section className={`scene-panel ${selectedEmployee ? 'has-selection' : ''}`} aria-label="Interactive 3D office">
        <OfficeScene
          employees={employees}
          selectedEmployeeId={selectedEmployeeId}
          onSelectEmployee={setSelectedEmployeeId}
          resetToken={resetToken}
        />
        <div className="scene-caption">
          <span className="caption-kicker">TEAM FLOOR</span>
          <strong>{employees.length ? `${employees.length} people. One shared workspace.` : 'Shared workspace'}</strong>
        </div>
        {employees.length > 0 && (
          <div className="employee-key" aria-label="Workstation employee mapping">
            {employees.map((employee) => (
              <button
                type="button"
                className={`employee-key-row ${selectedEmployeeId === employee.id ? 'employee-key-row-selected' : ''}`}
                key={employee.id}
                onClick={() => setSelectedEmployeeId(employee.id)}
                aria-pressed={selectedEmployeeId === employee.id}
              >
                <span className="employee-swatch" style={{ backgroundColor: employee.color }} />
                <span className="employee-key-copy">
                  <strong>{employee.workstation} · employee-{String(employee.id).padStart(3, '0')}</strong>
                  <span>{employee.name} · {employee.role}</span>
                </span>
              </button>
            ))}
          </div>
        )}
        <button
          type="button"
          className="camera-reset"
          onClick={() => setResetToken((token) => token + 1)}
          aria-label="Reset camera view"
        >
          <span aria-hidden="true">↺</span> Reset view
        </button>
        {selectedEmployee && (
          <EmployeePanel employee={selectedEmployee} onClose={() => setSelectedEmployeeId(null)} />
        )}
        {loading && <div className="api-state-card" role="status"><span className="loading-spinner" /> Loading employee and task data…</div>}
        {!loading && error && (
          <div className="api-state-card api-error" role="alert">
            <span className="api-state-icon">!</span>
            <strong>Office data unavailable</strong>
            <p>{error}</p>
            <button type="button" className="retry-button" onClick={() => void loadOfficeData()}>Try again</button>
          </div>
        )}
        {!loading && !error && employees.length === 0 && (
          <div className="api-state-card" role="status">
            <strong>No employees found</strong>
            <p>The API connected, but there are no employee records to show.</p>
          </div>
        )}
        <div className="scene-controls"><span>Drag to orbit</span><span>Scroll to zoom</span></div>
      </section>
      <footer className="statusbar">
        <span><i className={`status-indicator ${error ? 'status-error' : ''}`} /> {error ? 'API UNAVAILABLE' : 'LIVE DATABASE'}</span>
        <span>{employees.length} EMPLOYEES · {employees.reduce((total, employee) => total + employee.assignedTasks.length, 0)} TASKS</span>
      </footer>
    </main>
  )
}

export default App
