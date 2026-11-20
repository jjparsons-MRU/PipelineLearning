# Pipeline Learning — Status Handoff

**Current Workspace:** `PipelineLearning` (Medallion Architecture & Analytics)  
**Current Exercise:** Exercise 4 — Gold Analytics (`exercises/working_ex4_gold_analytics.py`)  
**Date:** November 20, 2026

---

## 1. What We Completed Today
In [`exercises/working_ex3_silver_model.py`](exercises/working_ex3_silver_model.py):
- **`build_constituent_summary(self, const_df)`**: Modeled constituent summary table, cleaned column whitespace, ensured expected schema, and standardized `id` to `constituent_id`.
- **`build_gift_transactions(self, gifts_df, dates_df, rev_df)`**: Merged gift transactions with the date dimension (`fiscal_year`, `quarter`, `month_name`) and revenue dimension (`revenue_type_name`, `revenue_category`).
- **`run_modeling(self)`**: Orchestrated the modeling workflow, reading the `clean_silver_*.csv` inputs and exporting the modeled tables to `data/silver/`:
  - `data/silver/silver_constituent_model.csv`
  - `data/silver/silver_gift_transactions_model.csv`

---

## 2. Immediate Next Steps (To Start Next Session)
Open [`exercises/working_ex4_gold_analytics.py`](exercises/working_ex4_gold_analytics.py) to calculate business KPIs and donor segmentation:

### Step 1: Implement `calculate_recency_months(self, latest_gift_date_str, ref_date="2024-12-31")`
- Parse `latest_gift_date_str` using `pd.to_datetime()`.
- Calculate difference in days between `ref_date` and `latest_gift_date`.
- Convert to months (e.g. `days / 30.4375`) and round to 1 decimal place.

### Step 2: Implement `calculate_donor_metrics(self, summary_df, transactions_df)`
- Group `transactions_df` by `constituent_id` and `fiscal_year` to calculate annual giving totals.
- Calculate donor classification flags:
  - **LYBUNT** (Last Year But Unfortunately Not This Year): Gave in previous fiscal year, but 0 giving in current fiscal year.
  - **SYBUNT** (Some Year But Unfortunately Not This Year): Gave in prior years, but 0 giving in current fiscal year.
  - **Total Transactions & Average Gift Amount** per donor.
  - Apply `calculate_recency_months` to calculate recency.

### Step 3: Implement `run_analytics(self)` & Test
- Load silver modeled tables (either via `SilverModeler.run_modeling()` or reading the silver CSVs).
- Compute metrics with `calculate_donor_metrics`.
- Export final analytics table to `data/gold/gold_donor_analytics.csv`.
- Run execution:
  ```powershell
  python exercises/working_ex4_gold_analytics.py
  ```

---
*Note for Office Antigravity Agent: Exercise 3 is complete and passing. Pick up immediately with Exercise 4 in `exercises/working_ex4_gold_analytics.py`.*
