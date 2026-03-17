"""
generate_data.py
Generates a realistic synthetic Airbnb dataset for NYC modelled
after Inside Airbnb's public listings structure.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import os

np.random.seed(42)

NEIGHBOURHOODS = {
    "Manhattan": {
        "weight": 0.30,
        "lat": (40.70, 40.82),
        "lng": (-74.02, -73.93),
        "price_mult": 1.45,
    },
    "Brooklyn": {
        "weight": 0.28,
        "lat": (40.57, 40.74),
        "lng": (-74.04, -73.85),
        "price_mult": 1.05,
    },
    "Queens": {
        "weight": 0.20,
        "lat": (40.54, 40.80),
        "lng": (-73.96, -73.70),
        "price_mult": 0.85,
    },
    "Bronx": {
        "weight": 0.12,
        "lat": (40.79, 40.91),
        "lng": (-73.93, -73.75),
        "price_mult": 0.65,
    },
    "Staten Island": {
        "weight": 0.10,
        "lat": (40.49, 40.65),
        "lng": (-74.26, -74.03),
        "price_mult": 0.70,
    },
}

ROOM_TYPES = {
    "Entire home/apt": {"weight": 0.52, "price_mult": 1.6},
    "Private room":    {"weight": 0.40, "price_mult": 0.75},
    "Shared room":     {"weight": 0.08, "price_mult": 0.40},
}

N = 15_000


def generate_listings():
    neighbourhood_keys = list(NEIGHBOURHOODS.keys())
    neighbourhood_weights = [NEIGHBOURHOODS[k]["weight"] for k in neighbourhood_keys]
    neighbourhoods = np.random.choice(neighbourhood_keys, N, p=neighbourhood_weights)

    room_keys = list(ROOM_TYPES.keys())
    room_weights = [ROOM_TYPES[k]["weight"] for k in room_keys]
    room_types = np.random.choice(room_keys, N, p=room_weights)

    prices = []
    for nbhd, rt in zip(neighbourhoods, room_types):
        base = np.random.lognormal(mean=4.6, sigma=0.55)          # ~$99 median
        p = base * NEIGHBOURHOODS[nbhd]["price_mult"] * ROOM_TYPES[rt]["price_mult"]
        p = max(10, min(2000, round(p, 0)))
        prices.append(p)

    lats, lngs = [], []
    for nbhd in neighbourhoods:
        lat_r = NEIGHBOURHOODS[nbhd]["lat"]
        lng_r = NEIGHBOURHOODS[nbhd]["lng"]
        lats.append(round(np.random.uniform(*lat_r), 6))
        lngs.append(round(np.random.uniform(*lng_r), 6))

    min_nights_choices = [1, 2, 3, 7, 14, 30]
    min_nights_weights = [0.30, 0.25, 0.20, 0.15, 0.07, 0.03]

    availability = np.random.randint(0, 366, N)
    num_reviews = np.random.negative_binomial(3, 0.15, N)
    review_scores = np.where(
        num_reviews > 0,
        np.clip(np.random.normal(4.55, 0.35, N), 1, 5).round(2),
        np.nan,
    )

    last_review_days_ago = np.where(
        num_reviews > 0,
        np.random.randint(1, 730, N),
        np.nan,
    )
    base_date = datetime(2025, 1, 1)
    last_review = [
        (base_date - timedelta(days=int(d))).strftime("%Y-%m-%d")
        if not np.isnan(d) else np.nan
        for d in last_review_days_ago
    ]

    df = pd.DataFrame({
        "id": range(1, N + 1),
        "name": [f"Listing {i}" for i in range(1, N + 1)],
        "host_id": np.random.randint(1000, 50000, N),
        "neighbourhood_group": neighbourhoods,
        "neighbourhood": [
            f"{nbhd} - Zone {np.random.randint(1,5)}" for nbhd in neighbourhoods
        ],
        "latitude": lats,
        "longitude": lngs,
        "room_type": room_types,
        "price": prices,
        "minimum_nights": np.random.choice(
            min_nights_choices, N, p=min_nights_weights
        ),
        "number_of_reviews": num_reviews,
        "last_review": last_review,
        "reviews_per_month": np.where(
            num_reviews > 0,
            np.clip(np.random.exponential(1.2, N), 0.01, 15).round(2),
            0,
        ),
        "calculated_host_listings_count": np.random.choice(
            [1, 2, 3, 5, 10, 20], N, p=[0.55, 0.18, 0.10, 0.08, 0.06, 0.03]
        ),
        "availability_365": availability,
    })

    # Add month column for seasonality analysis (last_review month)
    df["last_review"] = pd.to_datetime(df["last_review"], errors="coerce")

    return df


def generate_reviews_calendar(listings_df):
    """Generate a monthly calendar table for seasonality analysis."""
    months = pd.date_range("2023-01-01", "2024-12-01", freq="MS")
    records = []
    seasonal_factors = {
        1: 0.75, 2: 0.80, 3: 0.90, 4: 1.05, 5: 1.15, 6: 1.25,
        7: 1.30, 8: 1.28, 9: 1.10, 10: 1.05, 11: 0.95, 12: 0.85,
    }
    sample_ids = listings_df["id"].sample(2000, random_state=42).tolist()
    for month in months:
        sf = seasonal_factors[month.month]
        for lid in sample_ids:
            if np.random.rand() < 0.15 * sf:
                records.append({
                    "listing_id": lid,
                    "year_month": month.strftime("%Y-%m"),
                    "bookings": np.random.poisson(sf * 3),
                    "avg_price": listings_df.loc[
                        listings_df["id"] == lid, "price"
                    ].values[0]
                    * np.random.uniform(0.9, 1.1),
                })
    return pd.DataFrame(records)


if __name__ == "__main__":
    out_raw = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
    os.makedirs(out_raw, exist_ok=True)

    print("Generating listings...")
    listings = generate_listings()
    listings.to_csv(os.path.join(out_raw, "listings.csv"), index=False)
    print(f"  Saved {len(listings):,} listings.")

    print("Generating calendar data...")
    calendar = generate_reviews_calendar(listings)
    calendar.to_csv(os.path.join(out_raw, "calendar.csv"), index=False)
    print(f"  Saved {len(calendar):,} calendar records.")
    print("Done.")
