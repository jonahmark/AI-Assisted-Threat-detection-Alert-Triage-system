/**
 * AlertCard.jsx — Expandable alert card shown in the alert feed.
 * Shows severity, category, MITRE ATT&CK, SHAP explanation,
 * and analyst TP/FP verdict buttons.
 */

import React, { useState } from 'react'
import {
  ChevronDown, ChevronUp, Shield, Target,
  CheckCircle2, XCircle, AlertTriangle, Clock
} from 'lucide-react'
import ShapChart from './ShapChart.jsx'
import {
  severityBadge, SEVERITY_TEXT, SEVERITY_DOT,
  formatScore, formatPercent
} from '../utils/severity.js'

function MitreBadge({ tacticId, techniqueId, tactic, technique }) {
  return (
    <div className="flex items-start gap-3 p-3 bg-slate-800/60 rounded-lg border border-slate-700">
      <Target size={16} className="text-blue-400 mt-0.5 flex-shrink-0" />
      <div className="min-w-0">
        <div className="flex gap-2 flex-wrap mb-1">
          <span className="font-mono text-xs bg-blue-900/50 text-blue-300
                           border border-blue-800 px-1.5 py-0.5 rounded">
            {tacticId}
          </span>
          <span className="font-mono text-xs bg-slate-800 text-slate-400
                           border border-slate-700 px-1.5 py-0.5 rounded">
            {techniqueId}
          </span>
        </div>
        <div className="text-xs font-semibold text-slate-200">{tactic} → {technique}</div>
      </div>
    </div>
  )
}

function VerdictButtons({ alertId, currentVerdict, onVerdict }) {
  const [submitting, setSubmitting] = useState(false)
  const [localVerdict, setLocalVerdict] = useState(currentVerdict)

  async function handle(verdict) {
    setSubmitting(true)
    const result = await onVerdict(alertId, verdict)
    if (result.success) setLocalVerdict(verdict)
    setSubmitting(false)
  }

  if (localVerdict) {
    return (
      <div className={`flex items-center gap-2 text-sm font-medium
        ${localVerdict === 'TP' ? 'text-green-400' : 'text-slate-400'}`}>
        {localVerdict === 'TP'
          ? <><CheckCircle2 size={16} /> Confirmed: True Positive</>
          : <><XCircle size={16} /> Dismissed: False Positive</>
        }
      </div>
    )
  }

  return (
    <div className="flex items-center gap-2">
      <span className="text-xs text-slate-500">Analyst verdict:</span>
      <button
        disabled={submitting}
        onClick={() => handle('TP')}
        className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm
                   font-medium bg-green-900/40 text-green-300 border border-green-800
                   hover:bg-green-900/70 transition-colors disabled:opacity-50"
      >
        <CheckCircle2 size={14} /> True Positive
      </button>
      <button
        disabled={submitting}
        onClick={() => handle('FP')}
        className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm
                   font-medium bg-slate-800 text-slate-400 border border-slate-700
                   hover:bg-slate-700 transition-colors disabled:opacity-50"
      >
        <XCircle size={14} /> False Positive
      </button>
    </div>
  )
}

