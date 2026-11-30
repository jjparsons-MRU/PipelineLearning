# Pipeline Learning — Production Conversion Roadmap (RE NXT → Power BI)

**Scope (MVP):** Blackbaud Raiser's Edge NXT (`Constituents` + `Gifts`), existing SharePoint `DimDate`, and Power BI publishing.  
**Design Decisions:**
- **First, Latest, and Largest Gift:** Calculated transparently from the Gifts table inside the **Silver Model** layer.
- **Lifetime Giving:** Pulled directly from the **RE NXT SKY API** so it matches Blackbaud's native calculation (soft credits, pledges/payments, matching gifts, write-offs) without reverse-engineering.
- **Date Dimension (`DimDate`):** Sourced from your existing SharePoint table so Python and Power BI share the exact same fiscal calendar.

---

## Part 1: MVP Production Conversion To-Do List

### 1. Credentials & Configuration (`.env`)
- [ ] Store API and SharePoint configuration in `.env` (already ignored by `.gitignore`):
  - `BB_SUBSCRIPTION_KEY` (`Bb-Api-Subscription-Key` header)
  - `BB_CLIENT_ID`, `BB_CLIENT_SECRET`, `BB_REFRESH_TOKEN` (OAuth 2.0)
  - `SHAREPOINT_DIMDATE_PATH` (local synced OneDrive/SharePoint path or Graph API location)
  - `SHAREPOINT_PUBLISH_PATH` (target folder for Power BI auto-refresh)
- [ ] Add an OAuth token-refresh helper so access tokens automatically renew during pulls longer than 60 minutes.

