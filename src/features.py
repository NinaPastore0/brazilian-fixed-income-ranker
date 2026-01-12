"""
Features Module (OPTIMIZED)
============================
Calculates performance metrics for each fund - Fast vectorized version
"""

import pandas as pd
import numpy as np

class FeatureCalculator:
    """
    Calculates return, risk, and consistency metrics for funds.
    Optimized to use vectorized pandas operations.
    """
    
    def __init__(self):
        """Initialize the calculator."""
        self.features = {}
    
    def calculate_returns(self, df, periods=[30, 90, 365]):
        """
        Calculate trailing returns over different periods.
        OPTIMIZED: Uses pandas groupby instead of looping.
        
        Args:
            df: DataFrame with returns (columns: cnpj, date, return)
            periods: List of days to look back
            
        Returns:
            DataFrame with return columns added
        """
        print(f"\n   📈 Calculating returns for periods: {periods} days...")
        
        # Sort by fund and date
        df = df.sort_values(['cnpj', 'date']).reset_index(drop=True)
        
        results = []
        
        # Group by fund
        for cnpj, fund_data in df.groupby('cnpj'):
            fund_metrics = {'cnpj': cnpj}
            
            for period in periods:
                # Get last N days
                recent_data = fund_data.tail(period)
                
                if len(recent_data) >= period * 0.8:  # At least 80% of days
                    # Cumulative return using vectorized operation
                    cumulative_return = (1 + recent_data['return']).prod() - 1
                    fund_metrics[f'return_{period}d'] = cumulative_return
                else:
                    fund_metrics[f'return_{period}d'] = np.nan
            
            results.append(fund_metrics)
        
        returns_df = pd.DataFrame(results)
        print(f"      ✓ Calculated returns for {len(returns_df)} funds")
        
        return returns_df
    
    def calculate_volatility(self, df):
        """
        Calculate volatility (standard deviation of returns).
        OPTIMIZED: Single groupby operation.
        
        Args:
            df: DataFrame with returns
            
        Returns:
            DataFrame with volatility column
        """
        print(f"\n   📊 Calculating volatility...")
        
        # Annualized volatility = daily std * sqrt(252 trading days)
        vol_data = df.groupby('cnpj')['return'].agg([
            ('volatility', lambda x: x.std() * np.sqrt(252))
        ]).reset_index()
        
        print(f"      ✓ Calculated volatility for {len(vol_data)} funds")
        
        return vol_data
    
    def calculate_max_drawdown(self, df):
        """
        Calculate maximum drawdown (worst peak-to-trough decline).
        OPTIMIZED: Vectorized cumulative calculations.
        
        Args:
            df: DataFrame with returns
            
        Returns:
            DataFrame with max_drawdown column
        """
        print(f"\n   📉 Calculating max drawdown...")
        
        # Make a copy and sort
        df = df.sort_values(['cnpj', 'date']).copy()
        
        # Calculate cumulative returns using transform (keeps index aligned)
        df['cumulative'] = df.groupby('cnpj')['return'].transform(lambda x: (1 + x).cumprod())
        
        # Calculate running maximum using transform
        df['running_max'] = df.groupby('cnpj')['cumulative'].transform('cummax')
        
        # Calculate drawdown
        df['drawdown'] = df['cumulative'] / df['running_max'] - 1
        
        # Get max drawdown per fund
        dd_df = df.groupby('cnpj')['drawdown'].min().reset_index()
        dd_df.columns = ['cnpj', 'max_drawdown']
        
        print(f"      ✓ Calculated max drawdown for {len(dd_df)} funds")
        
        return dd_df
    
    def calculate_consistency(self, df, benchmark_return=0.0003):
        """
        Calculate hit rate (% of days beating benchmark).
        OPTIMIZED: Single groupby operation.
        
        Args:
            df: DataFrame with returns
            benchmark_return: Daily benchmark return (default ~0.03% = 9% annual CDI)
            
        Returns:
            DataFrame with hit_rate column
        """
        print(f"\n   🎯 Calculating consistency (hit rate vs benchmark)...")
        
        # Calculate hit rate in one operation
        hit_rates = df.groupby('cnpj')['return'].agg([
            ('hit_rate', lambda x: (x > benchmark_return).mean())
        ]).reset_index()
        
        print(f"      ✓ Calculated hit rate for {len(hit_rates)} funds")
        
        return hit_rates
    
    def calculate_all_features(self, returns_df, metadata_df):
        """
        Calculate all features and merge into one DataFrame.
        
        Args:
            returns_df: DataFrame with returns data
            metadata_df: DataFrame with metadata
            
        Returns:
            DataFrame with all features
        """
        print("\n" + "="*50)
        print("CALCULATING ALL FEATURES")
        print("="*50)
        
        # Make a copy to avoid modifying original
        df = returns_df.copy()
        
        # Calculate each feature set
        print("\n⚡ Using optimized vectorized calculations...")
        
        returns_features = self.calculate_returns(df)
        volatility_features = self.calculate_volatility(df)
        drawdown_features = self.calculate_max_drawdown(df)
        consistency_features = self.calculate_consistency(df)
        
        # Merge all features
        print("\n   🔗 Merging all features...")
        features = returns_features
        features = features.merge(volatility_features, on='cnpj', how='left')
        features = features.merge(drawdown_features, on='cnpj', how='left')
        features = features.merge(consistency_features, on='cnpj', how='left')
        
        # Add metadata
        metadata_cols = ['cnpj', 'name', 'management_fee']
        if 'aum_millions' in metadata_df.columns:
            metadata_cols.append('aum_millions')
        
        features = features.merge(
            metadata_df[metadata_cols], 
            on='cnpj', 
            how='left'
        )
        
        print(f"      ✓ Created feature table with {len(features)} funds")
        print(f"      ✓ Feature columns: {list(features.columns)}")
        
        print("\n✓ FEATURE CALCULATION COMPLETE")
        
        return features


# Test
if __name__ == "__main__":
    print("Optimized feature calculator module loaded successfully")