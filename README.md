# Zippto Night Owl — Profitability & Experiment Analytics

An end-to-end data analytics project evaluating the demand, operational performance and financial sustainability of late-night grocery delivery. The project combines data cleaning, SQL analysis, customer-level A/B testing, statistical validation, business intelligence and management reporting to support data-driven business decisions.

Built for the AccioJob Data Analyst (Gen AI) Build competition.

## Project Links

- **GitHub Repository:** https://github.com/ZamilAkhtar8877/zippto-night-owl
- **Live Streamlit Dashboard:** https://zippto-night-owl-qzqta6tjbj7cckvl3duhpb.streamlit.app/
- **Final Analytics Report and CFO Memo:** https://drive.google.com/drive/folders/1Ym1K3ssqkS5Rd8EYldLVp2CNYjtiRrFr?usp=drive_link

## Business Problem

Zippto introduced its Night Owl service across Bengaluru, Mumbai, Hyderabad and Gurugram. Management needs to understand whether late-night delivery is financially sustainable and whether waiving delivery fees increases demand enough to justify the cost.

The analysis addresses three main objectives:

- Evaluate night delivery demand, customer behaviour and operational performance.
- Identify the profitability drivers and loss-making cities using order-level unit economics.
- Measure the effectiveness and financial impact of free delivery through a randomized experiment.

| Analysis scope        | Details                                        |
| --------------------- | ---------------------------------------------- |
| Dataset coverage      | 16 weeks                                       |
| Launch date           | 28 September 2026                              |
| Post-launch analysis  | 28 September – 22 November 2026 (8 weeks)      |
| Night hours           | 00:00–03:59 IST                                |
| Cities                | Bengaluru, Mumbai, Gurugram and Hyderabad      |
| Experiment            | Standard delivery fees vs. free night delivery |
| Experiment population | 42,000 customers                               |

## Executive Summary

| Key metric                                               |                   Result |
| -------------------------------------------------------- | -----------------------: |
| Raw transaction records                                  |                  340,249 |
| Cleaned transactions                                     |                  335,647 |
| Delivered orders across 16 weeks                         |                  316,981 |
| Delivered orders since launch                            |                  173,726 |
| Night orders since launch                                |                   29,343 |
| Night share of delivered orders                          |                   16.89% |
| Night customer repeat purchase rate                      |                   85.72% |
| Day contribution per order                               |                   ₹97.17 |
| Night contribution per order                             |                  -₹21.52 |
| Total night contribution loss                            |               ₹6.32 lakh |
| Free-delivery order-frequency lift                       |                  +14.85% |
| Free-delivery contribution per user (before fixed costs) | -31% relative to control |

**Main finding:** Night Owl shows strong repeat purchasing and better delivery punctuality than daytime delivery, but night-store operating costs make the service contribution-negative. Free delivery increased order frequency significantly, yet reduced contribution per customer. The initial demand advantage also declined to nearly zero by the final experiment week.

**Recommendation:** Review night operations city by city and test targeted delivery incentives rather than introducing permanent free delivery for all customers.

## Tools and Technologies

| Tool                 | Purpose                                                                 |
| -------------------- | ----------------------------------------------------------------------- |
| Python and Pandas    | Data exploration, cleaning, transformation and KPI calculation          |
| DuckDB               | Local analytical database and persistent data storage                   |
| SQL                  | Data validation, joins, modelling, unit economics and business analysis |
| SciPy                | Chi-square tests, Welch's t-tests and confidence intervals              |
| Jupyter Notebook     | Reproducible analysis, results and documented interpretations           |
| Streamlit and Plotly | Interactive business dashboard and KPI visualization                    |
| Microsoft Excel      | KPI reporting, reconciliation and business summaries                    |
| Git and GitHub       | Version control, documentation and project sharing                      |

## Data Sources

