"""
Triage Engine
=============
Takes classifier output and enriches each alert with:
  1. Severity score   — Critical / High / Medium / Low / None
  2. MITRE ATT&CK     — Tactic + Technique ID + description
  3. SHAP explanation — top features that caused the alert
  4. Recommended action for the analyst

Run from project root:
    python src/triage/triage_engine.py
"""

import os
import sys
import json
import numpy as np
import pandas as pd
import joblib
import shap

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from src.preprocessing.config import SEVERITY_MAP, SEVERITY_COLOR

PROCESSED_DIR = "data/processed"
MODELS_DIR    = "models"
DOCS_DIR      = "docs"

# ── MITRE ATT&CK Mapping ──────────────────────────────────────
# Maps attack category → MITRE tactic + technique
MITRE_MAP = {
    "Normal": {
        "tactic":      "N/A",
        "tactic_id":   "N/A",
        "technique":   "No attack detected",
        "technique_id":"N/A",
        "description": "Traffic matches normal baseline behaviour.",
    },
    "DoS": {
        "tactic":      "Impact",
        "tactic_id":   "TA0040",
        "technique":   "Network Denial of Service",
        "technique_id":"T1498",
        "description": "Attacker attempts to make a network resource unavailable "
                       "by flooding it with traffic (e.g. SYN flood, UDP flood, Smurf).",
    },
    "Probe": {
        "tactic":      "Reconnaissance",
        "tactic_id":   "TA0043",
        "technique":   "Active Scanning",
        "technique_id":"T1595",
        "description": "Attacker scans the network to discover hosts, open ports, "
                       "and services (e.g. nmap, portsweep, ipsweep).",
    },
    "R2L": {
        "tactic":      "Initial Access",
        "tactic_id":   "TA0001",
        "technique":   "Valid Accounts / Brute Force",
        "technique_id":"T1078 / T1110",
        "description": "Remote attacker attempts to gain local access by exploiting "
                       "authentication weaknesses (e.g. FTP write, guess_passwd).",
    },
    "U2R": {
        "tactic":      "Privilege Escalation",
        "tactic_id":   "TA0004",
        "technique":   "Exploitation for Privilege Escalation",
        "technique_id":"T1068",
        "description": "Local attacker attempts to gain root/admin privileges "
                       "by exploiting vulnerabilities (e.g. buffer overflow, rootkit).",
    },
}

# ── Analyst Recommendations ───────────────────────────────────
RECOMMENDATIONS = {
    "None":     "No action required. Traffic is normal.",
    "Low":      "Monitor and log. Investigate if activity persists or escalates.",
    "Medium":   "Investigate promptly. Check source IP, review auth logs, "
                "consider blocking if confirmed malicious.",
    "High":     "Respond immediately. Consider isolating affected segment. "
                "Preserve logs for forensic analysis.",
    "Critical": "URGENT — Escalate immediately. Contain affected system. "
                "Initiate incident response procedure.",
}


def compute_shap_explanation(model, X_sample: pd.DataFrame,
                              feature_names: list,
                              top_n: int = 5,
                              is_xgb: bool = False) -> list:
    """
    Compute SHAP values for a single sample.
    Returns top N features with their SHAP contribution values.
    """
    try:
        if is_xgb:
            explainer = shap.TreeExplainer(model)
        else:
            explainer = shap.TreeExplainer(model)

        shap_values = explainer.shap_values(X_sample)

        # For multi-class: shap_values is a list — take the predicted class
        if isinstance(shap_values, list):
            # Use absolute mean across classes
            abs_vals = np.mean(
                [np.abs(sv) for sv in shap_values], axis=0
            ).flatten()
        else:
            abs_vals = np.abs(shap_values).flatten()

        # Get top N feature indices
        top_indices = np.argsort(abs_vals)[::-1][:top_n]

        explanation = []
        for idx in top_indices:
            explanation.append({
                "feature":     feature_names[idx],
                "value":       float(X_sample.iloc[0, idx]),
                "shap_impact": float(abs_vals[idx]),
            })
        return explanation

    except Exception as e:
        # If SHAP fails for any reason, return empty
        return [{"feature": "SHAP unavailable", "value": 0, "shap_impact": 0}]


def build_alert(row_idx: int,
                attack_category: str,
                anomaly_score: float,
                confidence: float,
                shap_explanation: list) -> dict:
    """Build a structured alert object from triage results."""
    severity   = SEVERITY_MAP.get(attack_category, "Low")
    mitre      = MITRE_MAP.get(attack_category, MITRE_MAP["Normal"])
    color      = SEVERITY_COLOR.get(severity, "#64748B")
    rec        = RECOMMENDATIONS.get(severity, "Investigate.")

    return {
        "alert_id":        row_idx,
        "attack_category": attack_category,
        "severity":        severity,
        "severity_color":  color,
        "anomaly_score":   round(anomaly_score, 4),
        "confidence":      round(confidence, 4),
        "mitre_tactic":    mitre["tactic"],
        "mitre_tactic_id": mitre["tactic_id"],
        "mitre_technique": mitre["technique"],
        "mitre_tech_id":   mitre["technique_id"],
        "mitre_desc":      mitre["description"],
        "shap_explanation":shap_explanation,
        "recommendation":  rec,
        "status":          "open",       # analyst hasn't reviewed yet
        "analyst_verdict": None,         # TP / FP — filled by analyst
    }


