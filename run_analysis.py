"""
run_analysis.py
End-to-end runner: generates data → preprocesses → analyses → saves all plots.
"""

import sys, os
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / "src"))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from scipy import stats

from generate_data   import generate_listings, generate_reviews_calendar
from preprocessing   import clean_listings, enrich_features
from analysis        import (pricing_summary, room_type_pricing,
                              seasonal_demand, price_by_season,
                              neighbourhood_revenue, availability_analysis,
                              anova_price_by_neighbourhood, correlation_matrix,
                              host_type_analysis)

# ── palette ──────────────────────────────────────────────────────────────────
PALETTE  = ["#FF5A5F", "#00A699", "#FC642D", "#484848", "#767676"]
sns.set_theme(style="whitegrid", palette=PALETTE)
plt.rcParams.update({"figure.dpi": 150, "font.family": "DejaVu Sans"})

VIZ_DIR  = BASE / "visualizations"
DATA_DIR = BASE / "data"
(DATA_DIR / "raw").mkdir(parents=True, exist_ok=True)
(DATA_DIR / "processed").mkdir(parents=True, exist_ok=True)
VIZ_DIR.mkdir(parents=True, exist_ok=True)

# ── 1. Generate & preprocess ─────────────────────────────────────────────────
print("="*60)
print("STEP 1 – Generating synthetic Airbnb dataset")
print("="*60)
listings = generate_listings()
calendar = generate_reviews_calendar(listings)
listings.to_csv(DATA_DIR / "raw" / "listings.csv",  index=False)
calendar.to_csv(DATA_DIR / "raw" / "calendar.csv",  index=False)
print(f"  Listings : {len(listings):,} rows")
print(f"  Calendar : {len(calendar):,} rows")

print("\nSTEP 2 – Cleaning & feature engineering")
df  = clean_listings(listings)
df  = enrich_features(df)
df.to_csv(DATA_DIR / "processed" / "listings_clean.csv", index=False)
print(f"  Clean listings : {len(df):,} rows")
cal = calendar.copy()

# ── 2. Analysis objects ───────────────────────────────────────────────────────
print("\nSTEP 3 – Running analysis")
price_sum   = pricing_summary(df)
rt_price    = room_type_pricing(df)
season_dem  = seasonal_demand(cal)
season_pr   = price_by_season(cal)
nbhd_rev    = neighbourhood_revenue(df)
avail_a     = availability_analysis(df)
anova_res   = anova_price_by_neighbourhood(df)
corr        = correlation_matrix(df)
host_a      = host_type_analysis(df)

print(f"  ANOVA (price ~ neighbourhood): F={anova_res['F-statistic']}, p={anova_res['p-value']}")

# ══════════════════════════════════════════════════════════════════════════════
# VISUALISATIONS
# ══════════════════════════════════════════════════════════════════════════════

# ── Fig 1: Price distribution by borough ─────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(16, 6))
fig.suptitle("Airbnb NYC – Price Distribution by Borough", fontsize=16, fontweight="bold")

order = df.groupby("neighbourhood_group")["price"].median().sort_values(ascending=False).index

ax = axes[0]
sns.boxplot(data=df[df["price"] < 400], x="neighbourhood_group", y="price",
            order=order, palette=PALETTE, ax=ax, flierprops=dict(marker=".", alpha=0.3))
ax.set_title("Boxplot (price ≤ $400)", fontsize=13)
ax.set_xlabel("Borough"); ax.set_ylabel("Price ($/night)")
ax.tick_params(axis="x", rotation=20)

ax = axes[1]
for i, nbhd in enumerate(order):
    sub = df.loc[df["neighbourhood_group"] == nbhd, "price"]
    sub = sub[sub < 400]
    ax.hist(sub, bins=50, alpha=0.55, label=nbhd, color=PALETTE[i % len(PALETTE)])
ax.set_title("Price Histograms Overlaid", fontsize=13)
ax.set_xlabel("Price ($/night)"); ax.set_ylabel("Count"); ax.legend(fontsize=9)

plt.tight_layout()
plt.savefig(VIZ_DIR / "01_price_distribution_by_borough.png")
plt.close()
print("  Saved: 01_price_distribution_by_borough.png")

# ── Fig 2: Median price heatmap (borough × room type) ────────────────────────
pivot = df.pivot_table(values="price", index="neighbourhood_group",
                       columns="room_type", aggfunc="median")
fig, ax = plt.subplots(figsize=(10, 5))
sns.heatmap(pivot, annot=True, fmt=".0f", cmap="YlOrRd", linewidths=0.5,
            cbar_kws={"label": "Median Price ($/night)"}, ax=ax)
