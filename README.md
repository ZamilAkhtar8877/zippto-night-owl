# Zippto Night Owl — Profitability & Experiment Analytics

## Business problem

Zippto introduced midnight-to-4 AM grocery delivery in four cities and randomly waived delivery fees for half of its assigned users. This project evaluates whether night delivery is financially sustainable, whether it encourages repeat behaviour, and what the randomized experiment tells us.

## Project status

**Setup only.** No analysis, cleaning, results, or dashboard has been implemented yet.

## Dataset

Use the official competition dataset (v1.1). Extract it into `data/raw/` locally.

[Official dataset](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip)

Do not commit the raw data, virtual environment, generated database, or credentials. Data processing will be reproducible from the supplied competition dataset.

Definitions:
- Night: orders placed from 00:00 (inclusive) until 04:00 (exclusive) IST.
- Since launch: orders placed on or after 28 September 2026, 00:00 IST.
- Business metrics use cleaned, delivered orders, with refunds correctly mapped.

## Architecture

Raw CSV and JSON → SQL ingestion → data quality and cleaning → business analytics and experiment → interactive dashboard and CFO report.

Planned tools: DuckDB, SQL, Python, pandas, NumPy, SciPy, Streamlit and Plotly.

## Repository structure

| Directory | Purpose |
| --- | --- |
| `data/raw/` | Original source files, kept locally |
| `data/processed/` | Local databases and intermediate outputs |
| `sql/` | Ingestion, exploration, cleaning, validation and business SQL |
| `src/` | Pipeline runner and experiment/optional forecast code |
| `dashboard/` | Streamlit application |
| `report/` | Analysis, CFO memo and AI judgment |

## Mandatory deliverables

- [ ] M1: Data quality audit with issue counts, fixes and before/after totals.
- [ ] M2: Unit economics by city and hour band, including all relevant store-nights.
- [ ] M3: Twelve business questions, each with an answer and its query.
- [ ] M4: Experiment randomization checks, conversion, frequency, AOV, margin, statistical significance, confidence intervals and weekly novelty-effect analysis.
- [ ] M5: Live dashboard with business KPIs, city/hour/week/experiment filters and drill-down.
- [ ] M6: One-page CFO memo with decision, three pieces of evidence and risks.
- [ ] M7: Specific, honest record of AI use, verification and one documented mistake.
- [ ] Test public GitHub, live dashboard and report links before submission.

## Development milestones

1. Environment setup and repository initialization.
2. Data ingestion, exploration and cleaning.
3. Validation, refunds and contribution margin.
4. Business questions and experiment analysis.
5. Dashboard, report and deployment.
6. Final validation and walkthrough preparation.

Optional bonuses will be considered after the mandatory requirements work.

## Links

The dashboard and report links will be added when they are ready.
