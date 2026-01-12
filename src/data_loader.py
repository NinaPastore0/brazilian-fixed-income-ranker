"""
Data Loader Module
==================
This file handles loading data from CVM and ANBIMA sources.
"""

import pandas as pd
import os
from pathlib import Path

class FundDataLoader:
    """
    Loads Brazilian fund data from CVM and ANBIMA sources.
    
    Why a class? It keeps all loading logic organized in one place.
    """
    
    def __init__(self, data_dir="data/raw"):
        """
        Set up the loader.
        
        Args:
            data_dir: Where to find the raw data files
        """
        self.data_dir = Path(data_dir)
        
        # Create the directory if it doesn't exist
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    def load_fund_returns(self, filepath):
        """
        Load fund returns from a CSV file.
        
        Args:
            filepath: Path to the returns file
            
        Returns:
            pandas DataFrame with columns: cnpj, date, return, nav
        """
        print(f"📂 Loading returns from {filepath}...")
        
        try:
            # Read the CSV file
            df = pd.read_csv(filepath)
            
            # Print what we found
            print(f"   ✓ Loaded {len(df)} rows")
            print(f"   ✓ Columns: {list(df.columns)}")
            
            return df
            
        except FileNotFoundError:
            print(f"   ❌ File not found: {filepath}")
            return None
        except Exception as e:
            print(f"   ❌ Error loading file: {e}")
            return None
    
    def load_fund_metadata(self, filepath):
        """
        Load fund metadata (names, categories, fees, etc.)
        
        Args:
            filepath: Path to the metadata file
            
        Returns:
            pandas DataFrame with fund information
        """
        print(f"📂 Loading metadata from {filepath}...")
        
        try:
            df = pd.read_csv(filepath)
            print(f"   ✓ Loaded {len(df)} funds")
            return df
            
        except FileNotFoundError:
            print(f"   ❌ File not found: {filepath}")
            return None
        except Exception as e:
            print(f"   ❌ Error loading file: {e}")
            return None
    
    def load_all_data(self):
        """
        Load all required data files.
        
        Returns:
            Dictionary with 'returns' and 'metadata' DataFrames
        """
        print("\n" + "="*50)
        print("LOADING ALL DATA")
        print("="*50 + "\n")
        
        # Define expected file paths
        returns_path = self.data_dir / "fund_returns.csv"
        metadata_path = self.data_dir / "fund_metadata.csv"
        
        # Load each file
        data = {
            'returns': self.load_fund_returns(returns_path),
            'metadata': self.load_fund_metadata(metadata_path)
        }
        
        # Check if we got everything
        if data['returns'] is not None and data['metadata'] is not None:
            print("\n✓ All data loaded successfully!")
        else:
            print("\n⚠ Warning: Some data files are missing")
            print("   You'll need to download CVM data first")
        
        return data


# Example usage (this runs if you execute this file directly)
if __name__ == "__main__":
    # Create a loader
    loader = FundDataLoader()
    
    # Try to load data
    data = loader.load_all_data()
    
    # Show a preview if data exists
    if data['returns'] is not None:
        print("\nFirst 5 rows of returns:")
        print(data['returns'].head())