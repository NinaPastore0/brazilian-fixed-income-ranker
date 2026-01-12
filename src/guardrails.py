"""
Guardrails Module
=================
Applies common-sense checks after scoring.
"""

import pandas as pd

class Guardrails:
    """
    Applies post-scoring checks to prevent obvious mistakes.
    """
    
    def __init__(self):
        """Initialize guardrails."""
        pass
    
    def check_diversity(self, top_funds, max_same_manager=2):
        """
        Ensure top funds aren't all from the same manager.
        
        Args:
            top_funds: DataFrame of top-ranked funds
            max_same_manager: Maximum funds from same manager
            
        Returns:
            DataFrame with diversity check applied
        """
        print(f"\n   🔍 Checking diversity (max {max_same_manager} per manager)...")
        
        # This is a placeholder - would need actual manager data
        print("      ⚠ Manager diversity check not implemented (need manager data)")
        
        return top_funds
    
    def flag_small_funds(self, df, min_aum=100):
        """
        Flag funds that are too small despite scoring well.
        
        Args:
            df: DataFrame with scores and AUM
            min_aum: Minimum AUM in millions
            
        Returns:
            DataFrame with warning flags added
        """
        print(f"\n   ⚠ Flagging small funds (< R${min_aum}M)...")
        
        if 'aum_millions' in df.columns:
            df['small_fund_warning'] = df['aum_millions'] < min_aum
            n_flagged = df['small_fund_warning'].sum()
            print(f"      ✓ Flagged {n_flagged} small funds")
        else:
            print("      ⚠ AUM data not available")
            df['small_fund_warning'] = False
        
        return df
    
    def apply_all_guardrails(self, df):
        """
        Apply all guardrail checks.
        
        Args:
            df: DataFrame with scores
            
        Returns:
            DataFrame with checks applied
        """
        print("\n" + "="*50)
        print("APPLYING GUARDRAILS")
        print("="*50)
        
        df = self.flag_small_funds(df)
        
        print("\n✓ GUARDRAILS COMPLETE")
        
        return df


# Test
if __name__ == "__main__":
    print("Guardrails module loaded successfully")