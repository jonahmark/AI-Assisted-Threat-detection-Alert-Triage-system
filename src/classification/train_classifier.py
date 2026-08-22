"""
Attack Classifier — Random Forest vs XGBoost
=============================================
Trains both classifiers on NSL-KDD, compares them,
and saves the best-performing model for the triage pipeline.

Attack categories: Normal | DoS | Probe | R2L | U2R

Run from project root:
    python src/classification/train_classifier.py
"""

import os
import sys
import numpy as np
import pandas as pd
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    classification_report, confusion_matrix,
    f1_score, precision_score, recall_score,
    ConfusionMatrixDisplay
)
from sklearn.preprocessing import LabelEncoder
import xgboost as xgb

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

PROCESSED_DIR = "data/processed"
MODELS_DIR    = "models"
DOCS_DIR      = "docs"

CLASSES = ["Normal", "DoS", "Probe", "R2L", "U2R"]


def load_data():
    print("  Loading processed data...")
    X_train = pd.read_csv(f"{PROCESSED_DIR}/X_train.csv")
    X_test  = pd.read_csv(f"{PROCESSED_DIR}/X_test.csv")
    y_train = pd.read_csv(f"{PROCESSED_DIR}/y_train_cat.csv").squeeze()
    y_test  = pd.read_csv(f"{PROCESSED_DIR}/y_test_cat.csv").squeeze()
    return X_train, X_test, y_train, y_test


def encode_labels(y_train, y_test):
    """Encode string category labels to integers for XGBoost."""
    le = LabelEncoder()
    le.fit(CLASSES)
    y_train_enc = le.transform(y_train)
    y_test_enc  = le.transform(y_test)
    return y_train_enc, y_test_enc, le


def train_random_forest(X_train, y_train):
    print("  Training Random Forest...")
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=None,
        min_samples_split=2,
        min_samples_leaf=1,
        class_weight="balanced",   # handles class imbalance
        random_state=42,
        n_jobs=-1,
        verbose=0
    )
    model.fit(X_train, y_train)
    return model


def train_xgboost(X_train, y_train_enc, num_classes=5):
    print("  Training XGBoost...")
    model = xgb.XGBClassifier(
        n_estimators=200,
        max_depth=6,
        learning_rate=0.1,
        subsample=0.8,
        colsample_bytree=0.8,
        use_label_encoder=False,
        eval_metric="mlogloss",
        objective="multi:softmax",
        num_class=num_classes,
        random_state=42,
        n_jobs=-1,
        verbosity=0
    )
    model.fit(X_train, y_train_enc)
    return model


def evaluate_model(name, model, X_test, y_test,
                   label_encoder=None, is_xgb=False):
    """Evaluate a model and return a metrics dict."""
    print(f"\n  — {name} —")

    if is_xgb:
        y_pred_enc = model.predict(X_test)
        y_pred = label_encoder.inverse_transform(y_pred_enc.astype(int))
    else:
        y_pred = model.predict(X_test)

    print(classification_report(
        y_test, y_pred,
        target_names=CLASSES,
        digits=4,
        zero_division=0
    ))

    metrics = {
        "name":      name,
        "precision": precision_score(y_test, y_pred,
                                     average="weighted",
                                     zero_division=0),
        "recall":    recall_score(y_test, y_pred,
                                  average="weighted",
                                  zero_division=0),
        "f1":        f1_score(y_test, y_pred,
                              average="weighted",
                              zero_division=0),
        "y_pred":    y_pred
    }

    # False positive rate (attacks classified as Normal)
    fp = ((y_pred != "Normal") & (y_test == "Normal")).sum()
    tn = ((y_pred == "Normal") & (y_test == "Normal")).sum()
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0
    metrics["fpr"] = fpr

    print(f"  Weighted F1:         {metrics['f1']:.4f}")
    print(f"  Weighted Precision:  {metrics['precision']:.4f}")
    print(f"  Weighted Recall:     {metrics['recall']:.4f}")
    print(f"  False Positive Rate: {fpr:.4f} ({fpr*100:.2f}%)")

    return metrics


def save_comparison_chart(rf_metrics, xgb_metrics):
    """Bar chart comparing RF vs XGBoost across key metrics."""
    os.makedirs(DOCS_DIR, exist_ok=True)

    metrics_names = ["Precision", "Recall (Detection Rate)", "F1-Score"]
    rf_vals  = [rf_metrics["precision"],  rf_metrics["recall"],  rf_metrics["f1"]]
    xgb_vals = [xgb_metrics["precision"], xgb_metrics["recall"], xgb_metrics["f1"]]

    x = np.arange(len(metrics_names))
    width = 0.32

    fig, ax = plt.subplots(figsize=(8, 5))
    bars1 = ax.bar(x - width/2, rf_vals,  width, label="Random Forest",
                   color="#2563EB", alpha=0.88)
    bars2 = ax.bar(x + width/2, xgb_vals, width, label="XGBoost",
                   color="#D97706", alpha=0.88)

    # Value labels on bars
    for bar in bars1 + bars2:
        h = bar.get_height()
        ax.annotate(f"{h:.3f}",
                    xy=(bar.get_x() + bar.get_width()/2, h),
                    xytext=(0, 3), textcoords="offset points",
                    ha="center", va="bottom", fontsize=9)

    # 90% target line
    ax.axhline(y=0.90, color="#059669", linestyle="--",
               linewidth=1.5, label="90% Target")

    ax.set_ylabel("Score")
    ax.set_title("Random Forest vs XGBoost — Performance Comparison",
                 fontweight="bold", pad=12)
    ax.set_xticks(x)
    ax.set_xticklabels(metrics_names)
    ax.set_ylim(0, 1.08)
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{DOCS_DIR}/classifier_comparison.png", dpi=150)
    plt.close()
    print(f"  Comparison chart saved to docs/")


