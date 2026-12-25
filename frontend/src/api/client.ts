import type { ApiEmployee, ApiList, ApiTask } from './types'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000/api/v1'

async function getJson<T>(path: string): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, { headers: { Accept: 'application/json' } })
  } catch {
    throw new Error('Could not reach the office API. Check that the backend server is running.')
  }

  if (!response.ok) {
    let message = `Office API request failed (${response.status}).`
    try {
      const body: { detail?: unknown } = await response.json()
      if (typeof body.detail === 'string') message = body.detail
    } catch {
      // Keep the status message if the server did not return JSON.
    }
    throw new Error(message)
  }
  return response.json() as Promise<T>
}

export function fetchEmployees(): Promise<ApiList<ApiEmployee>> {
  return getJson('/employees')
}

export function fetchTasks(): Promise<ApiList<ApiTask>> {
  return getJson('/tasks')
}
