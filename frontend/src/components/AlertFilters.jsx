/**
 * AlertFilters.jsx — Filter bar for the alert list.
 */

import React from 'react'
import { Filter, X, RefreshCw } from 'lucide-react'

const SEVERITIES = ['', 'Critical', 'High', 'Medium', 'Low', 'None']
const CATEGORIES = ['', 'DoS', 'Probe', 'R2L', 'U2R', 'Normal']
const STATUSES   = ['', 'open', 'reviewed']

function Select({ label, value, options, onChange, colorFn }) {
  return (
    <div className="flex flex-col gap-1">
      <label className="text-xs text-slate-500 font-mono uppercase tracking-wider">
        {label}
      </label>
      <select
        value={value}
        onChange={e => onChange(e.target.value)}
        className="bg-slate-800 border border-slate-700 text-slate-200 text-sm
                   rounded-lg px-3 py-2 focus:outline-none focus:border-blue-500
                   cursor-pointer min-w-[130px]"
      >
        {options.map(opt => (
          <option key={opt} value={opt}>
            {opt || `All ${label}s`}
          </option>
        ))}
      </select>
    </div>
  )
}

export default function AlertFilters({ filters, updateFilter, clearFilters, refresh, total }) {
  const hasFilters = Object.values(filters).some(Boolean)

  return (
    <div className="card mb-4">
      <div className="flex items-end gap-4 flex-wrap">
        <div className="flex items-center gap-2 text-slate-400 mr-2">
          <Filter size={16} />
          <span className="text-sm font-medium">Filter</span>
        </div>

        <Select
          label="Severity"
          value={filters.severity}
          options={SEVERITIES}
          onChange={v => updateFilter('severity', v)}
        />
        <Select
          label="Category"
          value={filters.category}
          options={CATEGORIES}
          onChange={v => updateFilter('category', v)}
        />
        <Select
          label="Status"
          value={filters.status}
          options={STATUSES}
          onChange={v => updateFilter('status', v)}
        />

        {/* Actions */}
        <div className="flex items-end gap-2 ml-auto">
          {hasFilters && (
            <button
              onClick={clearFilters}
              className="flex items-center gap-1.5 px-3 py-2 rounded-lg
                         text-sm text-slate-300 border border-slate-700
                         hover:bg-slate-800 transition-colors"
            >
              <X size={14} /> Clear
            </button>
          )}
          <button
            onClick={refresh}
            className="flex items-center gap-1.5 px-3 py-2 rounded-lg
                       text-sm text-blue-400 border border-blue-800
                       hover:bg-blue-900/30 transition-colors"
          >
            <RefreshCw size={14} /> Refresh
          </button>
          <span className="text-xs text-slate-500 font-mono self-center ml-2">
            {total} alerts
          </span>
        </div>
      </div>
    </div>
  )
}