### 2. Bronze Ingestion (`exercises/working_ex1_bronze_ingest.py`)
- [ ] **Constituents + Lifetime Giving:** Fetch constituent records (including `id`, `prospect_status`, and Blackbaud's native `lifetime_giving`) with `next_link` pagination and save raw JSON to `data/bronze/bronze_constituents.json`.
  - *Tip:* Prefer the **SKY Query API** (using a saved RE NXT Constituent Query containing `Lifetime Giving`) or bulk list endpoint over calling `/constituent/v1/constituents/{id}/givingsummary` per record, which hits API rate limits quickly.
- [ ] **Gifts:** Fetch `/gift/v1/gifts` with `next_link` pagination (applying any gift-type/status filters that match your organization's giving rules) → `data/bronze/bronze_gifts.json`.
- [ ] **`DimDate` (from SharePoint):** Load your existing SharePoint `DimDate` into `data/bronze/bronze_dates.csv`.
- [ ] Skip/remove `bronze_revenue.csv` for MVP (re-introduce later using the Stretch Goal Framework below).

### 3. Silver Cleanse (`exercises/working_ex2_silver_cleanse.py`)
- [ ] Flatten nested SKY JSON payloads using `pd.json_normalize()` (e.g., `amount.value` → `amount`).
- [ ] **Filter with an explicit column allowlist** (`keep_cols = [...]`) rather than dropping dozens of unused NXT columns one by one (safer if Blackbaud adds new fields).
- [ ] Rename NXT fields to match your standardized internal schema (`constituent_id`, `gift_id`, `gift_date`, `amount`, `lifetime_giving`, etc.).
- [ ] Format all date columns to match the exact key format in your SharePoint `DimDate` (`MM/DD/YYYY` or `YYYY-MM-DD`) so date joins never miss.

### 4. Silver Model (`exercises/working_ex3_silver_model.py`)
- [ ] Keep `lifetime_giving` directly from `clean_silver_constituents.csv` (RE NXT native value).
- [ ] Calculate `first_gift_date`, `first_gift_amount`, `latest_gift_date`, `latest_gift_amount`, and `largest_gift_date` / `largest_gift_amount` directly from `clean_silver_gifts.csv`:
  - Sort gifts by `['constituent_id', 'gift_date']`, aggregate with `.groupby('constituent_id')`, and left-merge onto `const_summary`.
- [ ] Join `clean_silver_gifts.csv` with your SharePoint `DimDate` to attach `fiscal_year`, `quarter`, and `month_name`.
- [ ] Remove/skip the Revenue Types join until you add Funds/Revenue as a stretch goal.

### 5. Gold Analytics (`exercises/working_ex4_gold_analytics.py`)
- [ ] Replace hardcoded `current_year = 2024` and `ref_date = "2024-12-31"` with live values (`pd.Timestamp.today()`, looking up today's `fiscal_year` from your SharePoint `DimDate`).
- [ ] **Vectorize transaction stats for scale:** Replace the per-row `transactions_df[transactions_df['constituent_id'] == cid]` filter inside `iterrows()` with a single `transactions_df.groupby('constituent_id')['amount'].agg(['count', 'mean', 'median'])` left-merge so 50,000+ constituents run in seconds instead of minutes.
- [ ] **QA Spot-Check:** Validate `lybunt`, `sybunt`, `reclaimed`, `new_donor`, `lapsing`, `lapsed_donor`, `lost_donor`, `average_gift`, `median_gift`, and `recency_months` against a known RE NXT query/report for 5–10 real donors.

### 6. Gold Publish (`exercises/working_ex5_gold_publish.py`)
- [ ] Point `self.publish_dir` to your synced OneDrive/SharePoint target (or upload via Microsoft Graph API) so Power BI auto-refresh picks up `powerbi_donor_analytics.csv` (and optionally `silver_gift_transactions.csv` as the transaction fact table).

---

## Part 2: Stretch Goal Framework — Adding New Tables Later

Use this repeatable 4-step pattern whenever you bring in a new RE NXT or SharePoint table (e.g., **Funds, Appeals, Campaigns, Revenue Types, Actions/Touchpoints, Event Attendance, Wealth/Prospect Ratings, Soft Credits**).

### Step 1: Classify the New Table
| Table Type | Examples | Where It Integrates |
|---|---|---|
| **Dimension / Lookup** | Funds, Appeals, Campaigns, Revenue Types | Left-join onto Gifts/Constituents in **Silver Model**, or publish separately for Power BI star-schema relationships. |
| **New Fact / Event** | Actions/Calls, Event Attendance, Solicit Codes, Wealth Ratings | Model as its own Silver table (`silver_<name>.csv`), then aggregate to **1 row per `constituent_id`** in **Gold** (e.g., `actions_last_12m`, `events_attended_fy`). |

### Step 2: Follow the 4-Layer Contract (One Method Per Layer)
1. **Bronze (`working_ex1_bronze_ingest.py`):** Add `fetch_<name>()` → save raw payload to `data/bronze/bronze_<name>.json` (or `.csv`).
2. **Silver Cleanse (`working_ex2_silver_cleanse.py`):** Add `cleanse_<name>()` → normalize JSON, apply column allowlist, `snake_case`, format dates → `data/silver/clean_silver_<name>.csv`.
3. **Silver Model (`working_ex3_silver_model.py`):** Left-join (for dimensions) or build/save `data/silver/silver_<name>.csv` (for new facts).
4. **Gold Analytics (`working_ex4_gold_analytics.py`):** Add a dedicated helper method (e.g., `calculate_engagement_metrics(summary_df, actions_df)`) and left-merge its columns onto `analytics_df` on `constituent_id` so each domain stays modular and easy to test.

### Step 3: Keep Power BI Star-Schema Friendly
- Avoid cramming every transaction-level attribute into one giant wide CSV.
- Publish:
  1. `powerbi_donor_analytics.csv` (1 row per donor — pre-computed segments, recency, avg/median, lifetime giving)
  2. `silver_gift_transactions.csv` (1 row per gift — linked to `constituent_id` and your SharePoint `DimDate`)
  3. Any additional dimension tables (Funds, Appeals, Campaigns) linked by ID in Power BI.
