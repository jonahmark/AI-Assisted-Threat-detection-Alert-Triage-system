/**
 * useAlerts.js — Custom hook for alert data management.
 * Handles fetching, filtering, pagination, and verdict submission.
 */

import { useState, useEffect, useCallback } from 'react'
import { fetchAlerts, fetchStats, submitVerdict } from '../utils/api.js'

export function useAlerts() {
  const [alerts,      setAlerts]      = useState([])
  const [stats,       setStats]       = useState(null)
  const [loading,     setLoading]     = useState(true)
  const [error,       setError]       = useState(null)
  const [total,       setTotal]       = useState(0)
  const [page,        setPage]        = useState(1)
  const [filters,     setFilters]     = useState({
    severity: '',
    category: '',
    status:   '',
  })

  const PAGE_SIZE = 20

  // ── Fetch alerts ─────────────────────────────────────────────
  const loadAlerts = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await fetchAlerts({
        page,
        pageSize: PAGE_SIZE,
        severity: filters.severity || undefined,
        category: filters.category || undefined,
        status:   filters.status   || undefined,
      })
      setAlerts(data.alerts || [])
      setTotal(data.total  || 0)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [page, filters])

  // ── Fetch stats ──────────────────────────────────────────────
  const loadStats = useCallback(async () => {
    try {
      const data = await fetchStats()
      setStats(data)
    } catch {
      // stats failing shouldn't break the page
    }
  }, [])

  // ── Auto-refresh every 30 seconds ───────────────────────────
  useEffect(() => {
    loadAlerts()
    loadStats()
    const interval = setInterval(() => {
      loadAlerts()
      loadStats()
    }, 30000)
    return () => clearInterval(interval)
  }, [loadAlerts, loadStats])

  // ── Submit analyst verdict ───────────────────────────────────
  const handleVerdict = useCallback(async (alertId, verdict, notes = '') => {
    try {
      await submitVerdict(alertId, verdict, notes)
      // Optimistically update local state
      setAlerts(prev =>
        prev.map(a =>
          a.alert_id === alertId
            ? { ...a, analyst_verdict: verdict, status: 'reviewed' }
            : a
        )
      )
      // Refresh stats
      loadStats()
      return { success: true }
    } catch (err) {
      return { success: false, error: err.message }
    }
  }, [loadStats])

  // ── Update filters ───────────────────────────────────────────
  const updateFilter = useCallback((key, value) => {
    setPage(1) // reset to page 1 on filter change
    setFilters(prev => ({ ...prev, [key]: value }))
  }, [])

  const clearFilters = useCallback(() => {
    setPage(1)
    setFilters({ severity: '', category: '', status: '' })
  }, [])

  const totalPages = Math.ceil(total / PAGE_SIZE)

  return {
    alerts, stats, loading, error,
    total, page, totalPages, filters,
    setPage, updateFilter, clearFilters,
    handleVerdict, refresh: loadAlerts,
  }
}
