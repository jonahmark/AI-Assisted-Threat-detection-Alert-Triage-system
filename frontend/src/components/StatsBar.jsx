/**
 * StatsBar.jsx — Top summary statistics panel.
 * Shows total alerts, open, reviewed, FP rate, and severity breakdown.
 */

import React from 'react'
import { Shield, AlertTriangle, CheckCircle, XCircle, Activity } from 'lucide-react'
import { formatPercent } from '../utils/severity.js'

function StatCard({ icon: Icon, label, value, color = 'text-slate-100', sub }) {
  return (
    <div className="card flex items-center gap-4 py-4">
      <div className={`p-2 rounded-lg bg-slate-800 ${color}`}>
        <Icon size={20} />
      </div>
      <div>
        <div className={`text-2xl font-bold ${color}`}>{value}</div>
        <div className="text-xs text-slate-400 mt-0.5">{label}</div>
        {sub && <div className="text-xs text-slate-500 mt-0.5">{sub}</div>}
      </div>
    </div>
  )
}

function SeverityPill({ label, count, colorClass }) {
  return (
    <div className="flex items-center gap-2 px-3 py-2 rounded-lg bg-slate-800 border border-slate-700">
      <span className={`text-xs font-mono font-bold ${colorClass}`}>{label}</span>
      <span className="text-sm font-bold text-slate-100">{count ?? 0}</span>
    </div>
  )
}

export default function StatsBar({ stats, loading }) {
  if (loading && !stats) {
    return (
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6 animate-pulse">
        {[...Array(4)].map((_, i) => (
          <div key={i} className="card h-20 bg-slate-800" />
        ))}
      </div>
    )
  }

  if (!stats) return null

  const sev = stats.severity_breakdown || {}
  const fpr = stats.false_positive_rate

  return (
    <div className="space-y-4 mb-6">
      {/* Main stat cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatCard
          icon={Activity}
          label="Total Alerts"
          value={stats.total_alerts ?? 0}
          color="text-blue-400"
        />
        <StatCard
          icon={AlertTriangle}
          label="Open Alerts"
          value={stats.open_alerts ?? 0}
          color="text-amber-400"
          sub="Awaiting analyst review"
        />
        <StatCard
          icon={CheckCircle}
          label="Reviewed"
          value={stats.reviewed_alerts ?? 0}
          color="text-green-400"
          sub={`${stats.true_positives ?? 0} TP · ${stats.false_positives ?? 0} FP`}
        />
        <StatCard
          icon={XCircle}
          label="False Positive Rate"
          value={formatPercent(fpr)}
          color={fpr > 0.10 ? 'text-red-400' : 'text-green-400'}
          sub={fpr > 0.10 ? 'Above 10% target' : 'Within target'}
        />
      </div>

      {/* Severity pills */}
      <div className="flex items-center gap-2 flex-wrap">
        <span className="text-xs text-slate-500 font-mono uppercase tracking-wider mr-1">
          Severity:
        </span>
        <SeverityPill label="Critical" count={sev.Critical} colorClass="text-purple-400" />
        <SeverityPill label="High"     count={sev.High}     colorClass="text-red-400"    />
        <SeverityPill label="Medium"   count={sev.Medium}   colorClass="text-amber-400"  />
        <SeverityPill label="Low"      count={sev.Low}      colorClass="text-blue-400"   />
        <SeverityPill label="Normal"   count={sev.None}     colorClass="text-slate-400"  />
      </div>
    </div>
  )
}
