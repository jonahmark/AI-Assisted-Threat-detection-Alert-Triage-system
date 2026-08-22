/**
 * ChartsPanel.jsx — Two charts shown in the right sidebar:
 *   1. Donut chart — alerts by attack category
 *   2. Bar chart   — alerts by severity
 */

import React from 'react'
import {
  PieChart, Pie, Cell, Tooltip as PieTooltip, ResponsiveContainer,
  BarChart, Bar, XAxis, YAxis, Tooltip as BarTooltip, Cell as BarCell
} from 'recharts'
import { CATEGORY_COLOR, SEVERITY_BAR } from '../utils/severity.js'

// ── Donut chart: attack categories ──────────────────────────

function CategoryTooltip({ active, payload }) {
  if (!active || !payload?.length) return null
  const d = payload[0]
  return (
    <div className="bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-xs shadow-xl">
      <span className="font-semibold text-slate-100">{d.name}</span>
      <span className="text-slate-400 ml-2">{d.value} alerts</span>
    </div>
  )
}

function CategoryDonut({ categoryBreakdown }) {
  const data = Object.entries(categoryBreakdown || {})
    .map(([name, value]) => ({ name, value }))
    .filter(d => d.value > 0)
    .sort((a, b) => b.value - a.value)

  if (data.length === 0) return (
    <div className="text-xs text-slate-600 italic text-center py-4">No data</div>
  )

  return (
    <div>
      <div className="text-xs text-slate-500 uppercase tracking-wider font-mono mb-3">
        Alerts by Category
      </div>
      <ResponsiveContainer width="100%" height={180}>
        <PieChart>
          <Pie
            data={data}
            cx="50%" cy="50%"
            innerRadius={48} outerRadius={72}
            paddingAngle={2}
            dataKey="value"
          >
            {data.map((entry, i) => (
              <Cell
                key={i}
                fill={CATEGORY_COLOR[entry.name] || '#475569'}
                stroke="transparent"
              />
            ))}
          </Pie>
          <PieTooltip content={<CategoryTooltip />} />
        </PieChart>
      </ResponsiveContainer>
      {/* Legend */}
      <div className="flex flex-col gap-1.5 mt-1">
        {data.map((d, i) => (
          <div key={i} className="flex items-center justify-between text-xs">
            <div className="flex items-center gap-2">
              <span
                className="w-2 h-2 rounded-full flex-shrink-0"
                style={{ background: CATEGORY_COLOR[d.name] || '#475569' }}
              />
              <span className="text-slate-400 font-mono">{d.name}</span>
            </div>
            <span className="text-slate-300 font-mono font-medium">{d.value}</span>
          </div>
        ))}
      </div>
    </div>
  )
}

// ── Bar chart: severity levels ───────────────────────────────

function SeverityTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null
  return (
    <div className="bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-xs shadow-xl">
      <span className="font-semibold text-slate-100">{label}</span>
      <span className="text-slate-400 ml-2">{payload[0].value} alerts</span>
    </div>
  )
}

function SeverityBar({ severityBreakdown }) {
  const order = ['Critical', 'High', 'Medium', 'Low', 'None']
  const data = order
    .filter(s => severityBreakdown?.[s] !== undefined)
    .map(s => ({ name: s, value: severityBreakdown[s] || 0 }))

  if (data.length === 0) return (
    <div className="text-xs text-slate-600 italic text-center py-4">No data</div>
  )

  return (
    <div>
      <div className="text-xs text-slate-500 uppercase tracking-wider font-mono mb-3">
        Alerts by Severity
      </div>
      <ResponsiveContainer width="100%" height={150}>
        <BarChart data={data} margin={{ top: 4, right: 4, bottom: 0, left: -24 }}>
          <XAxis
            dataKey="name"
            tick={{ fill: '#64748B', fontSize: 10 }}
            axisLine={false} tickLine={false}
          />
          <YAxis
            tick={{ fill: '#64748B', fontSize: 10 }}
            axisLine={false} tickLine={false}
          />
          <BarTooltip content={<SeverityTooltip />} cursor={{ fill: 'rgba(255,255,255,0.03)' }} />
          <Bar dataKey="value" radius={[4, 4, 0, 0]} maxBarSize={32}>
            {data.map((d, i) => (
              <BarCell key={i} fill={SEVERITY_BAR[d.name] || '#475569'} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}

// ── Main panel ───────────────────────────────────────────────

export default function ChartsPanel({ stats }) {
  if (!stats) return null

  return (
    <div className="space-y-6">
      <div className="card">
        <CategoryDonut categoryBreakdown={stats.category_breakdown} />
      </div>
      <div className="card">
        <SeverityBar severityBreakdown={stats.severity_breakdown} />
      </div>
    </div>
  )
}
