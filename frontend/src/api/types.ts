export interface ApiEmployee {
  id: number
  name: string
  role: string
  availability: string
}

export interface ApiTask {
  id: number
  title: string
  description: string
  employee_id: number
  employee_name: string
  status: string
  workflow_stage: string
  qa_result: string | null
}

export interface ApiList<T> {
  items: T[]
  count: number
}
