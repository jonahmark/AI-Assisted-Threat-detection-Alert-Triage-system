/**
 * severity.js — Severity helpers used across the dashboard.
 */

export const SEVERITY_ORDER = { Critical: 0, High: 1, Medium: 2, Low: 3, None: 4 }

export const SEVERITY_BADGE = {
  Critical: 'badge-critical',
  High:     'badge-high',
  Medium:   'badge-medium',
  Low:      'badge-low',
  None:     'badge-none',
}

export const SEVERITY_DOT = {
  Critical: 'bg-purple-400',
  High:     'bg-red-400',
  Medium:   'bg-amber-400',
  Low:      'bg-blue-400',
  None:     'bg-slate-500',
}

export const SEVERITY_TEXT = {
  Critical: 'text-purple-400',
  High:     'text-red-400',
  Medium:   'text-amber-400',
  Low:      'text-blue-400',
  None:     'text-slate-400',
}

export const SEVERITY_BAR = {
  Critical: '#7C3AED',
  High:     '#EF4444',
  Medium:   '#F59E0B',
  Low:      '#3B82F6',
  None:     '#475569',
}

export const CATEGORY_COLOR = {
  Normal: '#475569',
  DoS:    '#EF4444',
  Probe:  '#3B82F6',
  R2L:    '#F59E0B',
  U2R:    '#7C3AED',
}

export function severityBadge(severity) {
  return SEVERITY_BADGE[severity] || 'badge-none'
}

export function formatScore(score) {
  return typeof score === 'number' ? score.toFixed(3) : '—'
}

export function formatPercent(value) {
  return typeof value === 'number' ? `${(value * 100).toFixed(1)}%` : '—'
}

export function timeAgo(isoString) {
  if (!isoString) return '—'
  const diff = Date.now() - new Date(isoString).getTime()
  const mins = Math.floor(diff / 60000)
  if (mins < 1)  return 'just now'
  if (mins < 60) return `${mins}m ago`
  const hrs = Math.floor(mins / 60)
  if (hrs < 24)  return `${hrs}h ago`
  return `${Math.floor(hrs / 24)}d ago`
}