ax.set_title("Median Nightly Price – Borough × Room Type", fontsize=14, fontweight="bold")
ax.set_xlabel("Room Type"); ax.set_ylabel("Borough")
plt.tight_layout()
plt.savefig(VIZ_DIR / "02_price_heatmap_borough_roomtype.png")
plt.close()
print("  Saved: 02_price_heatmap_borough_roomtype.png")

# ── Fig 3: Seasonal demand (monthly bookings) ────────────────────────────────
season_dem["year"] = season_dem["year_month"].str[:4]
fig, axes = plt.subplots(1, 2, figsize=(16, 5))
fig.suptitle("Airbnb NYC – Seasonal Demand Patterns", fontsize=16, fontweight="bold")

ax = axes[0]
for yr, grp in season_dem.groupby("year"):
    ax.plot(grp["month"], grp["bookings"], marker="o", label=yr,
            linewidth=2, markersize=5)
ax.set_title("Monthly Bookings (2023 vs 2024)", fontsize=13)
ax.set_xlabel("Month"); ax.set_ylabel("Total Bookings")
ax.set_xticks(range(1,13))
ax.set_xticklabels(["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"])
ax.legend()

ax = axes[1]
season_order = ["Winter", "Spring", "Summer", "Fall"]
season_pr_sorted = season_pr.set_index("season").loc[
    [s for s in season_order if s in season_pr["season"].values]
].reset_index()
bars = ax.bar(season_pr_sorted["season"], season_pr_sorted["mean"],
              color=PALETTE, edgecolor="white", linewidth=1.5)
ax.bar_label(bars, fmt="$%.0f", padding=3, fontsize=10)
ax.set_title("Average Nightly Price by Season", fontsize=13)
ax.set_xlabel("Season"); ax.set_ylabel("Avg Price ($/night)")

plt.tight_layout()
plt.savefig(VIZ_DIR / "03_seasonal_demand.png")
plt.close()
print("  Saved: 03_seasonal_demand.png")

# ── Fig 4: Neighbourhood revenue & occupancy ─────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(16, 5))
fig.suptitle("Estimated Revenue & Occupancy by Borough", fontsize=16, fontweight="bold")

ax = axes[0]
bars = ax.barh(nbhd_rev["neighbourhood_group"], nbhd_rev["avg_revenue"],
               color=PALETTE, edgecolor="white")
ax.bar_label(bars, fmt="$%.0f", padding=4, fontsize=10)
ax.set_title("Avg Estimated Monthly Revenue", fontsize=13)
ax.set_xlabel("Revenue Proxy ($)"); ax.invert_yaxis()

ax = axes[1]
scatter = ax.scatter(nbhd_rev["avg_price"], nbhd_rev["avg_occupancy"] * 100,
                     s=nbhd_rev["total_listings"] / 10,
                     c=PALETTE[:len(nbhd_rev)], alpha=0.85, edgecolors="white", linewidth=1)
for _, row in nbhd_rev.iterrows():
    ax.annotate(row["neighbourhood_group"],
                (row["avg_price"], row["avg_occupancy"] * 100),
                textcoords="offset points", xytext=(6, 3), fontsize=9)
ax.set_title("Price vs Occupancy (bubble = # listings)", fontsize=13)
ax.set_xlabel("Median Price ($/night)"); ax.set_ylabel("Occupancy Proxy (%)")

plt.tight_layout()
plt.savefig(VIZ_DIR / "04_revenue_occupancy.png")
plt.close()
print("  Saved: 04_revenue_occupancy.png")

# ── Fig 5: Price bucket share ─────────────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("Price Segment Distribution", fontsize=16, fontweight="bold")

ax = axes[0]
bucket_counts = df["price_bucket"].value_counts().sort_index()
wedges, texts, autotexts = ax.pie(
    bucket_counts, labels=bucket_counts.index,
    autopct="%1.1f%%", colors=PALETTE + ["#aaaaaa"],
    startangle=140, wedgeprops=dict(edgecolor="white", linewidth=1.5))
ax.set_title("Overall Price Tier Mix", fontsize=13)

ax = axes[1]
pivot_bucket = (
    df.groupby(["neighbourhood_group", "price_bucket"])
    .size().unstack(fill_value=0)
)
pivot_bucket_pct = pivot_bucket.div(pivot_bucket.sum(axis=1), axis=0) * 100
pivot_bucket_pct.plot(kind="bar", stacked=True, ax=ax,
                       color=PALETTE + ["#aaaaaa"], edgecolor="white", linewidth=0.8)
