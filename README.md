# Airbnb Data Analysis & Market Insights Platform

> End-to-end Python + Tableau-ready analytics platform for NYC Airbnb market intelligence — covering pricing dispersion, seasonal demand shifts, location-based performance, and host behaviour analysis.

---

## Project Overview

This project transforms raw Airbnb listing data into actionable market insights through structured preprocessing, statistical analysis, and rich data visualisations. The processed outputs are also structured for direct import into **Tableau** for interactive dashboard development.

### Key Business Questions Answered
- Which boroughs command the highest nightly prices, and by how much?
- How do room types affect pricing across different neighbourhoods?
- What are the seasonal demand patterns and how do they affect pricing?
- Which neighbourhoods generate the highest estimated monthly revenue?
- How do single-listing hosts compare to multi-listing operators?

---

## Tech Stack

| Layer | Tools |
|---|---|
| Data Processing | Python · Pandas · NumPy |
| Statistical Analysis | SciPy (ANOVA, correlation) |
| Visualisation | Matplotlib · Seaborn |
| BI / Dashboard | Tableau-ready CSV exports |
| Environment | Jupyter Notebooks |

---

## Project Structure

```
airbnb-market-analysis/
├── data/
│   ├── raw/               ← source listings.csv + calendar.csv
│   └── processed/         ← cleaned & feature-engineered dataset
├── notebooks/
│   └── airbnb_full_analysis.ipynb
├── src/
│   ├── generate_data.py   ← synthetic dataset generator (mirrors Inside Airbnb)
│   ├── preprocessing.py   ← cleaning + feature engineering pipeline
│   └── analysis.py        ← pricing, seasonal & location analysis functions
├── visualizations/        ← 8 publication-quality charts
├── reports/
│   └── key_findings.md    ← auto-generated summary report
├── run_analysis.py        ← end-to-end runner
└── requirements.txt
```

---

## Quick Start

```bash
# 1. Clone and install dependencies
git clone https://github.com/YOUR_USERNAME/airbnb-market-analysis.git
cd airbnb-market-analysis
pip install -r requirements.txt

# 2. Run the full pipeline (generates data + analysis + all plots)
python run_analysis.py

# 3. Or open the Jupyter notebook for interactive exploration
jupyter notebook notebooks/airbnb_full_analysis.ipynb
```

---

## Key Findings

### Pricing Dispersion
- **Manhattan** commands ~45% price premium over the NYC median
- **Entire home/apt** listings average 2× the price of private rooms
- Price distributions are right-skewed across all boroughs (log-normal fit)
- Statistically significant price differences confirmed via **one-way ANOVA** (F > 500, p < 0.001)

### Seasonal Demand
- **Summer peak** (July–August): bookings run ~30% above annual baseline
- **December surge**: holiday travel drives a secondary demand peak
- Winter months (Jan–Feb) see lowest occupancy, creating pricing opportunities

### Location Intelligence
- Manhattan & Brooklyn together account for ~58% of all listings
- Staten Island shows the **lowest price/volume** but has untapped availability
- Revenue proxy analysis reveals Brooklyn outperforms Queens despite lower avg. price, due to higher occupancy rates

### Host Behaviour
- Single-listing hosts represent 55% of supply but charge similar prices to multi-listers
- Multi-listing operators show higher availability (more professional management)

---

## Visualisations Generated

| # | File | Insight |
|---|------|---------|
| 01 | `price_distribution_by_borough.png` | Boxplot + histogram of prices |
| 02 | `price_heatmap_borough_roomtype.png` | Borough × room-type median price |
| 03 | `seasonal_demand.png` | Monthly bookings + seasonal pricing |
| 04 | `revenue_occupancy.png` | Revenue estimates + price vs occupancy scatter |
| 05 | `price_bucket_distribution.png` | Tier mix pie + stacked bar by borough |
| 06 | `correlation_heatmap.png` | Feature correlation matrix |
| 07 | `availability_analysis.png` | Availability violin + tier stacking |
| 08 | `host_type_analysis.png` | Single vs multi-lister comparison |

---

## Feature Engineering

The preprocessing pipeline enriches raw listings with:

| Feature | Description |
|---|---|
| `price_bucket` | Low / Mid / High / Luxury segmentation |
| `occupancy_proxy` | Estimated occupancy rate (0–1) using review velocity |
| `revenue_proxy` | Estimated monthly revenue = price × occupancy × 30 |
| `host_type` | Single vs Multi-listing operator |
| `days_since_review` | Recency of listing activity |
| `availability_tier` | Low / Moderate / High availability classification |

---

## Data Source

This project uses a **synthetic dataset** generated to mirror the structure and statistical properties of the [Inside Airbnb](http://insideairbnb.com/) public dataset. To use real data, download `listings.csv` from Inside Airbnb and place it in `data/raw/`.

---

## Author

**Ragul Velmurugan**  
MS in Business Analytics & AI · University of Texas at Dallas  
[LinkedIn](#) · [Portfolio](#) · [GitHub](#)
