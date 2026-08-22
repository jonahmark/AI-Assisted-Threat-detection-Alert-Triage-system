"""
NSL-KDD Preprocessing Pipeline
================================
Loads raw NSL-KDD data, cleans it, engineers features,
and saves train/test splits ready for model training.

Run from project root:
    python src/preprocessing/preprocess.py
"""

import os
import sys
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
import joblib

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from src.preprocessing.config import (
    NSL_KDD_COLUMNS, ATTACK_CATEGORY_MAP,
    SEVERITY_MAP, CATEGORICAL_COLS, NUMERIC_COLS
)

# ── Paths ──────────────────────────────────────────────────────
RAW_DIR       = "data/raw"
PROCESSED_DIR = "data/processed"
MODELS_DIR    = "models"

TRAIN_FILE    = os.path.join(RAW_DIR, "KDDTrain+.txt")
TEST_FILE     = os.path.join(RAW_DIR, "KDDTest+.txt")


def load_raw_data(filepath: str) -> pd.DataFrame:
    """Load raw NSL-KDD .txt file into a DataFrame."""
    print(f"  Loading: {filepath}")
    df = pd.read_csv(filepath, header=None, names=NSL_KDD_COLUMNS)
    print(f"  Shape: {df.shape} | Columns: {df.shape[1]}")
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Remove duplicates, drop difficulty column, fix types."""
    print("  Cleaning data...")

    # Drop the difficulty score — not a feature
    df = df.drop(columns=["difficulty"])

    # Drop exact duplicates
    before = len(df)
    df = df.drop_duplicates()
    after = len(df)
    print(f"  Removed {before - after} duplicate rows")

    # Ensure numeric columns are actually numeric
    for col in NUMERIC_COLS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Fill any NaN values introduced by coerce
    df[NUMERIC_COLS] = df[NUMERIC_COLS].fillna(0)

    return df


def map_labels(df: pd.DataFrame) -> pd.DataFrame:
    """
    Map raw attack labels → attack categories → severity levels.
    Adds two new columns: 'attack_category' and 'severity'.
    """
    print("  Mapping attack labels...")

    # Map raw label → category (DoS, Probe, R2L, U2R, Normal)
    df["attack_category"] = df["label"].str.lower().map(ATTACK_CATEGORY_MAP)

    # Handle any unknown labels — treat as Normal
    unknown = df["attack_category"].isna().sum()
    if unknown > 0:
        print(f"  Warning: {unknown} unknown labels — mapping to Normal")
        df["attack_category"] = df["attack_category"].fillna("Normal")

    # Map category → severity
    df["severity"] = df["attack_category"].map(SEVERITY_MAP)

    # Binary label: 0 = Normal, 1 = Attack
    df["is_attack"] = (df["attack_category"] != "Normal").astype(int)

    # Print distribution
    print("\n  Attack category distribution:")
    print(df["attack_category"].value_counts().to_string())
    print("\n  Severity distribution:")
    print(df["severity"].value_counts().to_string())

    return df


def encode_categoricals(df: pd.DataFrame,
                         encoders: dict = None,
                         fit: bool = True) -> tuple[pd.DataFrame, dict]:
    """
    Label-encode categorical columns: protocol_type, service, flag.
    If fit=True: fit new encoders and return them.
    If fit=False: use provided encoders (for test set).
    """
    print("  Encoding categorical features...")

    if encoders is None:
        encoders = {}

    for col in CATEGORICAL_COLS:
        if fit:
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col].astype(str))
            encoders[col] = le
        else:
            le = encoders[col]
            # Handle unseen categories gracefully
            known = set(le.classes_)
            df[col] = df[col].astype(str).apply(
                lambda x: x if x in known else le.classes_[0]
            )
            df[col] = le.transform(df[col])

    return df, encoders


def scale_features(X_train: pd.DataFrame,
                   X_test: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, StandardScaler]:
    """Fit StandardScaler on training data and apply to both splits."""
    print("  Scaling features...")
    scaler = StandardScaler()
    X_train_scaled = pd.DataFrame(
        scaler.fit_transform(X_train),
        columns=X_train.columns
    )
    X_test_scaled = pd.DataFrame(
        scaler.transform(X_test),
        columns=X_test.columns
    )
    return X_train_scaled, X_test_scaled, scaler


def get_feature_columns(df: pd.DataFrame) -> list:
    """Return the feature columns (all except label/metadata columns)."""
    exclude = ["label", "attack_category", "severity", "is_attack"]
    return [c for c in df.columns if c not in exclude]


def run_pipeline():
    """Full preprocessing pipeline."""
    print("\n" + "="*60)
    print("  AI-SOC TRIAGE — Preprocessing Pipeline")
    print("="*60)

    # ── Check files exist ──────────────────────────────────────
    if not os.path.exists(TRAIN_FILE):
        print(f"\n  ERROR: Training file not found at {TRAIN_FILE}")
        print("  Please download NSL-KDD from:")
        print("  https://www.unb.ca/cic/datasets/nsl.html")
        print("  and place KDDTrain+.txt and KDDTest+.txt in data/raw/")
        sys.exit(1)

    os.makedirs(PROCESSED_DIR, exist_ok=True)
    os.makedirs(MODELS_DIR, exist_ok=True)

    # ── Step 1: Load ───────────────────────────────────────────
    print("\n[1/6] Loading raw data...")
    df_train = load_raw_data(TRAIN_FILE)
    df_test  = load_raw_data(TEST_FILE)

    # ── Step 2: Clean ──────────────────────────────────────────
    print("\n[2/6] Cleaning data...")
    df_train = clean_data(df_train)
    df_test  = clean_data(df_test)

    # ── Step 3: Map labels ─────────────────────────────────────
    print("\n[3/6] Mapping labels...")
    df_train = map_labels(df_train)
    df_test  = map_labels(df_test)

    # ── Step 4: Encode categoricals ────────────────────────────
    print("\n[4/6] Encoding categorical features...")
    df_train, encoders = encode_categoricals(df_train, fit=True)
    df_test,  _        = encode_categoricals(df_test, encoders=encoders, fit=False)

    # ── Step 5: Split features and labels ──────────────────────
    print("\n[5/6] Splitting features and labels...")
    feature_cols = get_feature_columns(df_train)

    X_train = df_train[feature_cols]
    X_test  = df_test[feature_cols]

    # Multi-class labels (for attack type classification)
    y_train_cat = df_train["attack_category"]
    y_test_cat  = df_test["attack_category"]

    # Binary labels (for anomaly detection evaluation)
    y_train_bin = df_train["is_attack"]
    y_test_bin  = df_test["is_attack"]

    print(f"  Training features: {X_train.shape}")
    print(f"  Test features:     {X_test.shape}")
    print(f"  Feature columns:   {len(feature_cols)}")

    # ── Step 6: Scale ──────────────────────────────────────────
    print("\n[6/6] Scaling features...")
    X_train_scaled, X_test_scaled, scaler = scale_features(X_train, X_test)

    # ── Save everything ────────────────────────────────────────
    print("\n  Saving processed data...")

    # Save DataFrames
    X_train_scaled.to_csv(f"{PROCESSED_DIR}/X_train.csv", index=False)
    X_test_scaled.to_csv(f"{PROCESSED_DIR}/X_test.csv",  index=False)
    y_train_cat.to_csv(f"{PROCESSED_DIR}/y_train_cat.csv", index=False, header=True)
    y_test_cat.to_csv(f"{PROCESSED_DIR}/y_test_cat.csv",   index=False, header=True)
    y_train_bin.to_csv(f"{PROCESSED_DIR}/y_train_bin.csv", index=False, header=True)
    y_test_bin.to_csv(f"{PROCESSED_DIR}/y_test_bin.csv",   index=False, header=True)

    # Save full processed DataFrames with metadata columns
    df_train.to_csv(f"{PROCESSED_DIR}/train_full.csv", index=False)
    df_test.to_csv(f"{PROCESSED_DIR}/test_full.csv",   index=False)

    # Save feature column list
    with open(f"{PROCESSED_DIR}/feature_columns.txt", "w") as f:
        f.write("\n".join(feature_cols))

    # Save encoders and scaler (needed at inference time)
    joblib.dump(encoders, f"{MODELS_DIR}/label_encoders.pkl")
    joblib.dump(scaler,   f"{MODELS_DIR}/scaler.pkl")

    print("\n" + "="*60)
    print("  Preprocessing complete!")
    print(f"  Processed files saved to: {PROCESSED_DIR}/")
    print(f"  Encoders/scaler saved to: {MODELS_DIR}/")
    print("="*60)
    print("\n  Next step:")
    print("  Run: python src/detection/train_isolation_forest.py")


if __name__ == "__main__":
    run_pipeline()