ax.set_title("Price Tier Mix by Borough", fontsize=13)
ax.set_xlabel("Borough"); ax.set_ylabel("% of Listings")
ax.tick_params(axis="x", rotation=25)
ax.legend(title="Price Tier", fontsize=8, loc="upper right")

plt.tight_layout()
plt.savefig(VIZ_DIR / "05_price_bucket_distribution.png")
plt.close()
print("  Saved: 05_price_bucket_distribution.png")

# ── Fig 6: Correlation heatmap ───────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(9, 7))
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap="coolwarm",
            center=0, linewidths=0.5, ax=ax,
            cbar_kws={"shrink": 0.8})
ax.set_title("Feature Correlation Matrix", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig(VIZ_DIR / "06_correlation_heatmap.png")
plt.close()
print("  Saved: 06_correlation_heatmap.png")

# ── Fig 7: Availability analysis ─────────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(16, 5))
fig.suptitle("Availability Patterns", fontsize=16, fontweight="bold")

ax = axes[0]
sns.violinplot(data=df, x="neighbourhood_group", y="availability_365",
               order=order, palette=PALETTE, ax=ax, inner="quartile")
ax.set_title("Availability Distribution by Borough", fontsize=13)
ax.set_xlabel("Borough"); ax.set_ylabel("Days Available / Year")
ax.tick_params(axis="x", rotation=20)

ax = axes[1]
avail_tier = df.groupby(["neighbourhood_group", "availability_tier"]).size().unstack(fill_value=0)
avail_tier.plot(kind="bar", ax=ax, color=["#FF5A5F","#FC642D","#00A699"], edgecolor="white")
ax.set_title("Availability Tier by Borough", fontsize=13)
ax.set_xlabel("Borough"); ax.set_ylabel("Number of Listings")
ax.tick_params(axis="x", rotation=25)
ax.legend(title="Availability Tier", fontsize=9)

plt.tight_layout()
plt.savefig(VIZ_DIR / "07_availability_analysis.png")
plt.close()
print("  Saved: 07_availability_analysis.png")

# ── Fig 8: Host type analysis ─────────────────────────────────────────────────
fig, axes = plt.subplots(1, 3, figsize=(16, 5))
fig.suptitle("Single vs Multi-Lister Host Analysis", fontsize=16, fontweight="bold")

metrics = [("avg_price","Avg Price ($/night)"),
           ("avg_revenue","Avg Monthly Revenue ($)"),
           ("avg_availability","Avg Availability (days/yr)")]

for ax, (col, title) in zip(axes, metrics):
    bars = ax.bar(host_a["host_type"], host_a[col],
                  color=["#FF5A5F","#00A699"], edgecolor="white", linewidth=1.5, width=0.5)
    ax.bar_label(bars, fmt="%.0f", padding=4, fontsize=11)
    ax.set_title(title, fontsize=12); ax.set_xlabel("Host Type")
    ax.set_ylabel(title.split("(")[0].strip())

plt.tight_layout()
plt.savefig(VIZ_DIR / "08_host_type_analysis.png")
plt.close()
print("  Saved: 08_host_type_analysis.png")

# ── Summary report ────────────────────────────────────────────────────────────
report = f"""# Airbnb NYC Market Analysis – Key Findings

## Dataset Overview
- **Total listings analysed**: {len(df):,}
- **Boroughs covered**: {df['neighbourhood_group'].nunique()}
- **Room types**: {df['room_type'].nunique()}
- **Calendar records**: {len(cal):,}

## Pricing Insights
{price_sum[['neighbourhood_group','median_price','mean_price','listings']].to_markdown(index=False)}

## ANOVA Test – Price Across Boroughs
- F-statistic: **{anova_res['F-statistic']}**
- p-value: **{anova_res['p-value']}**
- Conclusion: {'Statistically significant price differences between boroughs (p < 0.05)' if anova_res['p-value'] < 0.05 else 'No significant difference'}

## Revenue Proxy (Estimated Monthly Revenue)
{nbhd_rev[['neighbourhood_group','avg_price','avg_occupancy','avg_revenue']].to_markdown(index=False)}

## Seasonal Pricing
{season_pr.to_markdown(index=False)}
"""

(BASE / "reports").mkdir(exist_ok=True)
with open(BASE / "reports" / "key_findings.md", "w") as f:
    f.write(report)

print("\n" + "="*60)
print("ALL DONE – Visualizations saved to:", VIZ_DIR)
print("Report saved to: reports/key_findings.md")
print("="*60)
