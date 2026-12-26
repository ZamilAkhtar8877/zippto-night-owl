# AI Judgment

## AI assistance

The project README records that generative AI was used as a learning and coding assistant for SQL and Python concepts, analytical methods, debugging, and documentation. The analyst confirmed that this summary is accurate. In this project, those areas relate to the SQL and Python analysis pipeline, customer-level experiment analysis, and the written business findings.

AI assistance is distinct from the analysis deliverables themselves. The repository contains the executed SQL, Python and notebook calculations, saved outputs, and business recommendations. The analyst remains responsible for the metric definitions, deciding which analyses answer the business questions, interpreting the results, and the final recommendations. The repository does not preserve prompts or a task-by-task AI contribution log, so individual lines of code or prose cannot be attributed more precisely.

I independently worked through the project implementation, including data preparation, database development, SQL analysis, statistical testing and Streamlit dashboard development. AI was used as a supporting resource when I needed explanations, troubleshooting guidance or feedback.

## Validation of AI-assisted work

The project provides reviewable calculation paths and checks:

- **Cleaning and data quality:** [01_data_exploration.ipynb](../notebooks/01_data_exploration.ipynb) records the cleaning steps and audit outputs. It explicitly checks that test-order flags parse to known values. [02_data_validation.sql](../sql/02_data_validation.sql) checks unmatched customer, store, rider, experiment-assignment, and hourly-cost joins.
- **SQL and Python calculations:** The SQL scripts define the transformations and metrics, while the notebooks show the analysis code and outputs. The local DuckDB database makes the project outputs queryable. During preparation of this document, read-only queries against that database reconciled 340,249 raw rows, 335,647 cleaned rows, 316,981 delivered orders, and post-launch contribution per order of -₹21.52 at night and +₹97.17 by day. This check confirms those saved outputs; it is not evidence of a contemporaneous manual review of every AI-assisted change.
- **Experiment analysis:** [06_experiment_analysis.sql](../sql/06_experiment_analysis.sql) builds customer-level experiment metrics with assigned customers retained in the denominator, including customers with zero night orders. [04_experiment_analysis.ipynb](../notebooks/04_experiment_analysis.ipynb) implements Welch's t-tests for order frequency and contribution, chi-square tests for allocation, city balance and conversion, and confidence intervals. Its reported group means agree with the saved database outputs: 0.6501 vs. 0.7467 night orders per assigned customer and ₹40.30 vs. ₹27.82 contribution before fixed costs per assigned customer.
- **Business interpretation:** The README's conclusions are consistent with the documented outputs: free delivery increased order frequency, while contribution before fixed costs per assigned customer fell. The notebook treats the declining weekly lift as descriptive evidence and does not claim that the weekly pattern proves a novelty effect.

The notebooks, SQL, and database support reproducibility and manual inspection of the calculation path. The repository does not contain a review log identifying which AI-generated suggestions the analyst manually checked, so this document does not claim that every suggestion received a separate manual verification. No separate reconciliation record for the mentioned Excel workbook is present in the repository.

## Actual AI mistake: Misinterpretation of weekly experiment metrics

During the experiment analysis, an AI-assisted SQL suggestion calculated weekly orders per assigned user by dividing weekly orders by the total number of assigned users.

The calculation was valid for measuring weekly order frequency per assigned user, but it could be misleading if interpreted as weekly active customers or conversion rate.

I reviewed the denominator and recognised that these metrics measure different things. I retained orders per assigned user as a frequency metric and kept conversion and customer-level activity separate.

This reinforced the importance of checking metric definitions and denominators rather than accepting an AI-generated query simply because it executes successfully.

The experience taught me that AI can suggest technically valid calculations that do not necessarily answer the intended business question.

## Final analyst judgment

AI was used as support for analysis and communication, not as authority for the findings. The final business decision should follow the reproducible customer-level outputs and their limitations: the experiment showed higher night-order frequency but lower contribution before fixed costs per assigned customer. The documented recommendation is to avoid a blanket free-delivery rollout under the observed cost structure and test targeted incentives. The weekly decline in lift is a descriptive pattern, not proof of its cause.

My main learning was that AI-generated code can execute successfully while still answering the wrong business question. Understanding the business requirement, selecting the correct denominator and validating the output remain the analyst's responsibility.
