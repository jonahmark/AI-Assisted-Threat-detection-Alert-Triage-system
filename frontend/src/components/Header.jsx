/**
 * Header.jsx — Dashboard top navigation bar.
 */

import React, { useState, useEffect } from 'react'
import { Shield, Wifi, WifiOff, RefreshCw } from 'lucide-react'
import { fetchHealth } from '../utils/api.js'

export default function Header({ onRefresh }) {
  const [online,    setOnline]    = useState(null)  // null = checking
  const [lastCheck, setLastCheck] = useState(null)

  async function checkHealth() {
    try {
      await fetchHealth()
      setOnline(true)
    } catch {
      setOnline(false)
    }
    setLastCheck(new Date())
  }

  useEffect(() => {
    checkHealth()
    const t = setInterval(checkHealth, 15000)
    return () => clearInterval(t)
  }, [])

  return (
    <header className="bg-slate-900 border-b border-slate-800 px-6 py-3 sticky top-0 z-50">
      <div className="max-w-screen-2xl mx-auto flex items-center justify-between gap-4">

        {/* Logo + title */}
        <div className="flex items-center gap-3">
          <div className="p-2 bg-blue-600 rounded-lg">
            <Shield size={18} className="text-white" />
          </div>
          <div>
            <div className="text-sm font-bold text-slate-100 leading-tight">
              AI-SOC Triage
            </div>
            <div className="text-xs text-slate-500 leading-tight">
              Analyst Dashboard · Phase One
            </div>
          </div>
        </div>

        {/* Centre: system label */}
        <div className="hidden md:block text-xs font-mono text-slate-600 tracking-wider uppercase">
          AI-Assisted Threat Detection &amp; Alert Triage System
        </div>

        {/* Right: status + refresh */}
        <div className="flex items-center gap-3">

          {/* API status */}
          <div className={`flex items-center gap-1.5 text-xs font-mono px-2.5 py-1.5
            rounded-lg border ${
              online === true  ? 'border-green-800 bg-green-900/30 text-green-400' :
              online === false ? 'border-red-800   bg-red-900/30   text-red-400'   :
                                 'border-slate-700 bg-slate-800    text-slate-500'
            }`}>
            {online === true  && <><Wifi    size={12} /> API Online</>}
            {online === false && <><WifiOff size={12} /> API Offline</>}
            {online === null  && <>Checking...</>}
          </div>

          {/* Refresh button */}
          <button
            onClick={onRefresh}
            title="Refresh alerts"
            className="p-1.5 rounded-lg border border-slate-700 text-slate-400
                       hover:bg-slate-800 hover:text-slate-200 transition-colors"
          >
            <RefreshCw size={15} />
          </button>

          {/* UCU badge */}
          <div className="hidden lg:flex items-center gap-1.5 text-xs text-slate-600
                          font-mono border-l border-slate-800 pl-3">
            UCU · S24B23/105
          </div>
        </div>

      </div>
    </header>
  )
}