def save_confusion_matrix_plot(name, y_test, y_pred, filename):
    os.makedirs(DOCS_DIR, exist_ok=True)
    cm = confusion_matrix(y_test, y_pred, labels=CLASSES)
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=CLASSES)
    fig, ax = plt.subplots(figsize=(7, 6))
    disp.plot(ax=ax, cmap="Blues", colorbar=False, xticks_rotation=30)
    ax.set_title(f"{name} — Confusion Matrix", fontweight="bold")
    plt.tight_layout()
    plt.savefig(f"{DOCS_DIR}/{filename}", dpi=150)
    plt.close()


def save_feature_importance(model, feature_names, name, filename):
    """Plot top 20 most important features."""
    os.makedirs(DOCS_DIR, exist_ok=True)
    importances = model.feature_importances_
    indices = np.argsort(importances)[::-1][:20]

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.bar(range(20), importances[indices], color="#2563EB", alpha=0.85)
    ax.set_xticks(range(20))
    ax.set_xticklabels(
        [feature_names[i] for i in indices],
        rotation=45, ha="right", fontsize=8
    )
    ax.set_title(f"{name} — Top 20 Feature Importances", fontweight="bold")
    ax.set_ylabel("Importance Score")
    plt.tight_layout()
    plt.savefig(f"{DOCS_DIR}/{filename}", dpi=150)
    plt.close()
    print(f"  Feature importance plot saved to docs/")


def run():
    print("\n" + "="*60)
    print("  Attack Classifier — Random Forest vs XGBoost")
    print("="*60)

    if not os.path.exists(f"{PROCESSED_DIR}/X_train.csv"):
        print("\n  ERROR: Processed data not found.")
        print("  Run: python src/preprocessing/preprocess.py")
        sys.exit(1)

    os.makedirs(MODELS_DIR, exist_ok=True)

    # ── Load data ──────────────────────────────────────────────
    print("\n[1/5] Loading data...")
    X_train, X_test, y_train, y_test = load_data()
    print(f"  Train: {X_train.shape} | Test: {X_test.shape}")

    print("\n  Label distribution (train):")
    print(y_train.value_counts().to_string())

    # Encode labels for XGBoost
    y_train_enc, y_test_enc, label_encoder = encode_labels(y_train, y_test)

    # ── Train ──────────────────────────────────────────────────
    print("\n[2/5] Training models...")
    rf_model  = train_random_forest(X_train, y_train)
    xgb_model = train_xgboost(X_train, y_train_enc)

    # ── Evaluate ───────────────────────────────────────────────
    print("\n[3/5] Evaluating models...")
    rf_metrics  = evaluate_model("Random Forest", rf_model, X_test, y_test)
    xgb_metrics = evaluate_model("XGBoost", xgb_model, X_test, y_test,
                                 label_encoder=label_encoder, is_xgb=True)

    # ── Choose best model ──────────────────────────────────────
    print("\n[4/5] Selecting best model...")
    if xgb_metrics["f1"] >= rf_metrics["f1"]:
        best_name   = "XGBoost"
        best_model  = xgb_model
        best_is_xgb = True
        best_pred   = xgb_metrics["y_pred"]
    else:
        best_name   = "Random Forest"
        best_model  = rf_model
        best_is_xgb = False
        best_pred   = rf_metrics["y_pred"]

    print(f"\n  ✓ Best model: {best_name}")
    print(f"    F1:        {max(rf_metrics['f1'], xgb_metrics['f1']):.4f}")

    # ── Save plots and models ──────────────────────────────────
    print("\n[5/5] Saving models and plots...")

    save_comparison_chart(rf_metrics, xgb_metrics)
    save_confusion_matrix_plot(
        "Random Forest", y_test, rf_metrics["y_pred"],
        "rf_confusion_matrix.png"
    )
    save_confusion_matrix_plot(
        "XGBoost", y_test, xgb_metrics["y_pred"],
        "xgb_confusion_matrix.png"
    )
    save_feature_importance(
        rf_model, list(X_train.columns),
        "Random Forest", "rf_feature_importance.png"
    )

    # Save both models
    joblib.dump(rf_model,  f"{MODELS_DIR}/random_forest.pkl")
    joblib.dump(xgb_model, f"{MODELS_DIR}/xgboost.pkl")
    joblib.dump(label_encoder, f"{MODELS_DIR}/label_encoder_classifier.pkl")

    # Save the best model separately — this is what the triage pipeline uses
    joblib.dump(best_model, f"{MODELS_DIR}/best_classifier.pkl")
    with open(f"{MODELS_DIR}/best_classifier_name.txt", "w") as f:
        f.write(best_name)

    # Save predictions for triage pipeline
    pd.DataFrame({
        "predicted_category": best_pred,
        "true_category":      y_test.values
    }).to_csv(f"{PROCESSED_DIR}/classifier_results.csv", index=False)

    print("\n" + "="*60)
    print(f"  Classification training complete!")
    print(f"  Best model: {best_name}")
    print("="*60)
    print("\n  Next step:")
    print("  Run: python src/triage/triage_engine.py")


if __name__ == "__main__":
    run()
