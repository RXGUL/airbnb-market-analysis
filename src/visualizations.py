"""
visualizations.py
-----------------
Publication-quality matplotlib / seaborn charts for the Airbnb Market Insights Platform.
All functions save figures to outputs/figures/ and return the Figure object.
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import pandas as pd
import numpy as np

FIGURES_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs", "figures")
os.makedirs(FIGURES_DIR, exist_ok=True)

# ── Style ──────────────────────────────────────────────────────────────────────
PALETTE    = "Set2"
BG_COLOR   = "#F8F9FA"
ACCENT     = "#E84393"
TEXT_COLOR = "#2D3142"

sns.set_theme(style="whitegrid", palette=PALETTE, font="DejaVu Sans")
plt.rcParams.update({
    "figure.facecolor":  BG_COLOR,
    "axes.facecolor":    BG_COLOR,
    "axes.edgecolor":    "#CCCCCC",
    "axes.titlesize":    14,
    "axes.titleweight":  "bold",
    "axes.labelsize":    11,
    "xtick.labelsize":   9,
    "ytick.labelsize":   9,
    "legend.fontsize":   9,
    "figure.dpi":        150,
    "text.color":        TEXT_COLOR,
    "axes.labelcolor":   TEXT_COLOR,
    "xtick.color":       TEXT_COLOR,
    "ytick.color":       TEXT_COLOR,
})


def _save(fig, name: str) -> str:
    path = os.path.join(FIGURES_DIR, name)
    fig.savefig(path, bbox_inches="tight", dpi=150)
    print(f"  [fig] Saved → {path}")
    return path


# ── 1. Price distribution ──────────────────────────────────────────────────────
def plot_price_distribution(df: pd.DataFrame) -> plt.Figure:
    """Histogram + KDE of listing prices, clipped at 99th percentile."""
    fig, ax = plt.subplots(figsize=(10, 5))
    cap = df["price"].quantile(0.99)
    data = df.loc[df["price"] <= cap, "price"]
    sns.histplot(data, bins=60, kde=True, color=ACCENT, alpha=0.7, ax=ax)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.set_title("Listing Price Distribution (capped at 99th percentile)")
    ax.set_xlabel("Price per Night (USD)")
    ax.set_ylabel("Number of Listings")
    ax.axvline(data.median(), color="#333", ls="--", lw=1.5,
               label=f"Median: ${data.median():.0f}")
    ax.legend()
    plt.tight_layout()
    _save(fig, "01_price_distribution.png")
    return fig


# ── 2. Median price by neighbourhood ──────────────────────────────────────────
def plot_price_by_neighbourhood(df: pd.DataFrame) -> plt.Figure:
    """Horizontal bar chart: median price per neighbourhood × room type."""
    pivot = (df.groupby(["neighbourhood_group", "room_type"])["price"]
               .median().unstack("room_type").round(0))

    fig, ax = plt.subplots(figsize=(11, 6))
    pivot.plot(kind="barh", ax=ax, colormap=PALETTE, edgecolor="white", linewidth=0.5)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.set_title("Median Price by Neighbourhood & Room Type")
    ax.set_xlabel("Median Price per Night (USD)")
    ax.set_ylabel("Neighbourhood")
    ax.legend(title="Room Type", bbox_to_anchor=(1.01, 1), loc="upper left")
    plt.tight_layout()
    _save(fig, "02_price_by_neighbourhood.png")
    return fig


# ── 3. Room type share ─────────────────────────────────────────────────────────
def plot_room_type_share(df: pd.DataFrame) -> plt.Figure:
    """Stacked bar: room type distribution per neighbourhood (%)."""
    room_pct = (df.groupby(["neighbourhood_group", "room_type"])
                  .size().unstack("room_type").fillna(0))
    room_pct = room_pct.div(room_pct.sum(axis=1), axis=0) * 100

    fig, ax = plt.subplots(figsize=(10, 6))
    room_pct.plot(kind="bar", stacked=True, ax=ax,
                  colormap=PALETTE, edgecolor="white", linewidth=0.4)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0f}%"))
    ax.set_title("Room Type Distribution by Neighbourhood")
    ax.set_xlabel("Neighbourhood")
    ax.set_ylabel("Share of Listings (%)")
    ax.legend(title="Room Type", bbox_to_anchor=(1.01, 1), loc="upper left")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    _save(fig, "03_room_type_share.png")
    return fig


# ── 4. Price dispersion heatmap ────────────────────────────────────────────────
def plot_price_dispersion_heatmap(pricing_summary_df: pd.DataFrame) -> plt.Figure:
    """Heatmap of median prices across neighbourhood × room type."""
    pivot = pricing_summary_df.pivot_table(
        index="neighbourhood_group", columns="room_type", values="median"
    )
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.heatmap(pivot, annot=True, fmt=".0f", cmap="YlOrRd",
                linewidths=0.5, ax=ax, cbar_kws={"label": "Median Price (USD)"})
    ax.set_title("Median Price Heatmap: Neighbourhood × Room Type")
    ax.set_xlabel("Room Type")
    ax.set_ylabel("Neighbourhood")
    plt.tight_layout()
    _save(fig, "04_price_dispersion_heatmap.png")
    return fig


# ── 5. Seasonal demand ─────────────────────────────────────────────────────────
def plot_seasonal_demand(seasonal_df: pd.DataFrame) -> plt.Figure:
    """Line chart: average reviews per month by season across years."""
    if seasonal_df.empty:
        print("  [skip] seasonal_df is empty")
        return None

    season_order = ["Spring", "Summer", "Fall", "Winter"]
    present_seasons = [s for s in season_order if s in seasonal_df["season"].unique()]

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Left: reviews per month by season
    sns.barplot(
        data=seasonal_df,
        x="season", y="avg_reviews_per_month",
        order=present_seasons,
        palette=PALETTE, ax=axes[0],
    )
    axes[0].set_title("Avg Reviews/Month by Season (Demand Proxy)")
    axes[0].set_xlabel("Season")
    axes[0].set_ylabel("Avg Reviews per Month")

    # Right: availability by season
    sns.barplot(
        data=seasonal_df,
        x="season", y="median_availability",
        order=present_seasons,
        palette="muted", ax=axes[1],
    )
    axes[1].set_title("Median Availability (Days/Year) by Season")
    axes[1].set_xlabel("Season")
    axes[1].set_ylabel("Availability (days)")

    plt.tight_layout()
    _save(fig, "05_seasonal_demand.png")
    return fig


# ── 6. Monthly review trend ────────────────────────────────────────────────────
def plot_monthly_trend(monthly_df: pd.DataFrame) -> plt.Figure:
    """Area chart of total reviews per month over time."""
    if monthly_df.empty:
        return None

    fig, ax = plt.subplots(figsize=(13, 5))
    ax.fill_between(monthly_df["month"], monthly_df["total_reviews"],
                    alpha=0.35, color=ACCENT)
    ax.plot(monthly_df["month"], monthly_df["total_reviews"],
            color=ACCENT, lw=2)
    ax.set_title("Monthly Review Volume Over Time (Demand Indicator)")
    ax.set_xlabel("Month")
    ax.set_ylabel("Total Reviews")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    plt.xticks(rotation=30)
    plt.tight_layout()
    _save(fig, "06_monthly_review_trend.png")
    return fig


# ── 7. Availability vs price scatter ──────────────────────────────────────────
def plot_availability_vs_price(df: pd.DataFrame) -> plt.Figure:
    """Scatter: availability 365 vs price, coloured by neighbourhood."""
    sample = df.sample(min(3000, len(df)), random_state=42)
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.scatterplot(
        data=sample,
        x="availability_365", y="price",
        hue="neighbourhood_group", alpha=0.55, s=18,
        palette=PALETTE, ax=ax,
    )
    cap = df["price"].quantile(0.98)
    ax.set_ylim(0, cap)
    ax.set_title("Listing Availability vs Price per Night")
    ax.set_xlabel("Availability (days per year)")
    ax.set_ylabel("Price per Night (USD)")
    ax.legend(title="Neighbourhood", bbox_to_anchor=(1.01, 1), loc="upper left",
              markerscale=1.5)
    plt.tight_layout()
    _save(fig, "07_availability_vs_price.png")
    return fig


# ── 8. Correlation heatmap ─────────────────────────────────────────────────────
def plot_correlation_heatmap(corr_df: pd.DataFrame) -> plt.Figure:
    """Heatmap of correlation matrix."""
    fig, ax = plt.subplots(figsize=(8, 6))
    mask = np.triu(np.ones_like(corr_df, dtype=bool))
    sns.heatmap(corr_df, mask=mask, annot=True, fmt=".2f",
                cmap="coolwarm", center=0, linewidths=0.5,
                ax=ax, cbar_kws={"shrink": 0.8})
    ax.set_title("Feature Correlation Matrix")
    plt.tight_layout()
    _save(fig, "08_correlation_heatmap.png")
    return fig


# ── 9. Price tier distribution ─────────────────────────────────────────────────
def plot_price_tier_distribution(tier_df: pd.DataFrame) -> plt.Figure:
    """Grouped bar chart of price tier distribution per neighbourhood."""
    fig, ax = plt.subplots(figsize=(12, 6))
    sns.barplot(
        data=tier_df,
        x="neighbourhood_group", y="pct", hue="price_tier",
        palette="tab10", ax=ax,
    )
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0f}%"))
    ax.set_title("Price Tier Distribution by Neighbourhood")
    ax.set_xlabel("Neighbourhood")
    ax.set_ylabel("Share of Listings (%)")
    ax.legend(title="Price Tier", bbox_to_anchor=(1.01, 1), loc="upper left")
    plt.xticks(rotation=25, ha="right")
    plt.tight_layout()
    _save(fig, "09_price_tier_distribution.png")
    return fig


# ── 10. Top neighbourhoods by revenue proxy ────────────────────────────────────
def plot_top_revenue_neighbourhoods(rev_df: pd.DataFrame) -> plt.Figure:
    """Horizontal bar: top N neighbourhoods by median revenue proxy."""
    if rev_df.empty:
        return None
    fig, ax = plt.subplots(figsize=(9, 5))
    colors = sns.color_palette(PALETTE, len(rev_df))
    bars = ax.barh(rev_df["neighbourhood"], rev_df["median_revenue"],
                   color=colors, edgecolor="white")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.set_title("Top Neighbourhoods by Median Monthly Revenue Proxy")
    ax.set_xlabel("Median Monthly Revenue (USD)")
    for bar, val in zip(bars, rev_df["median_revenue"]):
        ax.text(bar.get_width() + 5, bar.get_y() + bar.get_height() / 2,
                f"${val:,.0f}", va="center", fontsize=8)
    plt.tight_layout()
    _save(fig, "10_top_revenue_neighbourhoods.png")
    return fig
