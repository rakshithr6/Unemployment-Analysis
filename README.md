# Unemployment Analysis with Python

**CodeAlpha Internship — Task 2**

An end-to-end data analysis project that explores unemployment trends across Indian states and union territories using the CMIE dataset (May 2019 – June 2020). The analysis investigates the impact of COVID-19 on employment, identifies seasonal patterns, and presents policy-relevant insights.

---

## Dataset

| Field | Details |
|---|---|
| **Source** | Centre for Monitoring Indian Economy (CMIE) via Kaggle |
| **File** | `Unemployment in India.csv` |
| **Coverage** | 28 States / UTs, May 2019 – June 2020 |
| **Granularity** | Monthly, split by Rural / Urban |
| **Records** | 740 rows after cleaning |

**Columns:**

| Column | Description |
|---|---|
| `Region` | State or Union Territory name |
| `Date` | End-of-month date |
| `Frequency` | Measurement frequency (Monthly) |
| `Estimated Unemployment Rate (%)` | % of labour force unemployed |
| `Estimated Employed` | Total number of employed persons |
| `Estimated Labour Participation Rate (%)` | % of working-age population active in labour force |
| `Area` | Rural or Urban |

---

## Project Structure

```
task2/
├── Unemployment in India.csv     # Raw dataset
├── unemployment_analysis.py      # Main analysis script
├── outputs/                      # Generated plots (auto-created)
│   ├── 01_national_trend.png
│   ├── 02_rural_vs_urban.png
│   ├── 03_covid_impact_bar.png
│   ├── 04_state_heatmap.png
│   ├── 05_top_states_covid.png
│   ├── 06_seasonal_pattern.png
│   ├── 07_labour_participation.png
│   ├── 08_correlation_matrix.png
│   ├── 09_distribution_boxplot.png
│   └── 10_state_change_comparison.png
└── README.md
```

---

## Setup & Usage

### Prerequisites

```bash
pip install pandas numpy matplotlib seaborn
```

### Run

```bash
python unemployment_analysis.py
```

All 10 visualisation plots are saved to the `outputs/` directory. Summary statistics are printed to the console.

---

## Analysis Workflow

1. **Data Loading & Cleaning** — Parse dates, strip whitespace, coerce numerics, drop blank rows, engineer `Year`, `Month`, `Period`, and `Covid_Period` features.
2. **Exploratory Data Analysis** — Descriptive statistics, null-value audit, distribution checks.
3. **Trend Analysis** — National monthly trend with 3-month moving average.
4. **Rural vs Urban Comparison** — Separate time series for both area types.
5. **COVID-19 Impact** — Period-based aggregation (Pre-COVID / Lockdown / Post-Lockdown) with bar chart and box-plot distributions.
6. **State-Level Heatmap** — Visual matrix of all states across all months.
7. **Most Impacted States** — Top 12 states ranked by lockdown-period unemployment.
8. **Seasonal Patterns** — Month-wise baseline using pre-COVID data only.
9. **Labour Participation Rate** — How willingness to work shifted across the lockdown.
10. **Correlation Analysis** — Relationships between unemployment rate, labour participation rate, and employment count.
11. **State Resilience** — States ranked by absolute change (Pre-COVID → Lockdown).

---

## Key Findings

### COVID-19 Impact
- The national average unemployment rate **more than tripled** during the lockdown (April–May 2020) compared to the pre-COVID baseline.
- India's nationwide lockdown began **March 25, 2020**; the sharpest spike appears in **April–May 2020** data.
- By June 2020, rates began recovering but remained elevated above pre-COVID levels.

### Hardest-Hit States
- **Puducherry, Jharkhand, Tamil Nadu, Bihar** recorded unemployment rates exceeding **50%** during the lockdown months.
- States with large informal labour sectors and migrant populations were disproportionately affected.

### Rural vs Urban
- Urban unemployment consistently exceeded rural unemployment throughout the dataset.
- During the lockdown, the urban–rural gap widened sharply as urban service-sector jobs were decimated while rural agricultural activity provided a buffer.

### Seasonal Patterns (Pre-COVID Baseline)
- December and January show slightly higher baseline unemployment, consistent with post-harvest seasonal cycles in agrarian economies.
- Mid-year months (June–August) show lower unemployment, coinciding with the Kharif cropping season.

### Labour Participation Rate
- Labour Participation Rate (LPR) dropped dramatically during the lockdown, indicating that many workers exited the labour force entirely rather than remaining unemployed.
- A drop in LPR alongside a rise in unemployment signals a **discouraged-worker effect**.

### Correlation Insights
- `Unemployment Rate` and `Labour Participation Rate` show a **negative correlation**: as unemployment rises, overall participation falls.
- `Employed` count and LPR are **positively correlated**, as expected.

---

## Policy Implications

| Observation | Policy Suggestion |
|---|---|
| Urban spike during lockdowns | Stronger urban social-safety nets and digital job portals for quick re-employment |
| Rural buffers the shock | Expand MGNREGA (rural employment guarantee) capacity before crises |
| Discouraged-worker effect | Targeted skill-training programmes to bring exited workers back into the labour force |
| State-level disparities | Fiscal transfers and relief packages calibrated by state-level impact severity |
| Seasonal vulnerability | Counter-seasonal employment programs especially in harvest off-seasons |

---

## Visualisations

| # | Plot | Description |
|---|---|---|
| 01 | National Trend | Monthly avg. unemployment with 3-month moving average and lockdown band |
| 02 | Rural vs Urban | Dual time series separating rural and urban unemployment |
| 03 | COVID Impact Bar | Average unemployment across three COVID periods |
| 04 | State Heatmap | Full state × month heatmap of unemployment rates |
| 05 | Top States (COVID) | Top 12 worst-hit states during lockdown |
| 06 | Seasonal Pattern | Month-wise pattern derived from pre-COVID baseline |
| 07 | Labour Participation | Rural vs Urban LPR over time |
| 08 | Correlation Matrix | Heatmap of correlations between key indicators |
| 09 | Distribution Boxplot | Statistical spread of unemployment by COVID period |
| 10 | State Change | Most and least impacted states (pre-COVID → lockdown delta) |

---

## Data Source

- **CMIE (Centre for Monitoring Indian Economy)** — primary data collector for high-frequency Indian labour market estimates.
- Dataset originally shared on [Kaggle](https://www.kaggle.com/datasets/gokulrajkmv/unemployment-in-india).

---

*CodeAlpha Data Science Internship | Task 2*
