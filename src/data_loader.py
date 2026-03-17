"""
data_loader.py
--------------
Downloads and loads Inside Airbnb NYC listings data.
Source: http://insideairbnb.com/get-the-data/
"""

import os
import requests
import pandas as pd
import numpy as np

# Public Inside Airbnb NYC dataset URL (stable mirror)
AIRBNB_URL = (
    "https://raw.githubusercontent.com/datasciencedojo/datasets/master/"
    "AirBnB_NYC_2019.csv"
)
RAW_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "raw", "listings.csv")


def download_data(url: str = AIRBNB_URL, dest: str = RAW_PATH, force: bool = False) -> str:
    """
    Download the Airbnb listings CSV to dest path.

    Parameters
    ----------
    url   : Source URL for the dataset
    dest  : Local file path to save the CSV
    force : Re-download even if the file already exists

    Returns
    -------
    str : Path to the saved file
    """
    os.makedirs(os.path.dirname(dest), exist_ok=True)

    if os.path.exists(dest) and not force:
        print(f"[INFO] Dataset already exists at {dest}. Skipping download.")
        return dest

    print(f"[INFO] Downloading Airbnb dataset from:\n  {url}")
    response = requests.get(url, timeout=60)
    response.raise_for_status()

    with open(dest, "wb") as f:
        f.write(response.content)

    size_kb = os.path.getsize(dest) / 1024
    print(f"[INFO] Download complete. File size: {size_kb:.1f} KB  →  {dest}")
    return dest


def load_raw(path: str = RAW_PATH) -> pd.DataFrame:
    """
    Load the raw CSV into a DataFrame.

    Returns
    -------
    pd.DataFrame : Raw listings data
    """
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Raw data not found at {path}.\n"
            "Run download_data() first, or place the CSV manually."
        )

    df = pd.read_csv(path, low_memory=False)
    print(f"[INFO] Loaded {len(df):,} rows × {df.shape[1]} columns")
    return df


def generate_synthetic_data(n_rows: int = 20_000, seed: int = 42) -> pd.DataFrame:
    """
    Generate a realistic synthetic Airbnb-style dataset as a fallback
    when the network is unavailable.

    Returns
    -------
    pd.DataFrame : Synthetic listings data
    """
    rng = np.random.default_rng(seed)

    neighbourhoods = {
        "Manhattan":      {"base_price": 180, "price_std": 80,  "weight": 0.30},
        "Brooklyn":       {"base_price": 120, "price_std": 55,  "weight": 0.25},
        "Queens":         {"base_price":  80, "price_std": 35,  "weight": 0.20},
        "Bronx":          {"base_price":  60, "price_std": 25,  "weight": 0.10},
        "Staten Island":  {"base_price":  70, "price_std": 30,  "weight": 0.05},
        "Williamsburg":   {"base_price": 140, "price_std": 60,  "weight": 0.05},
        "Astoria":        {"base_price":  90, "price_std": 40,  "weight": 0.05},
    }
    room_types = ["Entire home/apt", "Private room", "Shared room", "Hotel room"]
    room_weights = [0.52, 0.40, 0.05, 0.03]

    nbhd_names   = list(neighbourhoods.keys())
    nbhd_weights = [v["weight"] for v in neighbourhoods.values()]

    neighbourhood  = rng.choice(nbhd_names, size=n_rows, p=nbhd_weights)
    room_type      = rng.choice(room_types, size=n_rows, p=room_weights)

    # Pricing model: neighbourhood base + room type multiplier + noise
    room_mult = {"Entire home/apt": 1.0, "Private room": 0.55,
                 "Shared room": 0.30, "Hotel room": 1.20}

    prices = np.array([
        max(10, neighbourhoods[n]["base_price"] * room_mult[r]
            + rng.normal(0, neighbourhoods[n]["price_std"] * 0.4))
        for n, r in zip(neighbourhood, room_type)
    ]).round(0)

    # Reviews / availability
    number_of_reviews = rng.integers(0, 400, size=n_rows)
    availability_365  = rng.integers(0, 365, size=n_rows)
    minimum_nights    = rng.choice([1, 2, 3, 7, 14, 30], size=n_rows,
                                   p=[0.35, 0.20, 0.15, 0.15, 0.10, 0.05])
    reviews_per_month = np.where(
        number_of_reviews > 0,
        (number_of_reviews / rng.uniform(3, 36, size=n_rows)).round(2),
        0.0
    )

    # Coordinates (NYC bounding box)
    latitude  = rng.uniform(40.477, 40.917, size=n_rows).round(6)
    longitude = rng.uniform(-74.259, -73.700, size=n_rows).round(6)

    # Last review dates  (spread across 2015–2024)
    start_ts = pd.Timestamp("2015-01-01").value // 10**9
    end_ts   = pd.Timestamp("2024-12-31").value // 10**9
    last_review_ts = rng.integers(start_ts, end_ts, size=n_rows)
    last_review    = pd.to_datetime(last_review_ts, unit="s").strftime("%Y-%m-%d")

    df = pd.DataFrame({
        "id":                  np.arange(1, n_rows + 1),
        "name":                [f"Listing_{i}" for i in range(n_rows)],
        "host_id":             rng.integers(1000, 50000, size=n_rows),
        "neighbourhood_group": neighbourhood,
        "neighbourhood":       neighbourhood,      # simplified
        "latitude":            latitude,
        "longitude":           longitude,
        "room_type":           room_type,
        "price":               prices,
        "minimum_nights":      minimum_nights,
        "number_of_reviews":   number_of_reviews,
        "last_review":         last_review,
        "reviews_per_month":   reviews_per_month,
        "calculated_host_listings_count": rng.integers(1, 20, size=n_rows),
        "availability_365":    availability_365,
    })

    print(f"[INFO] Generated synthetic dataset: {len(df):,} rows × {df.shape[1]} columns")
    return df


def get_data(use_synthetic: bool = False) -> pd.DataFrame:
    """
    Convenience wrapper: try to load cached → download → fallback to synthetic.

    Parameters
    ----------
    use_synthetic : Force synthetic generation (offline mode)

    Returns
    -------
    pd.DataFrame
    """
    if use_synthetic:
        return generate_synthetic_data()

    if os.path.exists(RAW_PATH):
        return load_raw(RAW_PATH)

    try:
        download_data()
        return load_raw(RAW_PATH)
    except Exception as e:
        print(f"[WARN] Download failed ({e}). Falling back to synthetic data.")
        return generate_synthetic_data()
