"""
Exercise 3: Silver Modeling (Working File)
------------------------------------------
Goal: Create final normalized relational tables.
"""
import os
import sys
from pathlib import Path
import pandas as pd

class SilverModeler:
    def __init__(self, base_dir: Path = None):
        if base_dir is None:
            base_dir = Path(__file__).resolve().parent.parent
        self.base_dir = base_dir
        self.silver_dir = self.base_dir / "data" / "silver"

    def build_constituent_summary(self, const_df: pd.DataFrame) -> pd.DataFrame:
        """Constituent summary table"""
        df = const_df.copy()
        """Strip whitespace from columns"""
        df.columns = df.columns.str.strip()
        expected_cols = [
            'id', 'name', 'prospect_status', 'lifetime_giving', 
            'first_gift_date', 'first_gift_amount', 
            'latest_gift_date', 'latest_gift_amount', 
            'largest_gift_date','largest_gift_amount'
        ]
        for col in expected_cols:
            if col not in df.columns:
                df[col] = None
        if 'id' in df.columns and 'constituent_id' not in df.columns:
            df.rename(columns={"id": "constituent_id"}, inplace =True)
        """drop name column; not needed in the fact table and better practice in the dimension
        This should actually be in the silver_cleanse step, we'll move it later
        if 'name' in df.columns:
            df.drop(columns='name', inplace=True)"""
        return df

    def build_gift_transactions(self, gifts_df: pd.DataFrame, dates_df: pd.DataFrame, rev_df: pd.DataFrame) -> pd.DataFrame:
        """TODO: Merge gifts with dates and revenue reference tables."""
        tx_df = gifts_df.copy()


        if 'gift_date' in tx_df.columns and 'date' in dates_df.columns:
            tx_df = pd.merge(
                tx_df,
                dates_df[['date', 'fiscal_year', 'quarter', 'month_name']],
                left_on='gift_date',
                right_on='date',
                how='left'
            ).drop(columns=['date'])

        if 'revenue_type_id' in tx_df.columns and 'revenue_type_id' in rev_df.columns:
            tx_df = pd.merge(
                tx_df,
                rev_df[['revenue_type_id', 'name','category']],
                on = 'revenue_type_id',
                how = 'left'
            ).rename(columns={'name': 'revenue_type_name', 'category': 'revenue_category'})

        return tx_df
        
    def run_modeling(self):
        const_raw = pd.read_csv(self.silver_dir / "clean_silver_constituents.csv")
        gifts_raw = pd.read_csv(self.silver_dir / "clean_silver_gifts.csv")
        dates_raw = pd.read_csv(self.silver_dir / "clean_silver_dates.csv")
        rev_raw   = pd.read_csv(self.silver_dir / "clean_silver_revenue.csv")
        
        
        print("Starting Silver Layer Modeling...")
        const_summary = self.build_constituent_summary(const_raw)
        summary_path = self.silver_dir / "silver_constituent_summary.csv"
        const_summary.to_csv(summary_path, index=False)
        print(f"Saved Silver Constituent Summary: .{os.sep}{summary_path.relative_to(self.base_dir)}")

        gift_transactions = self.build_gift_transactions(gifts_raw, dates_raw,rev_raw)
        transactions_path = self.silver_dir / "silver_gift_transactions.csv"
        gift_transactions.to_csv(transactions_path, index=False)
        print(f"Saved Silver Transactions Summary: .{os.sep}{summary_path.relative_to(self.base_dir)}")
        print("Silver Modeling Completed Successfully!\n")
        return const_summary, gift_transactions

        

if __name__ == "__main__":
    modeler = SilverModeler()
    modeler.run_modeling()
