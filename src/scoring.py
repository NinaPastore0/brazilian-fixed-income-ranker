"""
Scoring Module
==============
Converts features into percentile ranks and calculates weighted scores.
"""

import pandas as pd
import numpy as np
import yaml

class FundScorer:
    """
    Scores funds using percentile ranks and weighted averages.
    """
    
    def __init__(self, config_path="config/profiles.yaml"):
        """
        Load scoring configuration.
        
        Args:
            config_path: Path to profiles config
        """
        print(f"📋 Loading profiles from {config_path}")
        
        with open(config_path, 'r') as f:
            self.profiles = yaml.safe_load(f)
        
        print(f"   ✓ Loaded {len(self.profiles)} profiles")
    
    def to_percentile(self, series, higher_is_better=True):
        """
        Convert a numeric series to percentile ranks (0-100).
        
        Args:
            series: pandas Series of values
            higher_is_better: If True, higher values get higher percentiles
            
        Returns:
            Series of percentile ranks
        """
        # Rank the values
        ranks = series.rank(method='average', na_option='keep')
        
        # Convert to percentiles
        percentiles = (ranks / ranks.max()) * 100
        
        # If lower is better, invert
        if not higher_is_better:
            percentiles = 100 - percentiles
        
        return percentiles
    
    def calculate_percentiles(self, df):
        """
        Calculate percentile ranks for all scoring features.
        
        Args:
            df: DataFrame with features
            
        Returns:
            DataFrame with percentile columns added
        """
        print("\n   📊 Converting features to percentiles...")
        
        df = df.copy()
        
        # Higher is better
        if 'return_365d' in df.columns:
            df['pct_returns'] = self.to_percentile(df['return_365d'], higher_is_better=True)
        
        if 'hit_rate' in df.columns:
            df['pct_consistency'] = self.to_percentile(df['hit_rate'], higher_is_better=True)
        
        # Lower is better (invert)
        if 'volatility' in df.columns:
            df['pct_low_volatility'] = self.to_percentile(df['volatility'], higher_is_better=False)
        
        if 'max_drawdown' in df.columns:
            df['pct_low_drawdown'] = self.to_percentile(df['max_drawdown'], higher_is_better=False)
        
        if 'management_fee' in df.columns:
            df['pct_low_fees'] = self.to_percentile(df['management_fee'], higher_is_better=False)
        
        # Liquidity placeholder
        df['pct_liquidity'] = 50
        
        print(f"      ✓ Calculated percentiles for {len(df)} funds")
        
        return df
    
    def calculate_score_for_profile(self, df, profile_name):
        """
        Calculate weighted score for a specific customer profile.
        
        Args:
            df: DataFrame with percentile columns
            profile_name: Name of profile (e.g., 'conservative')
            
        Returns:
            DataFrame with score column added
        """
        print(f"\n   🎯 Calculating scores for profile: {profile_name}")
        
        if profile_name not in self.profiles:
            print(f"      ❌ Profile '{profile_name}' not found!")
            return df
        
        profile = self.profiles[profile_name]
        weights = profile['weights']
        
        df = df.copy()
        
        # Initialize score
        df[f'score_{profile_name}'] = 0.0
        
        # Add each weighted component
        if weights.get('returns', 0) > 0 and 'pct_returns' in df.columns:
            df[f'score_{profile_name}'] += weights['returns'] * df['pct_returns']
        
        if weights.get('low_drawdown', 0) > 0 and 'pct_low_drawdown' in df.columns:
            df[f'score_{profile_name}'] += weights['low_drawdown'] * df['pct_low_drawdown']
        
        if weights.get('low_volatility', 0) > 0 and 'pct_low_volatility' in df.columns:
            df[f'score_{profile_name}'] += weights['low_volatility'] * df['pct_low_volatility']
        
        if weights.get('consistency', 0) > 0 and 'pct_consistency' in df.columns:
            df[f'score_{profile_name}'] += weights['consistency'] * df['pct_consistency']
        
        if weights.get('low_fees', 0) > 0 and 'pct_low_fees' in df.columns:
            df[f'score_{profile_name}'] += weights['low_fees'] * df['pct_low_fees']
        
        if weights.get('liquidity', 0) > 0 and 'pct_liquidity' in df.columns:
            df[f'score_{profile_name}'] += weights['liquidity'] * df['pct_liquidity']
        
        print(f"      ✓ Scores calculated (range: {df[f'score_{profile_name}'].min():.1f} to {df[f'score_{profile_name}'].max():.1f})")
        
        return df
    
    def score_all_profiles(self, df):
        """
        Calculate scores for all customer profiles.
        
        Args:
            df: DataFrame with features
            
        Returns:
            DataFrame with score columns for each profile
        """
        print("\n" + "="*50)
        print("CALCULATING SCORES")
        print("="*50)
        
        # First convert features to percentiles
        df = self.calculate_percentiles(df)
        
        # Then calculate scores for each profile
        for profile_name in self.profiles.keys():
            df = self.calculate_score_for_profile(df, profile_name)
        
        print("\n✓ SCORING COMPLETE")
        
        return df


# Test
if __name__ == "__main__":
    print("Scoring module loaded successfully")