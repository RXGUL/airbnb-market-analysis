# Airbnb Data Analysis & Market Insights Platform

> End-to-end Python + Tableau-ready analytics platform for NYC Airbnb market intelligence — covering pricing dispersion, seasonal demand shifts, location-based performance, and host behaviour analysis.

---

## Project Overview

This project explores how pricing, demand, and availability vary across Airbnb listings. The goal was to simulate a realistic analytics workflow — starting from raw data, cleaning it, building features, and extracting insights that could support pricing or investment decisions.

## Problem Statement
Airbnb listings vary widely in price, location, and availability.  
The challenge is to identify:
- What factors influence pricing the most
- How demand changes over time
- Which listings perform consistently well

---

## Approach

The analysis was built step-by-step rather than jumping directly to results:

1. **Data Preparation**
   - Cleaned inconsistent and missing values
   - Aligned listing data with calendar availability

2. **Feature Engineering**
   - Created location-based and seasonal indicators
   - Derived pricing and demand-related metrics

3. **Exploratory Analysis**
   - Compared price distributions across locations
   - Analysed availability patterns over time

4. **Visualisation**
   - Built charts to highlight trends rather than just display data

---

## Key Insights

- Listings in high-demand areas showed noticeably higher pricing consistency  
- Seasonal effects were visible, with certain periods showing clear price spikes  
- Listings with strong review activity tended to maintain stable occupancy patterns  
- Location plays a larger role in pricing than most other individual features

## Challenges

- Handling missing and inconsistent pricing values across datasets  
- Matching calendar data with listing-level information  
- Avoiding misleading trends caused by sparse data in some locations  
- Balancing clean visuals with meaningful interpretation  
  

## Project Structure

```
airbnb-market-analysis/
│
├── data/
│ ├── raw/
│ └── processed/
│
├── notebooks/
│ └── airbnb_full_analysis.ipynb
│
├── src/
│ ├── generate_data.py
│ ├── preprocessing.py
│ └── analysis.py
│
├── visualizations/
├── reports/
│ └── key_findings.md
│
├── run_analysis.py
└── requirements.txt
```

---

## How to Run

Run the full workflow locally:

```bash
git clone https://github.com/RXGUL/airbnb-market-analysis.git
cd airbnb-market-analysis

pip install -r requirements.txt
python run_analysis.py

---

## Key Findings

### Pricing Patterns
- Manhattan listings are clearly more expensive than the rest of NYC  
- Entire homes cost significantly more than private rooms  
- Prices are unevenly distributed, with a few high-end listings pushing the average up  

### Seasonal Trends
- Demand increases during summer (July–August)  
- December shows another spike due to holiday travel  
- Early-year months have lower occupancy, which could be used for pricing adjustments  

### Location Insights
- Most listings are concentrated in Manhattan and Brooklyn  
- Brooklyn performs well due to higher occupancy, even with slightly lower prices  
- Some areas like Staten Island show low activity but potential for growth  

### Host Behaviour
- Most hosts have only one listing  
- Multi-listing hosts tend to manage availability more actively  
- Pricing differences between single and multi-hosts are not very large  

---

## Visualisations

The project includes visualisations covering:
- Price distribution across boroughs  
- Seasonal demand trends  
- Revenue vs occupancy relationships  
- Host behaviour comparison  
- Feature correlation analysis  

---

## Feature Engineering

To improve analysis, a few additional features were created:
- Price categories (Low to Luxury)
- Estimated occupancy using review activity
- Revenue approximation based on price and availability
- Host type classification (single vs multiple listings)
---

## Data Source

This project uses a synthetic dataset designed to reflect Airbnb listing patterns.  
Real data can be used by replacing the input file with the Inside Airbnb dataset.

---

## Author

**Ragul Velmurugan**  
MS in Business Analytics & AI · University of Texas at Dallas  
[LinkedIn](#) · [Portfolio](#) · [GitHub](#)
