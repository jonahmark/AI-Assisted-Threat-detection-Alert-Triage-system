"""
Isolation Forest — Anomaly Detection Training
==============================================
Trains an Isolation Forest on NORMAL traffic only (unsupervised).
At inference time, it scores every flow — anomalous flows get
a negative score and are flagged for the classifier.

Run from project root:
    python src/detection/train_isolation_forest.py
"""

import os
import sys
import numpy as np
import pandas as pd
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import IsolationForest
from sklearn.metrics import (
    classification_report, confusion_matrix,
    roc_auc_score, ConfusionMatrixDisplay
)

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

PROCESSED_DIR = "data/processed"
MODELS_DIR    = "models"
DOCS_DIR      = "docs"


def load_data():
    print("  Loading processed data...")
    X_train = pd.read_csv(f"{PROCESSED_DIR}/X_train.csv")
    X_test  = pd.read_csv(f"{PROCESSED_DIR}/X_test.csv")
    y_train = pd.read_csv(f"{PROCESSED_DIR}/y_train_bin.csv").squeeze()
    y_test  = pd.read_csv(f"{PROCESSED_DIR}/y_test_bin.csv").squeeze()
    y_train_cat = pd.read_csv(f"{PROCESSED_DIR}/y_train_cat.csv").squeeze()
    return X_train, X_test, y_train, y_test, y_train_cat


def train_model(X_train: pd.DataFrame,
                y_train_cat: pd.Series,
                contamination: float = 0.1) -> IsolationForest:
    """
    Train Isolation Forest on NORMAL traffic only.
    contamination = estimated fraction of anomalies in the full dataset.
    """
    print(f"  Training on normal traffic only...")
    X_normal = X_train[y_train_cat == "Normal"]
    print(f"  Normal samples used for training: {len(X_normal):,}")

    model = IsolationForest(
        n_estimators=200,
        contamination=contamination,
        max_samples="auto",
        random_state=42,
        n_jobs=-1,          # use all CPU cores
        verbose=0
    )
    model.fit(X_normal)
    return model


def evaluate_model(model: IsolationForest,
                   X_test: pd.DataFrame,
                   y_test: pd.Series):
    """
    Evaluate the model on the full test set.
    Isolation Forest returns: +1 = normal, -1 = anomaly.
    We convert to: 0 = normal, 1 = attack.
    """
    print("  Evaluating model...")

    # Raw predictions: +1 normal, -1 anomaly
    raw_preds = model.predict(X_test)

    # Convert: -1 → 1 (attack), +1 → 0 (normal)
    y_pred = (raw_preds == -1).astype(int)

    # Anomaly scores (lower = more anomalous)
    scores = model.decision_function(X_test)

    # Metrics
    print("\n  Classification Report:")
    print(classification_report(
        y_test, y_pred,
        target_names=["Normal", "Attack"],
        digits=4
    ))

    # ROC-AUC using anomaly scores (inverted — lower score = more anomalous)
    try:
        auc = roc_auc_score(y_test, -scores)
        print(f"  ROC-AUC Score: {auc:.4f}")
    except Exception:
        print("  ROC-AUC: could not compute")

    # False positive rate
    tn = ((y_pred == 0) & (y_test == 0)).sum()
    fp = ((y_pred == 1) & (y_test == 0)).sum()
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0
    print(f"  False Positive Rate: {fpr:.4f} ({fpr*100:.2f}%)")

    return y_pred, scores


def save_confusion_matrix(y_test, y_pred):
    """Save confusion matrix plot to docs/."""
    os.makedirs(DOCS_DIR, exist_ok=True)
    cm = confusion_matrix(y_test, y_pred)
    disp = ConfusionMatrixDisplay(
        confusion_matrix=cm,
        display_labels=["Normal", "Attack"]
    )
    fig, ax = plt.subplots(figsize=(6, 5))
    disp.plot(ax=ax, cmap="Blues", colorbar=False)
    ax.set_title("Isolation Forest — Confusion Matrix", fontweight="bold")
    plt.tight_layout()
    plt.savefig(f"{DOCS_DIR}/isolation_forest_confusion_matrix.png", dpi=150)
    plt.close()
    print(f"  Confusion matrix saved to docs/")


def save_score_distribution(y_test, scores):
    """Save anomaly score distribution plot."""
    os.makedirs(DOCS_DIR, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(scores[y_test == 0], bins=50, alpha=0.6,
            color="#3B82F6", label="Normal")
    ax.hist(scores[y_test == 1], bins=50, alpha=0.6,
            color="#EF4444", label="Attack")
    ax.axvline(x=0, color="black", linestyle="--",
               linewidth=1.5, label="Decision Boundary")
    ax.set_xlabel("Anomaly Score (lower = more anomalous)")
    ax.set_ylabel("Count")
    ax.set_title("Isolation Forest — Anomaly Score Distribution",
                 fontweight="bold")
    ax.legend()
    plt.tight_layout()
    plt.savefig(f"{DOCS_DIR}/isolation_forest_score_dist.png", dpi=150)
    plt.close()
    print(f"  Score distribution plot saved to docs/")


def run():
    print("\n" + "="*60)
    print("  Isolation Forest — Anomaly Detection Training")
    print("="*60)

    if not os.path.exists(f"{PROCESSED_DIR}/X_train.csv"):
        print("\n  ERROR: Processed data not found.")
        print("  Run preprocessing first:")
        print("  python src/preprocessing/preprocess.py")
        sys.exit(1)

    os.makedirs(MODELS_DIR, exist_ok=True)

    # Load data
    print("\n[1/4] Loading data...")
    X_train, X_test, y_train, y_test, y_train_cat = load_data()
    print(f"  Train: {X_train.shape} | Test: {X_test.shape}")

    # Train
    print("\n[2/4] Training Isolation Forest...")
    model = train_model(X_train, y_train_cat, contamination=0.1)

    # Evaluate
    print("\n[3/4] Evaluating...")
    y_pred, scores = evaluate_model(model, X_test, y_test)

    # Save plots
    print("\n[4/4] Saving model and plots...")
    save_confusion_matrix(y_test, y_pred)
    save_score_distribution(y_test, scores)

    # Save model
    model_path = f"{MODELS_DIR}/isolation_forest.pkl"
    joblib.dump(model, model_path)
    print(f"  Model saved to: {model_path}")

    # Save test predictions for triage pipeline
    results = pd.DataFrame({
        "anomaly_score": scores,
        "is_anomaly":    (y_pred == 1),
        "true_label":    y_test.values
    })
    results.to_csv(f"{PROCESSED_DIR}/isolation_forest_results.csv",
                   index=False)

    print("\n" + "="*60)
    print("  Isolation Forest training complete!")
    print("="*60)
    print("\n  Next step:")
    print("  Run: python src/classification/train_classifier.py")


if __name__ == "__main__":
    run()
