import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { fetchEmployees, fetchTasks } from '../src/api/client'
import type { ApiEmployee, ApiTask } from '../src/api/types'
import App from '../src/App'

vi.mock('../src/api/client', () => ({
  fetchEmployees: vi.fn(),
  fetchTasks: vi.fn(),
}))

vi.mock('../src/components/OfficeScene', () => ({
  OfficeScene: () => <div data-testid="office-scene" />,
}))

const employee: ApiEmployee = {
  id: 1,
  name: 'Morgan',
  role: 'Manager',
  availability: 'Available',
}

const task: ApiTask = {
  id: 21,
  title: 'Review release plan',
  description: 'Check the plan',
  employee_id: 1,
  employee_name: 'Morgan',
  status: 'In Progress',
  workflow_stage: 'In Progress',
  qa_result: null,
}

describe('office API states', () => {
  beforeEach(() => vi.clearAllMocks())
  afterEach(() => cleanup())

  it('shows loading while employee and task requests are pending, then uses API data', async () => {
    let resolveEmployees!: (value: { items: ApiEmployee[]; count: number }) => void
    let resolveTasks!: (value: { items: ApiTask[]; count: number }) => void
    vi.mocked(fetchEmployees).mockReturnValue(new Promise((resolve) => { resolveEmployees = resolve }))
    vi.mocked(fetchTasks).mockReturnValue(new Promise((resolve) => { resolveTasks = resolve }))

    render(<App />)
    expect(screen.getByRole('status').textContent).toContain('Loading employee and task data')
    resolveEmployees({ items: [employee], count: 1 })
    resolveTasks({ items: [task], count: 1 })

    expect(await screen.findByText('Morgan · Manager')).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: /Station 01.*employee-001/ }))
    expect(await screen.findByText('Review release plan')).toBeTruthy()
    expect(screen.getByText('In Progress')).toBeTruthy()
  })

  it('shows API errors and retries successfully', async () => {
    vi.mocked(fetchEmployees)
      .mockRejectedValueOnce(new Error('Could not reach the office API.'))
      .mockResolvedValue({ items: [employee], count: 1 })
    vi.mocked(fetchTasks).mockResolvedValue({ items: [task], count: 1 })

    render(<App />)
    expect((await screen.findByRole('alert')).textContent).toContain('Could not reach the office API.')
    fireEvent.click(screen.getByRole('button', { name: 'Try again' }))
    expect(await screen.findByText('Morgan · Manager')).toBeTruthy()
  })
})
