"""
Filters Module
==============
Applies eligibility criteria to remove unqualified funds.
"""

import pandas as pd
import yaml

class FundFilter:
    """
    Filters funds based on minimum requirements.
    """
    
    def __init__(self, config_path="config/filters.yaml"):
        """
        Load filter configuration.
        
        Args:
            config_path: Path to filters config file
        """
        print(f"📋 Loading filter config from {config_path}")
        
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        print("   ✓ Config loaded")
    
    def apply_history_filter(self, df, date_column='date'):
        """
        Keep only funds with enough history.
        
        Args:
            df: DataFrame with fund returns
            date_column: Name of the date column
            
        Returns:
            Filtered DataFrame
        """
        print(f"\n   📅 Applying history filter (minimum {self.config['minimum_history_months']} months)...")
        
        original_funds = df['cnpj'].nunique()
        
        # Calculate months of data per fund
        df['year_month'] = pd.to_datetime(df[date_column]).dt.to_period('M')
        months_per_fund = df.groupby('cnpj')['year_month'].nunique()
        
        # Keep funds with enough months
        qualified_funds = months_per_fund[
            months_per_fund >= self.config['minimum_history_months']
        ].index
        
        df_filtered = df[df['cnpj'].isin(qualified_funds)].copy()
        df_filtered = df_filtered.drop('year_month', axis=1)
        
        remaining_funds = df_filtered['cnpj'].nunique()
        removed = original_funds - remaining_funds
        
        print(f"      ✓ Kept {remaining_funds} funds ({removed} removed)")
        
        return df_filtered
    
    def apply_aum_filter(self, df, aum_column='aum_millions'):
        """
        Keep only funds above minimum size.
        
        Args:
            df: DataFrame with fund metadata
            aum_column: Name of the AUM column
            
        Returns:
            Filtered DataFrame
        """
        print(f"\n   💰 Applying AUM filter (minimum R${self.config['minimum_aum_millions']}M)...")
        
        original_size = len(df)
        
        df_filtered = df[
            df[aum_column] >= self.config['minimum_aum_millions']
        ].copy()
        
        remaining = len(df_filtered)
        removed = original_size - remaining
        
        print(f"      ✓ Kept {remaining} funds ({removed} removed)")
        
        return df_filtered
    
    def apply_fee_filter(self, df, fee_column='management_fee'):
        """
        Remove funds with excessive fees.
        
        Args:
            df: DataFrame with fund metadata
            fee_column: Name of the fee column
            
        Returns:
            Filtered DataFrame
        """
        print(f"\n   💸 Applying fee filter (maximum {self.config['maximum_management_fee_percent']}%)...")
        
        original_size = len(df)
        
        df_filtered = df[
            df[fee_column] <= self.config['maximum_management_fee_percent']
        ].copy()
        
        remaining = len(df_filtered)
        removed = original_size - remaining
        
        print(f"      ✓ Kept {remaining} funds ({removed} removed)")
        
        return df_filtered
    
    def apply_all_filters(self, returns_df, metadata_df):
        """
        Apply all filters in sequence.
        
        Args:
            returns_df: DataFrame with returns data
            metadata_df: DataFrame with fund metadata
            
        Returns:
            Tuple of (filtered_returns, filtered_metadata)
        """
        print("\n" + "="*50)
        print("APPLYING ALL FILTERS")
        print("="*50)
        
        original_funds = returns_df['cnpj'].nunique()
        print(f"\nStarting with {original_funds} funds")
        
        # Filter 1: History
        returns_filtered = self.apply_history_filter(returns_df)
        
        # Filter 2: Get qualified CNPJs
        qualified_cnpjs = returns_filtered['cnpj'].unique()
        metadata_filtered = metadata_df[metadata_df['cnpj'].isin(qualified_cnpjs)].copy()
        
        # Filter 3: AUM (if column exists)
        if 'aum_millions' in metadata_filtered.columns:
            metadata_filtered = self.apply_aum_filter(metadata_filtered)
        
        # Filter 4: Fees (if column exists)
        if 'management_fee' in metadata_filtered.columns:
            metadata_filtered = self.apply_fee_filter(metadata_filtered)
        
        # Filter 5: Keep only funds that passed metadata filters
        final_cnpjs = metadata_filtered['cnpj'].unique()
        returns_final = returns_filtered[returns_filtered['cnpj'].isin(final_cnpjs)].copy()
        
        final_funds = len(final_cnpjs)
        removed_total = original_funds - final_funds
        
        print("\n" + "="*50)
        print(f"✓ FILTERING COMPLETE")
        print(f"  Started with: {original_funds} funds")
        print(f"  Ended with: {final_funds} funds")
        print(f"  Removed: {removed_total} funds ({removed_total/original_funds*100:.1f}%)")
        print("="*50)
        
        return returns_final, metadata_filtered


# Test
if __name__ == "__main__":
    print("Filter module loaded successfully")