| Dataset                | Description                                                                                    |
| ---------------------- | ---------------------------------------------------------------------------------------------- |
| Orders                 | Order IDs, customer and store IDs, timestamps, status, GMV, discounts, fees and delivery times |
| Customers              | 42,000 customers, cities and signup dates                                                      |
| Stores                 | 28 stores, including 16 night-enabled stores                                                   |
| Riders                 | 240 riders and city assignments                                                                |
| Experiment assignments | Customer-level control and free-delivery group assignments                                     |
| Hourly rider costs     | Rider cost per order for all 24 hours                                                          |
| Cost sheet             | Goods margin, packaging cost and fixed night-store operating cost                              |

## Data Pipeline and Modelling

```text
Raw competition files
        |
        v
Raw / Bronze — Ingestion into DuckDB
        |
        v
Silver — Python/Pandas cleaning and standardization
        |
        v
Validation — Data quality and relationship checks
        |
        v
Gold — SQL joins, analytical views and unit economics
        |
        +--> 12 business questions
        |
        +--> Customer-level A/B testing
        |
        v
Dashboard exports and KPI reporting
        |
        v
Business dashboard, analytical report and CFO memo
```

Raw data is preserved for auditing. The Silver layer contains cleaned datasets, while Gold tables and views provide reusable business metrics. This separates data preparation from analysis and avoids recalculating the same financial logic in every report.

### Data Cleaning and Validation

- Removed exact duplicates and conflicting representations of the same order ID.
- Standardized 13 city labels into four canonical cities.
- Converted legacy UTC timestamps to IST before identifying Day and Night orders.
- Applied suitable data types to monetary, timestamp, delivery-time and Boolean columns.
- Excluded test orders while retaining cancellations and refund transactions.
- Preserved meaningful missing values for promo codes and non-delivered orders.
- Validated customer, store, rider, experiment and hourly cost relationships; all unmatched-key counts were zero.
- Linked refund transactions to their original delivered orders using the order ID suffix.

| Cleaning audit                            | Records |
| ----------------------------------------- | ------: |
| Raw records                               | 340,249 |
| Exact duplicate rows                      |   1,133 |
| Additional duplicate-ID rows              |   2,569 |
| Records after deduplication               | 336,547 |
| Test records excluded after deduplication |     900 |
| Final cleaned transactions                | 335,647 |
| Delivered orders                          | 316,981 |
| Refund transactions                       |  10,005 |
| Cancelled transactions                    |   8,661 |

The raw dataset contained 102,224 UTC-formatted records (30.04%). Timestamp normalization ensures that orders and associated costs are attributed to the correct hour in IST.

### Gold-Layer Data Model

| Table / View                  | Purpose and grain                                                                              |
| ----------------------------- | ---------------------------------------------------------------------------------------------- |
| `gold_orders`                 | One row per cleaned transaction, enriched with customer, store, experiment and time attributes |
| `gold_delivered_orders`       | One row per delivered order                                                                    |
| `gold_order_economics`        | Revenue, variable costs and contribution before fixed costs per delivered order                |
| `gold_store_night_economics`  | One row per eligible store-night, including nights without orders                              |
| `gold_order_profitability`    | Order-level allocated fixed costs and contribution                                             |
| `gold_refunds_by_order`       | Refunded GMV grouped by original order ID                                                      |
| `gold_order_analysis`         | Delivered orders enriched with refunds and profitability metrics                               |
| `gold_unit_economics_summary` | Aggregated unit economics by city and hour band                                                |

See [data exploration](notebooks/01_data_exploration.ipynb), [data modelling](sql/03_data_modelling.sql) and [unit economics](sql/04_unit_economics.sql).

## Business Metrics and Unit Economics

