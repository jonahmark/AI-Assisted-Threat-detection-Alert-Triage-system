/**
 * api.js — All FastAPI calls centralised here.
 * Base URL points to the FastAPI backend via Vite proxy.
 */

const BASE = 'http://localhost:8000'

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Unknown error' }))
    throw new Error(err.detail || `HTTP ${res.status}`)
  }
  return res.json()
}

// ── Alert endpoints ──────────────────────────────────────────

export const fetchAlerts = ({ page = 1, pageSize = 20, severity, category, status } = {}) => {
  const params = new URLSearchParams({ page, page_size: pageSize })
  if (severity) params.append('severity', severity)
  if (category) params.append('category', category)
  if (status)   params.append('status',   status)
  return request(`/alerts?${params}`)
}

export const fetchAlert = (id) =>
  request(`/alerts/${id}`)

export const fetchAlertsBySeverity = (level) =>
  request(`/alerts/severity/${level}`)

export const submitVerdict = (id, verdict, notes = '') =>
  request(`/alerts/${id}/verdict`, {
    method: 'POST',
    body: JSON.stringify({ verdict, analyst_notes: notes }),
  })

// ── Stats endpoint ───────────────────────────────────────────

export const fetchStats = () =>
  request('/stats')

// ── Health check ─────────────────────────────────────────────

export const fetchHealth = () =>
  request('/health')