def run_triage_on_sample(n_samples: int = 100):
    """
    Run the full triage pipeline on a sample of test data.
    Produces a structured list of alert objects and saves to JSON.
    """
    print("\n" + "="*60)
    print("  Triage Engine — Alert Generation")
    print("="*60)

    # ── Load models ────────────────────────────────────────────
    print("\n[1/4] Loading models...")
    if not os.path.exists(f"{MODELS_DIR}/isolation_forest.pkl"):
        print("  ERROR: Run detection training first.")
        print("  python src/detection/train_isolation_forest.py")
        sys.exit(1)

    iso_forest  = joblib.load(f"{MODELS_DIR}/isolation_forest.pkl")
    classifier  = joblib.load(f"{MODELS_DIR}/best_classifier.pkl")
    label_enc   = joblib.load(f"{MODELS_DIR}/label_encoder_classifier.pkl")

    with open(f"{MODELS_DIR}/best_classifier_name.txt") as f:
        clf_name = f.read().strip()
    is_xgb = (clf_name == "XGBoost")

    print(f"  Anomaly Detector: Isolation Forest")
    print(f"  Classifier:       {clf_name}")

    # ── Load data ──────────────────────────────────────────────
    print("\n[2/4] Loading test data...")
    X_test = pd.read_csv(f"{PROCESSED_DIR}/X_test.csv")
    y_test = pd.read_csv(f"{PROCESSED_DIR}/y_test_cat.csv").squeeze()

    with open(f"{PROCESSED_DIR}/feature_columns.txt") as f:
        feature_cols = [line.strip() for line in f.readlines()]

    # Sample n_samples rows from the test set
    sample_idx = np.random.choice(len(X_test), size=n_samples, replace=False)
    X_sample   = X_test.iloc[sample_idx].reset_index(drop=True)
    y_sample   = y_test.iloc[sample_idx].reset_index(drop=True)

    print(f"  Sampled {n_samples} test records for triage demo")

    # ── Run detection + classification ─────────────────────────
    print("\n[3/4] Running detection and classification...")

    # Isolation Forest scores
    anomaly_scores = iso_forest.decision_function(X_sample)
    is_anomaly     = iso_forest.predict(X_sample) == -1

    # Classifier predictions and confidence
    if is_xgb:
        pred_enc    = classifier.predict(X_sample)
        pred_proba  = classifier.predict_proba(X_sample)
        pred_labels = label_enc.inverse_transform(pred_enc.astype(int))
    else:
        pred_labels = classifier.predict(X_sample)
        pred_proba  = classifier.predict_proba(X_sample)

    # ── Build alert objects ────────────────────────────────────
    print("\n[4/4] Building and saving alerts...")
    os.makedirs(DOCS_DIR, exist_ok=True)

    alerts    = []
    summaries = []

    for i in range(n_samples):
        category   = pred_labels[i]
        confidence = float(np.max(pred_proba[i]))
        a_score    = float(anomaly_scores[i])

        # Only compute SHAP for actual alerts (not Normal), for performance
        if category != "Normal":
            shap_exp = compute_shap_explanation(
                classifier,
                X_sample.iloc[[i]],
                feature_cols,
                top_n=5,
                is_xgb=is_xgb
            )
        else:
            shap_exp = []

        alert = build_alert(
            row_idx=int(sample_idx[i]),
            attack_category=category,
            anomaly_score=a_score,
            confidence=confidence,
            shap_explanation=shap_exp
        )
        alerts.append(alert)

        summaries.append({
            "alert_id":        alert["alert_id"],
            "attack_category": category,
            "severity":        alert["severity"],
            "confidence":      round(confidence, 3),
            "true_label":      y_sample.iloc[i],
        })

    # Sort by severity (Critical first)
    severity_order = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3, "None": 4}
    alerts    = sorted(alerts,    key=lambda x: severity_order.get(x["severity"], 5))
    summaries = sorted(summaries, key=lambda x: severity_order.get(x["severity"], 5))

    # Save full alerts to JSON (used by FastAPI)
    alerts_path = f"{PROCESSED_DIR}/alerts.json"
    with open(alerts_path, "w") as f:
        json.dump(alerts, f, indent=2)

    # Save summary CSV for quick inspection
    summary_df = pd.DataFrame(summaries)
    summary_df.to_csv(f"{PROCESSED_DIR}/alert_summary.csv", index=False)

    # ── Print summary ──────────────────────────────────────────
    print("\n  Alert Severity Breakdown:")
    print(summary_df["severity"].value_counts().to_string())
    print(f"\n  Total alerts generated: {len(alerts)}")
    print(f"  Alerts saved to: {alerts_path}")

    print("\n" + "="*60)
    print("  Triage Engine complete!")
    print("="*60)
    print("\n  Next step:")
    print("  Run: uvicorn src.api.main:app --reload")

    return alerts


if __name__ == "__main__":
    np.random.seed(42)
    run_triage_on_sample(n_samples=200)