| Metric                          | Calculation                                                                        |
| ------------------------------- | ---------------------------------------------------------------------------------- |
| Net GMV                         | GMV − refunded GMV                                                                 |
| Net revenue                     | 22% × (GMV − discount) + delivery fee                                              |
| Variable cost                   | Hourly rider cost + ₹7 packaging cost per delivered order                          |
| Night fixed cost                | ₹2,300 per night-enabled store per night since launch                              |
| Contribution before fixed costs | Net revenue − variable costs                                                       |
| Contribution margin             | Net revenue − variable costs − applicable night fixed costs                        |
| Contribution per order          | Total contribution / delivered orders                                              |
| Average order value (AOV)       | Total GMV / delivered orders                                                       |
| On-time delivery rate           | Orders delivered within promised minutes / delivered orders                        |
| Night repeat purchase rate      | Customers with at least two night orders / customers with at least one night order |
| GMV refund rate                 | Refunded GMV / total GMV                                                           |

Net GMV and net revenue are separate metrics. Contribution follows the supplied cost and revenue model; it is not a measure of company-wide net profit.

Fixed operating costs apply to every eligible store-night since launch, including nights without orders. Fixed costs are allocated across a store-night's delivered orders when orders exist. The 16 night-enabled stores and 56 nights result in 896 eligible store-nights and ₹20,60,800 of scheduled operating costs. No zero-order store-nights were observed in the analysis period.

### Day vs. Night Performance — Post-Launch

| Metric                 |             Day |           Night |
| ---------------------- | --------------: | --------------: |
| Delivered orders       |         144,383 |          29,343 |
| Total GMV              | ₹8,30,63,651.18 | ₹1,39,40,154.26 |
| On-time delivery rate  |          66.58% |          80.31% |
| GMV refund rate        |           1.81% |           2.72% |
| Net revenue            | ₹2,00,67,264.76 |   ₹33,36,581.57 |
| Variable costs         |   ₹60,36,951.00 |   ₹19,07,295.00 |
| Night fixed costs      |           ₹0.00 |   ₹20,60,800.00 |
| Total contribution     | ₹1,40,30,313.76 |   -₹6,31,513.43 |
| Contribution per order |          ₹97.17 |         -₹21.52 |

Night orders generate positive contribution before night-store fixed costs, but the fixed operating cost makes overall night contribution negative. Night delivery is more punctual by 13.73 percentage points, while its GMV refund rate is higher by 0.91 percentage points.

### Night Profitability by City

| City      | Night orders | Total contribution | Contribution per order |
| --------- | -----------: | -----------------: | ---------------------: |
| Bengaluru |       10,070 |        -₹17,815.72 |                 -₹1.77 |
| Mumbai    |        8,973 |        -₹84,421.58 |                 -₹9.41 |
| Gurugram  |        5,239 |      -₹2,65,379.95 |                -₹50.65 |
| Hyderabad |        5,061 |      -₹2,63,896.17 |                -₹52.14 |

Gurugram and Hyderabad account for approximately 83.8% of total night contribution losses. Hyderabad has the lowest contribution per order, while Gurugram has the largest total loss. Bengaluru is closest to break-even.

### Customer Behaviour

- 8,968 customers placed at least one night order since launch.
- 7,687 customers placed at least two night orders.
- The night repeat purchase rate was 85.72%.

Strong repeat purchasing indicates that the service has an engaged customer base. Repeat purchasing alone does not demonstrate that Night Owl caused increased retention or that every repeat order is profitable.

## Business Questions

All 12 SQL business questions are implemented in [05_business_questions.sql](sql/05_business_questions.sql), with executed queries, outputs and interpretations in [03_business_questions.ipynb](notebooks/03_business_questions.ipynb).

1. Total delivered orders
2. Net GMV by city
3. Night order share
4. Average order value by hour band
5. On-time delivery rate
6. Day vs. Night contribution margin per order
7. City with the worst night contribution per order
8. Night customer repeat purchase rate
9. Refunded GMV as a percentage of GMV
10. Duplicate records removed
11. UTC-formatted raw records
12. Night-order frequency and free-delivery lift

## A/B Testing and Statistical Analysis

The eight-week experiment evaluates whether waiving night delivery fees increases customer demand without damaging contribution profitability.