export default function AlertCard({ alert, onVerdict }) {
  const [expanded, setExpanded] = useState(false)

  const {
    alert_id, attack_category, severity, anomaly_score, confidence,
    mitre_tactic, mitre_tactic_id, mitre_technique, mitre_tech_id,
    mitre_desc, shap_explanation, recommendation,
    status, analyst_verdict
  } = alert

  const badgeClass  = severityBadge(severity)
  const dotClass    = SEVERITY_DOT[severity]   || 'bg-slate-500'
  const textClass   = SEVERITY_TEXT[severity]  || 'text-slate-400'
  const isReviewed  = status === 'reviewed'

  return (
    <div className={`card transition-all duration-200 ${
      isReviewed ? 'opacity-60' : ''
    } ${expanded ? 'border-slate-600' : 'hover:border-slate-700'}`}>

      {/* ── Row: collapsed view ─────────────────────────────── */}
      <div
        className="flex items-center gap-3 cursor-pointer select-none"
        onClick={() => setExpanded(e => !e)}
      >
        {/* Severity dot */}
        <span className={`w-2.5 h-2.5 rounded-full flex-shrink-0 ${dotClass}`} />

        {/* Severity badge */}
        <span className={`text-xs font-mono font-bold px-2 py-0.5 rounded-md ${badgeClass}`}>
          {severity}
        </span>

        {/* Category */}
        <span className="text-sm font-semibold text-slate-200 flex-1">
          {attack_category === 'Normal' ? 'Normal Traffic' : `${attack_category} Attack`}
        </span>

        {/* MITRE tactic */}
        <span className="hidden md:block text-xs font-mono text-slate-500 flex-shrink-0">
          {mitre_tactic_id} · {mitre_tactic}
        </span>

        {/* Confidence */}
        <span className={`text-xs font-mono flex-shrink-0 ${textClass}`}>
          {formatPercent(confidence)}
        </span>

        {/* Status */}
        {isReviewed && (
          <span className="text-xs text-slate-500 font-mono flex-shrink-0">
            {analyst_verdict}
          </span>
        )}

        {/* Expand icon */}
        <span className="text-slate-600 ml-1 flex-shrink-0">
          {expanded ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
        </span>
      </div>

      {/* ── Expanded detail panel ───────────────────────────── */}
      {expanded && (
        <div className="mt-4 pt-4 border-t border-slate-800 space-y-4">

          {/* Score row */}
          <div className="grid grid-cols-3 gap-3">
            <div className="bg-slate-800/50 rounded-lg p-3">
              <div className="text-xs text-slate-500 mb-1">Alert ID</div>
              <div className="font-mono text-sm text-slate-200">#{alert_id}</div>
            </div>
            <div className="bg-slate-800/50 rounded-lg p-3">
              <div className="text-xs text-slate-500 mb-1">Anomaly Score</div>
              <div className={`font-mono text-sm ${textClass}`}>
                {formatScore(anomaly_score)}
              </div>
            </div>
            <div className="bg-slate-800/50 rounded-lg p-3">
              <div className="text-xs text-slate-500 mb-1">Classifier Confidence</div>
              <div className={`font-mono text-sm ${textClass}`}>
                {formatPercent(confidence)}
              </div>
            </div>
          </div>

          {/* MITRE ATT&CK */}
          <div>
            <div className="text-xs text-slate-500 uppercase tracking-wider font-mono mb-2 flex items-center gap-2">
              <Shield size={12} /> MITRE ATT&amp;CK
            </div>
            <MitreBadge
              tacticId={mitre_tactic_id}
              techniqueId={mitre_tech_id}
              tactic={mitre_tactic}
              technique={mitre_technique}
            />
            <p className="text-xs text-slate-400 mt-2 leading-relaxed">{mitre_desc}</p>
          </div>

          {/* SHAP Explanation */}
          {shap_explanation && shap_explanation.length > 0 && (
            <div>
              <div className="text-xs text-slate-500 uppercase tracking-wider font-mono mb-2">
                AI Explanation (SHAP)
              </div>
              <div className="bg-slate-800/40 rounded-lg p-3">
                <ShapChart explanation={shap_explanation} />
              </div>
            </div>
          )}

          {/* Recommendation */}
          <div className={`flex gap-2 p-3 rounded-lg border text-sm
            ${severity === 'Critical' ? 'bg-purple-900/20 border-purple-800 text-purple-200'
            : severity === 'High'     ? 'bg-red-900/20    border-red-800    text-red-200'
            : severity === 'Medium'   ? 'bg-amber-900/20  border-amber-800  text-amber-200'
            :                           'bg-slate-800      border-slate-700  text-slate-300'}`}>
            <AlertTriangle size={16} className="flex-shrink-0 mt-0.5" />
            <span>{recommendation}</span>
          </div>

          {/* Verdict buttons */}
          <div className="flex items-center justify-between pt-1">
            <VerdictButtons
              alertId={alert_id}
              currentVerdict={analyst_verdict}
              onVerdict={onVerdict}
            />
            <span className="text-xs text-slate-600 font-mono">
              {isReviewed ? '● reviewed' : '○ open'}
            </span>
          </div>

        </div>
      )}
    </div>
  )
}
