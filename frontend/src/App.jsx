/**
 * App.jsx — Root component.
 * Wires together Header, StatsBar, AlertFilters, AlertFeed, and ChartsPanel.
 *
 * Layout:
 *   [Header]
 *   [StatsBar — full width]
 *   [AlertFilters — full width]
 *   [AlertFeed (3/4 width)] | [ChartsPanel (1/4 width)]
 */

import React from 'react'
import Header      from './components/Header.jsx'
import StatsBar    from './components/StatsBar.jsx'
import AlertFilters from './components/AlertFilters.jsx'
import AlertFeed   from './components/AlertFeed.jsx'
import ChartsPanel from './components/ChartsPanel.jsx'
import { useAlerts } from './hooks/useAlerts.js'

export default function App() {
  const {
    alerts, stats, loading, error,
    total, page, totalPages, filters,
    setPage, updateFilter, clearFilters,
    handleVerdict, refresh,
  } = useAlerts()

  return (
    <div className="min-h-screen bg-slate-950">

      {/* ── Top navigation bar ─────────────────────────────── */}
      <Header onRefresh={refresh} />

      {/* ── Main content ───────────────────────────────────── */}
      <main className="max-w-screen-2xl mx-auto px-5 py-5">

        {/* Stats summary cards */}
        <StatsBar stats={stats} loading={loading} />

        {/* Page title */}
        <div className="flex items-center justify-between mb-4">
          <div>
            <h1 className="text-lg font-bold text-slate-100">Alert Feed</h1>
            <p className="text-xs text-slate-500 mt-0.5">
              All alerts are pre-sorted by severity — Critical first.
              Expand any alert to see SHAP explanation and MITRE ATT&amp;CK mapping.
            </p>
          </div>
          <div className="text-xs font-mono text-slate-600">
            All response decisions remain with the analyst.
          </div>
        </div>

        {/* Filter bar */}
        <AlertFilters
          filters={filters}
          updateFilter={updateFilter}
          clearFilters={clearFilters}
          refresh={refresh}
          total={total}
        />

        {/* Two-column layout: feed + charts */}
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-5">

          {/* Alert feed — takes 3/4 width on large screens */}
          <div className="lg:col-span-3">
            <AlertFeed
              alerts={alerts}
              loading={loading}
              error={error}
              page={page}
              totalPages={totalPages}
              onPage={setPage}
              onVerdict={handleVerdict}
            />
          </div>

          {/* Charts sidebar — takes 1/4 width */}
          <div className="lg:col-span-1">
            <ChartsPanel stats={stats} />

            {/* Phase note */}
            <div className="card mt-4 text-xs text-slate-500 leading-relaxed">
              <div className="font-mono text-slate-400 font-semibold mb-1">
                Phase 1 of 4
              </div>
              This system handles <span className="text-slate-300">detection</span> and{' '}
              <span className="text-slate-300">triage</span> only.
              Automated response, UEBA, and federated threat intelligence
              are planned for Phase 2–4.
            </div>
          </div>

        </div>
      </main>

      {/* ── Footer ─────────────────────────────────────────── */}
      <footer className="border-t border-slate-900 mt-10 py-4 px-5 text-center">
        <p className="text-xs text-slate-700 font-mono">
          AI-Assisted Threat Detection &amp; Alert Triage System · Phase One ·
          Mutebi Jonah Mark · S24B23/105 · Uganda Christian University · 2026
        </p>
      </footer>

    </div>
  )
}
