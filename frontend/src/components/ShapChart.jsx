/**
 * ShapChart.jsx — Horizontal bar chart of SHAP feature contributions.
 * Shows the analyst WHY the ML model flagged this alert.
 */

import React from 'react'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip,
  ResponsiveContainer, Cell, LabelList
} from 'recharts'

const BAR_COLOR = '#3B82F6'

function CustomTooltip({ active, payload }) {
  if (!active || !payload?.length) return null
  const d = payload[0].payload
  return (
    <div className="bg-slate-800 border border-slate-700 rounded-lg p-3 text-xs shadow-xl">
      <div className="font-mono font-bold text-blue-300 mb-1">{d.feature}</div>
      <div className="text-slate-300">
        Raw value: <span className="font-mono text-slate-100">{d.value?.toFixed(4)}</span>
      </div>
      <div className="text-slate-300 mt-0.5">
        SHAP impact: <span className="font-mono text-blue-300">{d.shap_impact?.toFixed(4)}</span>
      </div>
    </div>
  )
}

export default function ShapChart({ explanation }) {
  if (!explanation || explanation.length === 0) {
    return (
      <div className="text-sm text-slate-500 italic py-3">
        No SHAP explanation available for this alert.
      </div>
    )
  }

  // Sort by impact descending and take top 5
  const data = [...explanation]
    .sort((a, b) => b.shap_impact - a.shap_impact)
    .slice(0, 5)
    .map(d => ({
      ...d,
      // Shorten long feature names for display
      label: d.feature.length > 22
        ? d.feature.slice(0, 20) + '…'
        : d.feature,
    }))

  return (
    <div>
      <div className="text-xs text-slate-400 mb-3 flex items-center gap-2">
        <span className="inline-block w-2 h-2 rounded-full bg-blue-400"></span>
        Top features that caused this alert (SHAP values)
      </div>
      <ResponsiveContainer width="100%" height={160}>
        <BarChart
          data={data}
          layout="vertical"
          margin={{ top: 0, right: 60, bottom: 0, left: 4 }}
        >
          <XAxis
            type="number"
            tick={{ fill: '#64748B', fontSize: 10 }}
            axisLine={false}
            tickLine={false}
          />
          <YAxis
            dataKey="label"
            type="category"
            tick={{ fill: '#94A3B8', fontSize: 10, fontFamily: 'JetBrains Mono' }}
            axisLine={false}
            tickLine={false}
            width={140}
          />
          <Tooltip content={<CustomTooltip />} cursor={{ fill: 'rgba(255,255,255,0.04)' }} />
          <Bar dataKey="shap_impact" radius={[0, 4, 4, 0]} maxBarSize={16}>
            {data.map((_, i) => (
              <Cell
                key={i}
                fill={i === 0 ? '#2563EB' : i === 1 ? '#3B82F6' : '#60A5FA'}
              />
            ))}
            <LabelList
              dataKey="shap_impact"
              position="right"
              formatter={v => v.toFixed(3)}
              style={{ fill: '#94A3B8', fontSize: 10, fontFamily: 'JetBrains Mono' }}
            />
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}
