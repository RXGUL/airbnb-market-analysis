"""
analysis.py  –  Core analytical functions for Airbnb market insights.
"""

import pandas as pd
import numpy as np
from scipy import stats


# ── Pricing dispersion ───────────────────────────────────────────────────────

def pricing_summary(df):
    """Return per-neighbourhood pricing statistics."""
    return (
        df.groupby("neighbourhood_group")["price"]
        .agg(
            listings="count",
            mean_price="mean",
            median_price="median",
            std_price="std",
            p25=lambda x: x.quantile(0.25),
            p75=lambda x: x.quantile(0.75),
        )
        .round(2)
        .reset_index()
        .sort_values("median_price", ascending=False)
    )


def room_type_pricing(df):
    return (
        df.groupby(["neighbourhood_group", "room_type"])["price"]
        .agg(["count", "mean", "median"])
        .round(2)
        .reset_index()
    )


# ── Seasonal demand ──────────────────────────────────────────────────────────

def seasonal_demand(calendar_df):
    """Aggregate bookings by month across the calendar table."""
    cal = calendar_df.copy()
    cal["month"] = pd.to_datetime(cal["year_month"]).dt.month
    cal["month_name"] = pd.to_datetime(cal["year_month"]).dt.strftime("%b")
    return (
        cal.groupby(["year_month", "month", "month_name"])["bookings"]
        .sum()
        .reset_index()
        .sort_values("year_month")
    )


def price_by_season(calendar_df):
    cal = calendar_df.copy()
    cal["month"] = pd.to_datetime(cal["year_month"]).dt.month

    def season(m):
        if m in [12, 1, 2]: return "Winter"
        if m in [3, 4, 5]:  return "Spring"
        if m in [6, 7, 8]:  return "Summer"
        return "Fall"

    cal["season"] = cal["month"].map(season)
    return (
        cal.groupby("season")["avg_price"]
        .agg(["mean", "median", "count"])
        .round(2)
        .reset_index()
    )


# ── Location-based analysis ──────────────────────────────────────────────────

def neighbourhood_revenue(df):
    """Estimated revenue per neighbourhood."""
    return (
        df.groupby("neighbourhood_group")
        .agg(
            avg_revenue=("revenue_proxy", "mean"),
            total_listings=("id", "count"),
            avg_price=("price", "median"),
            avg_occupancy=("occupancy_proxy", "mean"),
        )
        .round(2)
        .reset_index()
        .sort_values("avg_revenue", ascending=False)
    )


def availability_analysis(df):
    return (
        df.groupby(["neighbourhood_group", "room_type"])["availability_365"]
        .agg(["mean", "median"])
        .round(1)
        .reset_index()
    )


# ── Statistical tests ────────────────────────────────────────────────────────

def anova_price_by_neighbourhood(df):
    """One-way ANOVA: is price significantly different across neighbourhoods?"""
    groups = [grp["price"].values for _, grp in df.groupby("neighbourhood_group")]
    f_stat, p_value = stats.f_oneway(*groups)
    return {"F-statistic": round(f_stat, 4), "p-value": round(p_value, 6)}


def correlation_matrix(df, cols=None):
    if cols is None:
        cols = ["price", "minimum_nights", "number_of_reviews",
                "reviews_per_month", "availability_365", "revenue_proxy"]
    return df[cols].corr().round(3)


# ── Host analysis ────────────────────────────────────────────────────────────

def host_type_analysis(df):
    return (
        df.groupby("host_type")
        .agg(
            listings=("id", "count"),
            avg_price=("price", "mean"),
            avg_revenue=("revenue_proxy", "mean"),
            avg_availability=("availability_365", "mean"),
        )
        .round(2)
        .reset_index()
    )
