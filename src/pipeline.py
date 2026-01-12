"""
Main Pipeline
=============
Orchestrates the entire ranking process.
"""

import pandas as pd
from datetime import datetime
import sys
import os

from src.data_loader import FundDataLoader
from src.data_cleaner import DataCleaner
from src.filters import FundFilter
from src.features import FeatureCalculator
from src.scoring import FundScorer
from src.guardrails import Guardrails

class RankingPipeline:
    """
    Main pipeline that runs all steps in sequence.
    """
    
    def __init__(self):
        """Initialize all components."""
        print("\n" + "="*70)
        print(" BRAZILIAN FIXED INCOME FUND RANKING SYSTEM")
        print("="*70)
        
        self.loader = FundDataLoader()
        self.cleaner = DataCleaner()
        self.filter = FundFilter()
        self.calculator = FeatureCalculator()
        self.scorer = FundScorer()
        self.guardrails = Guardrails()
    
    def run(self, output_dir="outputs"):
        """
        Run the complete pipeline.
        
        Args:
            output_dir: Where to save results
            
        Returns:
            Dictionary with results for each profile
        """
        start_time = datetime.now()
        print(f"\n🚀 Pipeline started at {start_time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        try:
            # Step 1: Load data
            print("\n" + "="*70)
            print("STEP 1: LOADING DATA")
            print("="*70)
            data = self.loader.load_all_data()
            
            if data['returns'] is None or data['metadata'] is None:
                print("\n❌ Cannot proceed without data!")
                print("   Please add data files to data/raw/:")
                print("   - fund_returns.csv")
                print("   - fund_metadata.csv")
                return None
            
            # Step 2: Clean data
            print("\n" + "="*70)
            print("STEP 2: CLEANING DATA")
            print("="*70)
            returns_clean = self.cleaner.clean_returns_data(data['returns'])
            metadata_clean = self.cleaner.clean_metadata(data['metadata'])
            
            if returns_clean is None or metadata_clean is None:
                print("\n❌ Data cleaning failed!")
                return None
            
            # Step 3: Apply filters
            print("\n" + "="*70)
            print("STEP 3: APPLYING FILTERS")
            print("="*70)
            returns_filtered, metadata_filtered = self.filter.apply_all_filters(
                returns_clean, metadata_clean
            )
            
            # Step 4: Calculate features
            print("\n" + "="*70)
            print("STEP 4: CALCULATING FEATURES")
            print("="*70)
            features = self.calculator.calculate_all_features(
                returns_filtered, metadata_filtered
            )
            
            # Step 5: Calculate scores
            print("\n" + "="*70)
            print("STEP 5: CALCULATING SCORES")
            print("="*70)
            scored = self.scorer.score_all_profiles(features)
            
            # Step 6: Apply guardrails
            print("\n" + "="*70)
            print("STEP 6: APPLYING GUARDRAILS")
            print("="*70)
            scored = self.guardrails.apply_all_guardrails(scored)
            
            # Step 7: Generate top 5 lists
            print("\n" + "="*70)
            print("STEP 7: GENERATING TOP 5 LISTS")
            print("="*70)
            results = self.generate_top_5_lists(scored, output_dir)
            
            # Done!
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            print("\n" + "="*70)
            print(f"✅ PIPELINE COMPLETE!")
            print(f"   Duration: {duration:.1f} seconds")
            print(f"   Results saved to: {output_dir}/")
            print("="*70 + "\n")
            
            return results
            
        except Exception as e:
            print(f"\n❌ Pipeline failed with error:")
            print(f"   {str(e)}")
            import traceback
            traceback.print_exc()
            return None
    
    def generate_top_5_lists(self, df, output_dir):
        """
        Generate and save top 5 lists for each profile.
        
        Args:
            df: DataFrame with scores
            output_dir: Where to save files
            
        Returns:
            Dictionary with top 5 DataFrames
        """
        os.makedirs(output_dir, exist_ok=True)
        
        results = {}
        
        # For each profile
        for profile in ['conservative', 'balanced', 'aggressive']:
            score_col = f'score_{profile}'
            
            if score_col not in df.columns:
                continue
            
            # Get top 5
            top_5 = df.nlargest(5, score_col)[[
                'cnpj', 'name', score_col, 
                'return_365d', 'max_drawdown', 'volatility',
                'management_fee', 'hit_rate'
            ]].copy()
            
            # Rename score column
            top_5 = top_5.rename(columns={score_col: 'score'})
            
            # Round numbers for readability
            top_5['score'] = top_5['score'].round(1)
            if 'return_365d' in top_5.columns:
                top_5['return_365d'] = (top_5['return_365d'] * 100).round(2)
            if 'max_drawdown' in top_5.columns:
                top_5['max_drawdown'] = (top_5['max_drawdown'] * 100).round(2)
            if 'volatility' in top_5.columns:
                top_5['volatility'] = (top_5['volatility'] * 100).round(2)
            if 'hit_rate' in top_5.columns:
                top_5['hit_rate'] = (top_5['hit_rate'] * 100).round(1)
            
            # Save to CSV
            output_path = f"{output_dir}/top5_{profile}.csv"
            top_5.to_csv(output_path, index=False)
            
            print(f"\n   📄 {profile.upper()} Profile - Top 5:")
            print(f"      Saved to: {output_path}")
            print(top_5.to_string(index=False))
            
            results[profile] = top_5
        
        return results


def main():
    """
    Main entry point.
    """
    pipeline = RankingPipeline()
    results = pipeline.run()
    
    if results:
        print("\n✅ All done! Check the outputs/ folder for your top 5 lists.")
    else:
        print("\n❌ Pipeline failed. Check errors above.")
        sys.exit(1)


if __name__ == "__main__":
    main()