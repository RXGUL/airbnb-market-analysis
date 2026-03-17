# Airbnb NYC Market Analysis – Key Findings

## Dataset Overview
- **Total listings analysed**: 14,851
- **Boroughs covered**: 5
- **Room types**: 3
- **Calendar records**: 7,499

## Pricing Insights
| neighbourhood_group   |   median_price |   mean_price |   listings |
|:----------------------|---------------:|-------------:|-----------:|
| Manhattan             |          152   |       180.83 |       4451 |
| Brooklyn              |          111   |       136.82 |       4219 |
| Queens                |           91   |       112.48 |       2910 |
| Staten Island         |           70.5 |        89.67 |       1468 |
| Bronx                 |           67   |        84.13 |       1803 |

## ANOVA Test – Price Across Boroughs
- F-statistic: **533.9624**
- p-value: **0.0**
- Conclusion: Statistically significant price differences between boroughs (p < 0.05)

## Revenue Proxy (Estimated Monthly Revenue)
| neighbourhood_group   |   avg_price |   avg_occupancy |   avg_revenue |
|:----------------------|------------:|----------------:|--------------:|
| Manhattan             |       152   |            0.82 |       4464.52 |
| Brooklyn              |       111   |            0.81 |       3316.63 |
| Queens                |        91   |            0.81 |       2782.6  |
| Staten Island         |        70.5 |            0.82 |       2198.3  |
| Bronx                 |        67   |            0.82 |       2070.97 |

## Seasonal Pricing
| season   |   mean |   median |   count |
|:---------|-------:|---------:|--------:|
| Fall     | 136.94 |   104.31 |    1894 |
| Spring   | 137.18 |   105.34 |    1876 |
| Summer   | 137.46 |   105.31 |    2304 |
| Winter   | 143.97 |   110.83 |    1425 |
