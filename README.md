# Zippto Night Owl — Profitability & Experiment Analytics

An end-to-end data analytics project evaluating whether late-night grocery delivery is profitable and whether free delivery increases customer demand.

## Business Problem

Zippto launched its Night Owl service across Bengaluru, Mumbai, Hyderabad and Gurugram. The project analyzes 16 weeks of order data, focusing on the eight weeks following the launch on 28 September 2026.

Night orders are defined as orders placed between 12:00 AM and 4:00 AM IST (excluding 4:00 AM).

## Tech Stack

- **Python and Pandas:** Data exploration and cleaning
- **DuckDB and SQL:** Data storage, validation, modelling and analysis
- **Jupyter Notebook:** Analysis, results and business findings
- **Git and GitHub:** Version control

## Workflow

1. Ingest raw datasets into DuckDB.
2. Clean duplicate records, test orders, city names and timestamps.
3. Validate the cleaned data and relationships between datasets.
4. Build Gold-layer analytical tables and views.
5. Calculate revenue, variable costs and fixed night-store costs.
6. Answer 12 business questions using SQL.

## Project Structure

```text
zippto-night-owl/
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_business_analysis.ipynb
│   └── 03_business_questions.ipynb
├── sql/
│   ├── 01_ingestion.sql
│   ├── 02_data_validation.sql
│   ├── 03_data_modelling.sql
│   ├── 04_unit_economics.sql
│   └── 05_business_questions.sql
├── src/
│   └── pipeline.py
├── dashboard/
├── report/
├── requirements.txt
└── README.md
```

## Key Findings

| Metric | Result |
| --- | --- |
| Raw records | 340,249 |
| Duplicate records removed | 3,702 |
| Cleaned delivered orders (16 weeks) | 316,981 |
| Night order share since launch | 16.89% |
| Night vs. day on-time delivery | 80.31% vs. 66.58% |
| Night customer repeat purchase rate | 85.72% |
| Night contribution per order | -₹21.52 |
| Total night contribution loss | ₹6.32 lakh |
| Worst night contribution per order | Hyderabad (-₹52.14) |
| Observed free-delivery order frequency lift | 14.85% |

Night Owl shows meaningful demand and repeat usage, but fixed store operating costs make night operations unprofitable under the supplied cost model. Free delivery shows higher order frequency; statistical significance and its impact on profitability still need to be assessed.

## How to Run

1. Place the official competition datasets in `data/raw/`.
2. Open the project root in VS Code and install the dependencies:

   ```bash
   pip install -r requirements.txt
   python src/pipeline.py
   ```

3. Run the notebooks in numerical order to clean, validate, model and analyze the data. The DuckDB database is stored at `data/processed/zippto.duckdb`.

The raw datasets and generated database are kept locally.

## Project Status

- [x] Data ingestion, cleaning and validation
- [x] Data modelling and unit economics
- [x] All 12 SQL business questions
- [ ] A/B testing and statistical analysis
- [ ] Interactive dashboard
- [ ] Business report and CFO memo
- [ ] Final documentation and deployment
