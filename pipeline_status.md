# Pipeline Learning — Status Handoff

**Current Workspace:** `PipelineLearning` (Medallion Architecture & Analytics)  
**Current Phase:** Ready for Exercise 6 — Real-World RE NXT API Integration (Exercises 1–5 Complete!)  
**Date:** November 30, 2026

---

## 1. Completed Milestones (Full Mock Medallion Pipeline)
- **Exercise 1 — Bronze Ingestion (`exercises/working_ex1_bronze_ingest.py`):** Complete (mock mode).
- **Exercise 2 — Silver Cleansing (`exercises/working_ex2_silver_cleanse.py`):** Complete.
- **Exercise 3 — Silver Modeling (`exercises/working_ex3_silver_model.py`):** Complete — generates `data/silver/silver_constituent_summary.csv` and `data/silver/silver_gift_transactions.csv`.
- **Exercise 4 — Gold Analytics (`exercises/working_ex4_gold_analytics.py`):** Complete & verified — generates `data/gold/gold_donor_analytics.csv` with `lybunt`, `sybunt`, `reclaimed`, `lapsing`, `lapsed_donor`, `lost_donor`, `new_donor`, `total_transactions`, `average_gift`, `median_gift`, and `recency_months`.
- **Exercise 5 — Gold Publishing (`exercises/working_ex5_gold_publish.py`):** Complete & verified — chains Exercise 3 → Exercise 4 → Exercise 5 and exports both:
  - `data/publish/powerbi_donor_analytics.csv`
  - `data/publish/powerbi_donor_analytics.xlsx`

---

## 2. Next Phase: Exercise 6 — Production Conversion (RE NXT → Power BI)
Follow the step-by-step checklist and stretch-goal framework in:
- **Local Markdown:** [`production_roadmap.md`](production_roadmap.md)
- **Google Doc:** [Pipeline Learning — Production Conversion Roadmap (RE NXT to Power BI)](https://docs.google.com/document/d/19ddP2_aRn36ILLIYnTnDVJ0LN7li6gpOUBxfZpb79eE/edit)

Immediate first step when ready to go live:
1. Configure RE NXT OAuth 2.0 credentials, `BB_SUBSCRIPTION_KEY`, and SharePoint `DimDate` path in `.env`.
2. Update `exercises/working_ex1_bronze_ingest.py` to pull Constituents (with native `lifetime_giving`), Gifts, and SharePoint `DimDate`.