- **Control group:** Standard night delivery fees.
- **Treatment group:** Free night delivery.
- **Experimental unit:** An assigned customer.
- **Primary demand metric:** Night orders per assigned customer.
- **Profitability guardrail:** Contribution before fixed costs per assigned customer.
- **Significance level:** 5%.
- **Analysis approach:** Intention-to-treat — include all assigned customers, including those with zero orders.

### Experiment Validation

| Check                                    | Method                     | Result                                        |
| ---------------------------------------- | -------------------------- | --------------------------------------------- |
| Sample ratio mismatch (50:50 allocation) | Chi-square goodness-of-fit | χ² = 0.9147; p = 0.3389                       |
| Pre-launch purchasing behaviour          | Baseline comparison        | Both groups averaged 3.41 orders per customer |
| Pre-launch GMV per customer              | Baseline comparison        | ₹1,972.91 control vs. ₹1,961.78 treatment     |
| Geographic balance                       | Chi-square independence    | χ² = 2.4062; p = 0.4925                       |

No significant allocation mismatch or city imbalance was detected. Historical purchasing behaviour was similar across the observed baseline metrics. These checks support comparability, without proving perfect randomization.

### Experiment KPI Comparison

| Metric                                                       |   Control | Free delivery |
| ------------------------------------------------------------ | --------: | ------------: |
| Assigned customers                                           |    20,902 |        21,098 |
| Converted customers (at least one night order)               |     4,426 |         4,542 |
| Night orders                                                 |    13,589 |        15,754 |
| Conversion rate                                              |    21.18% |        21.53% |
| Orders per assigned customer                                 |    0.6501 |        0.7467 |
| Average order value                                          |   ₹474.54 |       ₹475.54 |
| Total night delivery fee revenue                             | ₹3,39,725 |            ₹0 |
| Contribution before fixed costs per assigned user            |    ₹40.30 |        ₹27.82 |
| Contribution per order (after allocated fixed costs)         |    -₹8.31 |       -₹32.91 |
| Contribution per assigned user (after allocated fixed costs) |    -₹5.41 |       -₹24.58 |

### Statistical Significance

| Outcome                                  | Test                    | Effect (treatment − control)      |      P-value | Interpretation                |
| ---------------------------------------- | ----------------------- | --------------------------------- | -----------: | ----------------------------- |
| Night orders per user                    | Welch's t-test          | +0.0966 orders/user (+14.85%)     | 1.66 × 10⁻¹⁰ | Significant increase          |
| Customer conversion                      | Chi-square independence | +0.35 percentage points           |       0.3773 | Not statistically significant |
| Contribution before fixed costs per user | Welch's t-test          | -₹12.48/user (approximately -31%) | 5.50 × 10⁻⁴⁸ | Significant decline           |

The 95% confidence interval for incremental night orders per assigned user is [0.0670, 0.1262]. This corresponds to an estimated 97 additional night orders per 1,000 assigned customers, with a 95% interval of approximately 67–126 orders.

The 95% confidence interval for the change in contribution before fixed costs per assigned user is [-₹14.16, -₹10.80]. The entire interval is negative.

The demand increase is statistically significant, but no statistically significant conversion increase was detected. Average order value also remained nearly unchanged. Combined with lower contribution, the results indicate that blanket free delivery is not financially justified under the observed cost structure.

### Weekly Performance and Novelty Effect

| Week starting | Control orders | Free-delivery orders | Relative orders-per-user lift |
| ------------- | -------------: | -------------------: | ----------------------------: |
| 28 Sep 2026   |          1,659 |                2,287 |                       +36.57% |
| 05 Oct 2026   |          1,649 |                2,117 |                       +27.19% |
| 12 Oct 2026   |          1,779 |                2,012 |                       +12.05% |
| 19 Oct 2026   |          1,652 |                1,908 |                       +14.42% |
| 26 Oct 2026   |          1,675 |                1,863 |                       +10.19% |
| 02 Nov 2026   |          1,703 |                1,934 |                       +12.51% |
| 09 Nov 2026   |          1,711 |                1,856 |                        +7.47% |
| 16 Nov 2026   |          1,761 |                1,777 |                        -0.03% |

