/**
 * AlertFeed.jsx — Scrollable paginated list of alert cards.
 */

import React from 'react'
import { ChevronLeft, ChevronRight, Loader2, AlertOctagon } from 'lucide-react'
import AlertCard from './AlertCard.jsx'

function Pagination({ page, totalPages, onPage }) {
  if (totalPages <= 1) return null
  return (
    <div className="flex items-center justify-center gap-3 mt-5">
      <button
        disabled={page <= 1}
        onClick={() => onPage(page - 1)}
        className="p-1.5 rounded-lg border border-slate-700 text-slate-400
                   hover:bg-slate-800 disabled:opacity-30 disabled:cursor-not-allowed
                   transition-colors"
      >
        <ChevronLeft size={16} />
      </button>
      <span className="text-sm font-mono text-slate-400">
        Page {page} of {totalPages}
      </span>
      <button
        disabled={page >= totalPages}
        onClick={() => onPage(page + 1)}
        className="p-1.5 rounded-lg border border-slate-700 text-slate-400
                   hover:bg-slate-800 disabled:opacity-30 disabled:cursor-not-allowed
                   transition-colors"
      >
        <ChevronRight size={16} />
      </button>
    </div>
  )
}

export default function AlertFeed({
  alerts, loading, error, page, totalPages, onPage, onVerdict
}) {
  if (loading && alerts.length === 0) {
    return (
      <div className="flex items-center justify-center h-48 text-slate-500">
        <Loader2 size={24} className="animate-spin mr-3" />
        Loading alerts...
      </div>
    )
  }

  if (error) {
    return (
      <div className="card border-red-900 bg-red-950/20">
        <div className="flex items-center gap-3 text-red-400">
          <AlertOctagon size={20} />
          <div>
            <div className="font-semibold">Failed to load alerts</div>
            <div className="text-sm text-red-500 mt-0.5">{error}</div>
            <div className="text-xs text-slate-500 mt-1">
              Make sure the FastAPI backend is running:
              <code className="font-mono ml-1 text-slate-400">
                uvicorn src.api.main:app --reload
              </code>
            </div>
          </div>
        </div>
      </div>
    )
  }

  if (alerts.length === 0) {
    return (
      <div className="card text-center py-12 text-slate-500">
        <AlertOctagon size={32} className="mx-auto mb-3 opacity-40" />
        <div className="text-sm">No alerts match the current filters.</div>
      </div>
    )
  }

  return (
    <div>
      {/* Loading overlay for filter changes */}
      {loading && (
        <div className="text-xs text-slate-500 font-mono mb-3 flex items-center gap-2">
          <Loader2 size={12} className="animate-spin" /> Refreshing...
        </div>
      )}

      <div className="space-y-3">
        {alerts.map(alert => (
          <AlertCard
            key={alert.alert_id}
            alert={alert}
            onVerdict={onVerdict}
          />
        ))}
      </div>

      <Pagination page={page} totalPages={totalPages} onPage={onPage} />
    </div>
  )
}
