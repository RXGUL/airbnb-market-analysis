"""
main.py
-------
End-to-end pipeline for the Airbnb Market Insights Platform.
Run this script to reproduce all analysis, figures, and Tableau-ready exports.

Usage
-----
    python main.py            # uses synthetic data (no internet needed)
    python main.py --real     # downloads Inside Airbnb NYC data
"""

import argparse
import os
import sys

# Allow imports from src/ when running from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from data_loader    import get_data
from preprocessing  import preprocess
from analysis       import (pricing_summary, price_tier_distribution,
                             pricing_dispersion, seasonal_demand,
                             monthly_review_trend, neighbourhood_comparison,
                             top_neighbourhoods_by_revenue,
                             price_anova_by_room, price_kruskal_by_neighbourhood,
                             correlation_matrix)
from visualizations import (plot_price_distribution, plot_price_by_neighbourhood,
                             plot_room_type_share, plot_price_dispersion_heatmap,
                             plot_seasonal_demand, plot_monthly_trend,
                             plot_availability_vs_price, plot_correlation_heatmap,
                             plot_price_tier_distribution,
                             plot_top_revenue_neighbourhoods)

TABLEAU_DIR = os.path.join(os.path.dirname(__file__), "outputs", "tableau_ready")


def export_tableau(df, pricing_sum, nbhd_comp, seasonal_df):
    """Export analysis-ready CSVs for Tableau dashboards."""
    os.makedirs(TABLEAU_DIR, exist_ok=True)

    df.to_csv(os.path.join(TABLEAU_DIR, "listings_clean.csv"), index=False)
    pricing_sum.to_csv(os.path.join(TABLEAU_DIR, "pricing_summary.csv"), index=False)
    nbhd_comp.to_csv(os.path.join(TABLEAU_DIR, "neighbourhood_comparison.csv"), index=False)
    if not seasonal_df.empty:
        seasonal_df.to_csv(os.path.join(TABLEAU_DIR, "seasonal_demand.csv"), index=False)
    print(f"[export] Tableau-ready CSVs saved → {TABLEAU_DIR}/")


def print_section(title: str):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


def run(use_synthetic: bool = True):
    # ── 1. Data ────────────────────────────────────────────────────────────────
    print_section("STEP 1: Data Ingestion")
    df_raw = get_data(use_synthetic=use_synthetic)

    # ── 2. Preprocessing ───────────────────────────────────────────────────────
    print_section("STEP 2: Preprocessing & Feature Engineering")
    df = preprocess(df_raw, save=True)
    print(f"\nSample of clean data:\n{df.head(3).to_string()}\n")

    # ── 3. Analysis ────────────────────────────────────────────────────────────
    print_section("STEP 3: Analysis")

    pricing_sum = pricing_summary(df)
    print("\n[Pricing Summary - Top 10 rows]\n", pricing_sum.head(10).to_string())

    dispersion = pricing_dispersion(df)
    print("\n[Pricing Dispersion]\n", dispersion.to_string())

    seasonal_df  = seasonal_demand(df)
    monthly_df   = monthly_review_trend(df)
    nbhd_comp    = neighbourhood_comparison(df)
    top_rev      = top_neighbourhoods_by_revenue(df)
    tier_df      = price_tier_distribution(df)
    corr_df      = correlation_matrix(df)

    print("\n[Neighbourhood Comparison]\n", nbhd_comp.to_string())

    anova   = price_anova_by_room(df)
    kruskal = price_kruskal_by_neighbourhood(df)
    print(f"\n[Statistical Test] {anova}")
    print(f"[Statistical Test] {kruskal}")

    # ── 4. Visualizations ──────────────────────────────────────────────────────
    print_section("STEP 4: Generating Visualizations")
    plot_price_distribution(df)
    plot_price_by_neighbourhood(df)
    plot_room_type_share(df)
    plot_price_dispersion_heatmap(pricing_sum)
    plot_seasonal_demand(seasonal_df)
    plot_monthly_trend(monthly_df)
    plot_availability_vs_price(df)
    plot_correlation_heatmap(corr_df)
    plot_price_tier_distribution(tier_df)
    plot_top_revenue_neighbourhoods(top_rev)
    print("\n[viz] All 10 figures saved to outputs/figures/")

    # ── 5. Export for Tableau ──────────────────────────────────────────────────
    print_section("STEP 5: Exporting Tableau-Ready Data")
    export_tableau(df, pricing_sum, nbhd_comp, seasonal_df)

    print_section("PIPELINE COMPLETE ✓")
    print("  Figures   →  outputs/figures/")
    print("  Tableau   →  outputs/tableau_ready/")
    print("  Clean CSV →  data/processed/listings_clean.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Airbnb Market Analysis Pipeline")
    parser.add_argument("--real", action="store_true",
                        help="Download real Inside Airbnb data instead of using synthetic")
    args = parser.parse_args()
    run(use_synthetic=not args.real)
