/** Presentation-only workstation settings keyed by persisted SQLite employee IDs. */
export interface WorkstationPresentation {
  color: string
  workstation: string
  position: [number, number, number]
}

export const workstationLayout: Record<number, WorkstationPresentation> = {
  1: { color: '#51c9ce', workstation: 'Station 01', position: [-3.9, 0, -0.7] },
  2: { color: '#6f9dff', workstation: 'Station 02', position: [-1.3, 0, -0.7] },
  3: { color: '#b091ff', workstation: 'Station 03', position: [1.3, 0, -0.7] },
  4: { color: '#f0a56d', workstation: 'Station 04', position: [3.9, 0, -0.7] },
}
