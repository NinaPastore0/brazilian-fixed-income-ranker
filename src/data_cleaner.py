"""
Data Cleaner Module
===================
This file standardizes and validates fund data.
"""

import pandas as pd
import numpy as np
from datetime import datetime

class DataCleaner:
    """
    Cleans and standardizes fund data from various sources.
    """
    
    def __init__(self):
        """Initialize the cleaner with validation rules."""
        self.validation_log = []
    
    def clean_cnpj(self, cnpj_series):
        """
        Standardize CNPJ format (remove dots, dashes, spaces).
        
        Example: "12.345.678/0001-90" becomes "12345678000190"
        
        Args:
            cnpj_series: pandas Series of CNPJ values
            
        Returns:
            Cleaned pandas Series
        """
        print("   🧹 Cleaning CNPJ format...")
        
        # Remove all non-digit characters
        cleaned = cnpj_series.astype(str).str.replace(r'\D', '', regex=True)
        
        # Pad with zeros if needed (CNPJ should be 14 digits)
        cleaned = cleaned.str.zfill(14)
        
        n_cleaned = len(cleaned)
        print(f"      ✓ Standardized {n_cleaned} CNPJs")
        
        return cleaned
    
    def clean_dates(self, date_series, date_format=None):
        """
        Convert dates to standard format.
        
        Args:
            date_series: pandas Series of dates
            date_format: Optional format string (e.g., "%d/%m/%Y" for Brazilian dates)
            
        Returns:
            pandas Series of datetime objects
        """
        print("   📅 Cleaning dates...")
        
        try:
            if date_format:
                cleaned = pd.to_datetime(date_series, format=date_format)
            else:
                cleaned = pd.to_datetime(date_series)
            
            print(f"      ✓ Parsed {len(cleaned)} dates")
            print(f"      ✓ Date range: {cleaned.min()} to {cleaned.max()}")
            
            return cleaned
            
        except Exception as e:
            print(f"      ❌ Error parsing dates: {e}")
            return date_series
    
    def remove_outliers(self, df, column, lower_percentile=1, upper_percentile=99):
        """
        Remove extreme outliers from a column.
        
        Example: If returns are -100% or +1000%, probably a data error.
        
        Args:
            df: DataFrame
            column: Column name to check
            lower_percentile: Remove values below this percentile (default 1%)
            upper_percentile: Remove values above this percentile (default 99%)
            
        Returns:
            DataFrame with outliers removed
        """
        print(f"   🎯 Removing outliers from {column}...")
        
        original_size = len(df)
        
        # Calculate percentile bounds
        lower_bound = df[column].quantile(lower_percentile / 100)
        upper_bound = df[column].quantile(upper_percentile / 100)
        
        # Filter
        df_clean = df[
            (df[column] >= lower_bound) & 
            (df[column] <= upper_bound)
        ].copy()
        
        removed = original_size - len(df_clean)
        print(f"      ✓ Removed {removed} outliers ({removed/original_size*100:.1f}%)")
        print(f"      ✓ Kept values between {lower_bound:.4f} and {upper_bound:.4f}")
        
        return df_clean
    
    def handle_missing_values(self, df, strategy='drop'):
        """
        Deal with missing data.
        
        Args:
            df: DataFrame
            strategy: 'drop' (remove rows) or 'fill' (forward fill)
            
        Returns:
            DataFrame with missing values handled
        """
        print("   🔍 Handling missing values...")
        
        original_size = len(df)
        missing_before = df.isnull().sum().sum()
        
        if missing_before == 0:
            print("      ✓ No missing values found")
            return df
        
        print(f"      ⚠ Found {missing_before} missing values")
        
        if strategy == 'drop':
            df_clean = df.dropna()
            removed = original_size - len(df_clean)
            print(f"      ✓ Dropped {removed} rows with missing values")
        
        elif strategy == 'fill':
            df_clean = df.fillna(method='ffill')
            print(f"      ✓ Forward-filled missing values")
        
        else:
            print(f"      ❌ Unknown strategy: {strategy}")
            df_clean = df
        
        return df_clean
    
    def validate_data_quality(self, df, required_columns):
        """
        Check if data has all required columns and reasonable values.
        
        Args:
            df: DataFrame to validate
            required_columns: List of column names that must exist
            
        Returns:
            Boolean (True if valid, False if problems)
        """
        print("\n   🔎 Validating data quality...")
        
        is_valid = True
        
        # Check required columns exist
        missing_cols = [col for col in required_columns if col not in df.columns]
        if missing_cols:
            print(f"      ❌ Missing columns: {missing_cols}")
            is_valid = False
        else:
            print(f"      ✓ All required columns present")
        
        # Check for empty DataFrame
        if len(df) == 0:
            print(f"      ❌ DataFrame is empty!")
            is_valid = False
        else:
            print(f"      ✓ DataFrame has {len(df)} rows")
        
        # Check for all-null columns
        null_cols = df.columns[df.isnull().all()].tolist()
        if null_cols:
            print(f"      ⚠ Warning: Columns with all nulls: {null_cols}")
        
        return is_valid
    
    def clean_returns_data(self, df):
        """
        Full cleaning pipeline for returns data.
        
        Args:
            df: Raw returns DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        print("\n" + "="*50)
        print("CLEANING RETURNS DATA")
        print("="*50)
        
        df = df.copy()
        
        # Step 1: Validate
        required = ['cnpj', 'date', 'return']
        if not self.validate_data_quality(df, required):
            print("\n❌ Data validation failed!")
            return None
        
        # Step 2: Clean CNPJ
        df['cnpj'] = self.clean_cnpj(df['cnpj'])
        
        # Step 3: Clean dates
        df['date'] = self.clean_dates(df['date'])
        
        # Step 4: Convert return to numeric
        print("   🔢 Converting returns to numeric...")
        df['return'] = pd.to_numeric(df['return'], errors='coerce')
        
        # Step 5: Remove extreme outliers
        df = self.remove_outliers(df, 'return', lower_percentile=0.1, upper_percentile=99.9)
        
        # Step 6: Handle missing values
        df = self.handle_missing_values(df, strategy='drop')
        
        # Step 7: Sort by fund and date
        print("   📊 Sorting data...")
        df = df.sort_values(['cnpj', 'date']).reset_index(drop=True)
        
        print("\n✓ Returns data cleaning complete!")
        print(f"  Final size: {len(df)} rows, {len(df['cnpj'].unique())} unique funds")
        
        return df
    
    def clean_metadata(self, df):
        """
        Full cleaning pipeline for metadata.
        
        Args:
            df: Raw metadata DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        print("\n" + "="*50)
        print("CLEANING METADATA")
        print("="*50)
        
        df = df.copy()
        
        # Validate
        required = ['cnpj', 'name']
        if not self.validate_data_quality(df, required):
            print("\n❌ Data validation failed!")
            return None
        
        # Clean CNPJ
        df['cnpj'] = self.clean_cnpj(df['cnpj'])
        
        # Clean fees (convert to numeric)
        if 'management_fee' in df.columns:
            print("   💰 Cleaning fees...")
            df['management_fee'] = pd.to_numeric(df['management_fee'], errors='coerce')
        
        # Remove duplicates
        print("   🔄 Removing duplicates...")
        original_size = len(df)
        df = df.drop_duplicates(subset=['cnpj'], keep='first')
        removed = original_size - len(df)
        if removed > 0:
            print(f"      ⚠ Removed {removed} duplicate funds")
        
        print("\n✓ Metadata cleaning complete!")
        print(f"  Final size: {len(df)} unique funds")
        
        return df


# Test the cleaner
if __name__ == "__main__":
    print("Data cleaner module loaded successfully")