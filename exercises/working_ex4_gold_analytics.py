"""
Exercise 4: Gold Analytics (Working File)
-----------------------------------------
Goal: Generate advanced metrics on Silver tables (LYBUNT, SYBUNT, Recency).
"""
import sys
from pathlib import Path
import pandas as pd
import os
from working_ex3_silver_model import SilverModeler

class GoldAnalyticsEngine:
    def __init__(self, base_dir: Path = None, current_year: int = 2024):
        if base_dir is None:
            base_dir = Path(__file__).resolve().parent.parent
        self.base_dir = base_dir
        self.silver_dir = self.base_dir / "data" / "silver"        
        self.gold_dir = self.base_dir / "data" / "gold"
        self.gold_dir.mkdir(parents=True, exist_ok=True)
        self.current_year = current_year
        self.modeler = SilverModeler(base_dir=self.base_dir)

    def calculate_recency_months(self, latest_gift_date_str: str, ref_date: str = "2024-12-31"):
        """Calculate months since last gift."""
        if pd.isna(latest_gift_date_str) or not str(latest_gift_date_str).strip():
            return None
    
        dt_gift = pd.to_datetime(latest_gift_date_str, errors="coerce")
        if pd.isna(dt_gift):
            return None
        
        dt_ref = pd.to_datetime(ref_date, errors="coerce")
        if pd.isna(dt_ref):
            return None
        
        """Optional: strip timezones if source formats vary
        dt_gift = dt_gift.tz_localize(None)
        dt_ref = dt_ref.tz_localize(None)"""

        return round((dt_ref - dt_gift).days / 30.4375, 1)
    
    def calculate_donor_metrics(self, summary_df: pd.DataFrame, transactions_df: pd.DataFrame) -> pd.DataFrame:
        """TODO: Calculate LYBUNT, SYBUNT flags, and other metrics."""
        analytics_df = summary_df.copy()
        current_fy = self.current_year
        prev_fy = current_fy -1

        if not transactions_df.empty and 'fiscal_year' in (transactions_df.columns):
            fy_giving = (
                transactions_df
                .groupby(['constituent_id', 'fiscal_year'])['amount']
                .sum()
                .unstack(fill_value=0)
                )
        else:
            fy_giving = pd.DataFrame()

             
        lybunt_list = []
        sybunt_list = []
        reclaimed_list = []
        lapsing_list = []
        lapsed_donor = []
        lost_donor = []
        new_donor_list = []
        transaction_cnt_list = []
        avg_gift_list = []
        median_gift_list = []
        
        
        
        for _, row in analytics_df.iterrows():
            cid = row['constituent_id']

            has_current_fy_giving = False
            has_last_fy_giving = False
            has_prior_fy_giving = False
            years_since_last_gift = None  # default for non-donors (e.g., Robert Brown)
            
            if cid in fy_giving.index:
                cid_fy = fy_giving.loc[cid]
                gave_years = [y for y in cid_fy.index if cid_fy[y] > 0]
                if gave_years:
                    years_since_last_gift = current_fy - max(gave_years)
                if current_fy in cid_fy and cid_fy[current_fy] > 0:
                    has_current_fy_giving = True
                if prev_fy in cid_fy and cid_fy[prev_fy] >0:
                    has_last_fy_giving = True
                prior_years = [y for y in cid_fy.index if y < prev_fy]
                if any(cid_fy[y] > 0 for y in prior_years):
                    has_prior_fy_giving = True

            #LYBUNT
            is_lybunt = has_last_fy_giving and not has_current_fy_giving
            #SYBUNT
            is_sybunt = (has_last_fy_giving or has_prior_fy_giving) and not has_current_fy_giving
            #Reclaimed
            is_reclaimed = has_current_fy_giving and not has_last_fy_giving and has_prior_fy_giving
            #Lapsing -- gave two years ago but not since
            is_lapsing = years_since_last_gift == 2
            #Lapsed donor -- gave at least 3 years ago but not since
            is_lapsed = years_since_last_gift == 3
            #Lost donor -- no gift in more than three years but has prior gift
            is_lost = years_since_last_gift is not None and years_since_last_gift > 3
            #New Donor -- gave in the last year but not previously
            is_new_donor = has_current_fy_giving and not has_last_fy_giving and not has_prior_fy_giving

            #Transactions Analytics
            cid_txs = transactions_df[transactions_df['constituent_id'] == cid] if 'constituent_id' in transactions_df.columns else pd.DataFrame()
            transaction_cnt_list.append(len(cid_txs))
            avg_gift_list.append(round(cid_txs['amount'].mean(), 2) if len(cid_txs) > 0 else 0.0)
            median_gift_list.append(round(cid_txs['amount'].median(), 2) if len(cid_txs) > 0 else 0.0)
            #avg_gift_list.append(round(cid_txs['amount'].mean(), 2) if len(cid_txs) > 0 else 0.0)
            #median_gift_list.append(round(cid_txs['amount'].median(), 2) if len(cid_txs) > 0 else 0.0)
            
            #Appending results to lists
            lybunt_list.append(is_lybunt)
            sybunt_list.append(is_sybunt)
            reclaimed_list.append(is_reclaimed)
            lapsing_list.append(is_lapsing)
            lapsed_donor.append(is_lapsed)
            lost_donor.append(is_lost)
            new_donor_list.append(is_new_donor)
            

        #adding to dataframe
        analytics_df['lybunt'] = lybunt_list
        analytics_df['sybunt'] = sybunt_list
        analytics_df['reclaimed'] = reclaimed_list
        analytics_df['lapsing'] = lapsing_list
        analytics_df['lapsed_donor'] = lapsed_donor
        analytics_df['lost_donor'] = lost_donor
        analytics_df['new_donor'] = new_donor_list
        analytics_df['total_transactions'] = transaction_cnt_list
        analytics_df['average_gift'] = avg_gift_list
        analytics_df['median_gift'] = median_gift_list

        #Recency Analytics
        analytics_df['recency_months'] = analytics_df['latest_gift_date'].apply(
        lambda d: self.calculate_recency_months(d, ref_date=f"{self.current_year}-12-31")
            )

        return analytics_df

    
    def run_analytics(self):
        print("Starting Gold Layer Analytics...")
        const_summary, gift_transactions = self.modeler.run_modeling()
        gold_df = self.calculate_donor_metrics(const_summary, gift_transactions)
        gold_path = self.gold_dir / "gold_donor_analytics.csv"
        gold_df.to_csv(gold_path,index=False)
        print(f"Saved Gold Donor Analytics: .{os.sep}{gold_path.relative_to(self.base_dir)}")
        print("Gold Analytics Completed Successfully!\n")
        return gold_df
    
        # TODO: Load silver tables, calculate metrics, save to gold dir


if __name__ == "__main__":
    engine = GoldAnalyticsEngine()
    engine.run_analytics()
    
