import type { ApiEmployee, ApiTask } from '../api/types'
import type { OfficeEmployee } from './employees'
import { workstationLayout } from './employeeLayout'

export function buildOfficeEmployees(
  employeeRecords: ApiEmployee[],
  taskRecords: ApiTask[],
): OfficeEmployee[] {
  return employeeRecords.map((employee) => {
    const presentation = workstationLayout[employee.id]
    if (!presentation) {
      throw new Error(`No workstation presentation is configured for employee ID ${employee.id}.`)
    }
    return {
      ...employee,
      ...presentation,
      assignedTasks: taskRecords
        .filter((task) => task.employee_id === employee.id)
        .map((task) => ({
          id: task.id,
          title: task.title,
          status: task.status,
          workflowStage: task.workflow_stage,
          qaResult: task.qa_result,
        })),
    }
  })
}
