"""
preprocessing.py
Handles all data-cleaning, type-casting, feature engineering,
and variable enrichment for the Airbnb listings dataset.
"""

import pandas as pd
import numpy as np
from pathlib import Path


def load_raw(path):
    df = pd.read_csv(path, parse_dates=["last_review"])
    return df


def clean_listings(df):
    df = df.drop_duplicates(subset="id").copy()
    p99 = df["price"].quantile(0.99)
    df = df[(df["price"] > 0) & (df["price"] <= p99)].copy()
    df["reviews_per_month"] = df["reviews_per_month"].fillna(0)
    df["last_review"] = df["last_review"].fillna(pd.NaT)
    for col in ["room_type", "neighbourhood_group", "neighbourhood"]:
        df[col] = df[col].str.strip().str.title()
    return df.reset_index(drop=True)


def enrich_features(df):
    bins   = [0, 60, 120, 250, np.inf]
    labels = ["Low (<$60)", "Mid ($60-$120)", "High ($120-$250)", "Luxury (>$250)"]
    df["price_bucket"] = pd.cut(df["price"], bins=bins, labels=labels)

    df["occupancy_proxy"] = (df["reviews_per_month"] / 0.5).clip(0, 1)
    df["host_type"] = np.where(df["calculated_host_listings_count"] == 1, "Single", "Multi")

    ref_date = pd.Timestamp("2025-01-01")
    df["days_since_review"] = (ref_date - df["last_review"]).dt.days.fillna(999)

    df["revenue_proxy"] = (df["price"] * df["occupancy_proxy"] * 30).round(2)

    avail_bins   = [-1, 90, 270, 365]
    avail_labels = ["Low Avail.", "Moderate Avail.", "High Avail."]
    df["availability_tier"] = pd.cut(df["availability_365"], bins=avail_bins, labels=avail_labels)

    return df


def preprocess_pipeline(raw_path, processed_dir):
    from pathlib import Path
    processed_dir = Path(processed_dir)
    processed_dir.mkdir(parents=True, exist_ok=True)

    df = load_raw(raw_path)
    print(f"[preprocess] Loaded {len(df):,} raw rows.")
    df = clean_listings(df)
    print(f"[preprocess] After cleaning: {len(df):,} rows.")
    df = enrich_features(df)
    print(f"[preprocess] Feature engineering complete.")

    out_path = processed_dir / "listings_clean.csv"
    df.to_csv(out_path, index=False)
    print(f"[preprocess] Saved to {out_path}")
    return df


if __name__ == "__main__":
    base = Path(__file__).resolve().parent.parent
    preprocess_pipeline(
        raw_path=base / "data" / "raw" / "listings.csv",
        processed_dir=base / "data" / "processed",
    )