The advantage of free delivery declined from 36.57% in week one to approximately zero in week eight. This pattern is consistent with a novelty effect, although weekly descriptive comparisons alone do not establish its cause.

See [experiment SQL](sql/06_experiment_analysis.sql) and [experiment notebook](notebooks/04_experiment_analysis.ipynb) for the reproducible statistical analysis and findings.

## Business Dashboard and KPI Reporting

The Streamlit dashboard translates the Gold-layer data into interactive decision-making views without duplicating the SQL financial calculations.

| Dashboard view     | KPIs and analysis                                                                              |
| ------------------ | ---------------------------------------------------------------------------------------------- |
| Executive overview | Delivered orders, GMV, AOV, customers, repeat rate, contribution, refunds and on-time delivery |
| Night operations   | Night demand, hourly trends, on-time delivery and city performance                             |
| Unit economics     | Revenue, rider and packaging costs, night-store costs and contribution                         |
| A/B experiment     | Control vs. free delivery, conversion, order-frequency lift, contribution and weekly trends    |

The reporting design supports city, hour/hour band, week and experiment filters, with drill-down into more detailed city and time-based performance. Experiment metrics use the assigned-customer denominator rather than only active customers. Filtered fixed costs are identified as allocated costs where applicable.

The Streamlit dashboard provides interactive KPI summaries, city performance, Day vs. Night comparisons, unit economics and experiment results. Dashboard figures are reconciled with the underlying SQL outputs.

### Deliverables

## Project Deliverables

