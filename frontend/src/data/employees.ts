/** Employee and task view models. Identity fields come from the API. */
export interface OfficeTask {
  id: number
  title: string
  status: string
  workflowStage: string
  qaResult: string | null
}

export interface OfficeEmployee {
  id: number
  name: string
  role: string
  availability: string
  color: string
  workstation: string
  position: [number, number, number]
  assignedTasks: OfficeTask[]
}