| Deliverable                                                 | Location                                                                                                               |
| ----------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| Source code, SQL and notebooks                              | [GitHub Repository](https://github.com/ZamilAkhtar8877/zippto-night-owl)                                               |
| Interactive Streamlit dashboard                             | [Launch Zippto Night Owl Dashboard](https://zippto-night-owl-qzqta6tjbj7cckvl3duhpb.streamlit.app/)                    |
| Final Analytics Report (12 business questions and findings) | [View Final Analytics Report](https://drive.google.com/drive/folders/1Ym1K3ssqkS5Rd8EYldLVp2CNYjtiRrFr?usp=drive_link) |
| One-page CFO Memo                                           | [View CFO Memo](https://drive.google.com/drive/folders/1Ym1K3ssqkS5Rd8EYldLVp2CNYjtiRrFr?usp=drive_link)               |
| AI-use disclosure                                           | [AI_Judgment.md](https://github.com/ZamilAkhtar8877/zippto-night-owl/blob/main/report/AI_Judgment.md)                  |

The dashboard, streamlit, report and AI disclosure descriptions above specify the intended final deliverables. Their file locations and public-access links will be verified before submission.

## Business Recommendations

1. **Review night operations by city.** Prioritize Hyderabad and Gurugram for operating-cost and demand analysis; these cities account for most night contribution losses.
2. **Investigate Bengaluru's path to break-even.** Bengaluru has the highest night-order volume and the smallest loss per order.
3. **Do not roll out permanent blanket free delivery.** The experiment increased order frequency but significantly reduced contribution per customer.
4. **Test targeted incentives.** Evaluate minimum basket values, selective delivery-fee discounts and customer-specific promotions through controlled experiments.
5. **Monitor profitability alongside growth.** Track orders per customer, contribution per customer, repeat purchases, refund rate and on-time delivery as ongoing business KPIs.

## Limitations

- The supplied dataset covers four cities and an eight-week post-launch period; it cannot establish longer-term performance or behaviour in other markets.
- Contribution uses the supplied simplified cost model and is not full accounting profit. Refund-adjusted GMV is reported separately from the specified net-revenue formula.
- Experiment comparisons are customer-level, include zero-order customers and use randomized assignment. Shared store capacity and other spillovers may affect interpretation.
- Lack of statistical significance for conversion does not prove that the true effect is exactly zero.
- Weekly lift is descriptive evidence; it does not conclusively identify the reason for the declining advantage.

## Repository Structure

```text
zippto-night-owl/
├── data/
│   ├── raw/                           # Original competition datasets
│   └── processed/                     # DuckDB database and analytical exports
├── notebooks/
│   ├── 01_data_exploration.ipynb       # Profiling and data cleaning
│   ├── 02_business_analysis.ipynb      # Validation, modelling and unit economics
│   ├── 03_business_questions.ipynb     # 12 SQL business questions and findings
│   └── 04_experiment_analysis.ipynb    # A/B testing and statistical analysis
├── sql/
│   ├── 01_ingestion.sql
│   ├── 02_data_validation.sql
│   ├── 03_data_modelling.sql
│   ├── 04_unit_economics.sql
│   ├── 05_business_questions.sql
│   └── 06_experiment_analysis.sql
├── src/
│   └── pipeline.py
├── dashboard/                         # Streamlit application and chart/data modules
├── report/                            # Final Analytics Report, CFO Memo and AI disclosure
├── requirements.txt
├── .gitattributes
├── .gitignore
└── README.md
```

## How to Run

### Streamlit interactive dashboard

The Streamlit dashboard reads the existing Gold and Silver tables from
`data/processed/zippto.duckdb` in read-only mode. Keep the existing analysis
pipeline and SQL outputs as the source of truth; the dashboard does not rebuild
or change their metric definitions.

```bash
python -m pip install -r requirements.txt
python -m streamlit run dashboard/app.py
```

The sidebar provides city, order-date, week, hour-band and experiment-group
filters. The four pages cover the executive overview, night operations, unit
economics and A/B experiment. Night means 00:00–03:59 IST. Unit economics are
shown from the 28 September 2026 launch date and fixed store costs include
eligible zero-order store-nights from the existing SQL model.

The competition datasets are included in the repository for reproducibility, subject to the challenge's dataset-sharing rules. The processed DuckDB database is stored at `data/processed/zippto.duckdb`. Clone the repository to access the project data and run the dashboard locally.

1. Clone the repository:

   ```bash
   git clone https://github.com/ZamilAkhtar8877/zippto-night-owl.git
   cd zippto-night-owl
   ```

2. Place the supplied competition datasets in `data/raw/` and ensure the `data/processed/` directory exists.
3. Create and activate a Python virtual environment, install dependencies and run ingestion from the project root:

   ```bash
   python -m venv .venv
   # Windows PowerShell: .\.venv\Scripts\Activate.ps1
   # macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   python src/pipeline.py
   ```

4. Run the notebooks in numerical order using the installed environment and `notebooks/` as their working directory:
   - `01_data_exploration.ipynb`: raw profiling, cleaning and Silver tables.
   - `02_business_analysis.ipynb`: relationship checks, Gold modelling and unit economics.
   - `03_business_questions.ipynb`: 12 business questions and interpreted results.
   - `04_experiment_analysis.ipynb`: customer-level experiment data, statistical tests and recommendations.

The persistent DuckDB database is stored at `data/processed/zippto.duckdb`. Original datasets and generated databases remain local. Streamlit consumes the analytical outputs rather than repeating the raw-data transformation process.

## AI-Assisted Workflow

Generative AI was used as a learning and coding assistant for SQL and Python concepts, analytical methods, debugging and documentation. The analytical decisions, business metric definitions and results were evaluated through executed queries, validation checks and notebook outputs. The final AI-use disclosure records where AI assistance was used and how the results were reviewed.

## Author

**Zamil Akhtar**

Data Analytics | SQL | Python | Microsoft Power BI | Microsoft Excel

[GitHub](https://github.com/ZamilAkhtar8877)
