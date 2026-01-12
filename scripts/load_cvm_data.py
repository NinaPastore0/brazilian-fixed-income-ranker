"""
Load CVM data and convert to pipeline format
Handles single or multiple monthly files
"""

import pandas as pd
import numpy as np
import os
import glob

def load_all_cvm_files():
    """
    Load all CVM files from data/raw/ directory.
    Combines multiple months if available.
    """
    print("🔧 Loading CVM data...\n")
    
    # Find all CVM files
    pattern = 'data/raw/inf_diario_fi_*.csv'
    files = sorted(glob.glob(pattern))
    
    if not files:
        print("❌ No CVM files found in data/raw/")
        print("   Run 'python scripts/download_cvm_data.py' first")
        return None
    
    print(f"📂 Found {len(files)} CVM file(s):")
    for f in files:
        print(f"   - {os.path.basename(f)}")
    
    # Load and combine all files
    dfs = []
    for file in files:
        print(f"\n📂 Reading {os.path.basename(file)}...")
        try:
            df = pd.read_csv(
                file,
                sep=';',
                dtype={'CNPJ_FUNDO_CLASSE': str},
                low_memory=False  # Suppress warning
            )
            print(f"   ✓ Loaded {len(df)} rows")
            dfs.append(df)
        except Exception as e:
            print(f"   ❌ Error loading {file}: {e}")
    
    if not dfs:
        print("❌ No files could be loaded")
        return None
    
    # Combine all months
    print(f"\n🔗 Combining {len(dfs)} file(s)...")
    df = pd.concat(dfs, ignore_index=True)
    
    print(f"   ✓ Total rows: {len(df)}")
    print(f"   ✓ Unique funds: {df['CNPJ_FUNDO_CLASSE'].nunique()}")
    print(f"   ✓ Date range: {df['DT_COMPTC'].min()} to {df['DT_COMPTC'].max()}")
    
    return df

def convert_to_pipeline_format(df):
    """
    Convert CVM format to our pipeline format.
    """
    print("\n🔄 Converting to pipeline format...")
    
    # Rename columns
    df_returns = df.rename(columns={
        'CNPJ_FUNDO_CLASSE': 'cnpj',
        'DT_COMPTC': 'date',
        'VL_QUOTA': 'nav',
        'VL_PATRIM_LIQ': 'aum'
    })
    
    # Keep only needed columns
    df_returns = df_returns[['cnpj', 'date', 'nav', 'aum']].copy()
    
    # Remove rows with missing NAV (can't calculate returns)
    df_returns = df_returns.dropna(subset=['nav'])
    
    # Sort by fund and date
    df_returns = df_returns.sort_values(['cnpj', 'date'])
    
    # Calculate daily returns from NAV changes
    print("   📈 Calculating daily returns from NAV...")
    df_returns['return'] = df_returns.groupby('cnpj')['nav'].pct_change()
    
    # Remove first return for each fund (it's NaN)
    df_returns = df_returns.dropna(subset=['return'])
    
    print(f"   ✓ Calculated {len(df_returns)} return observations")
    
    return df_returns

def create_metadata(df_returns):
    """
    Create metadata from returns data.
    """
    print("\n📋 Creating metadata...")
    
    # Get most recent AUM for each fund
    metadata = df_returns.groupby('cnpj').agg({
        'aum': 'last'
    }).reset_index()
    
    # Convert AUM to millions
    metadata['aum_millions'] = metadata['aum'] / 1_000_000
    
    # Create placeholder fund names
    metadata['name'] = 'Fund ' + metadata['cnpj'].str[:8]
    
    # Add placeholder category and fees
    metadata['category'] = 'Renda Fixa'
    metadata['management_fee'] = 1.0
    
    # Keep only needed columns
    metadata = metadata[['cnpj', 'name', 'category', 'management_fee', 'aum_millions']]
    
    print(f"   ✓ Created metadata for {len(metadata)} funds")
    
    return metadata

def save_pipeline_data(df_returns, metadata):
    """
    Save converted data for pipeline.
    """
    print("\n💾 Saving converted files...")
    
    # Remove old files if they exist
    for old_file in ['data/raw/fund_returns.csv', 'data/raw/fund_metadata.csv']:
        if os.path.exists(old_file):
            os.remove(old_file)
    
    # Save new data
    df_returns[['cnpj', 'date', 'return', 'nav']].to_csv(
        'data/raw/fund_returns.csv',
        index=False
    )
    
    metadata.to_csv(
        'data/raw/fund_metadata.csv',
        index=False
    )
    
    print(f"   ✓ Saved fund_returns.csv ({len(df_returns)} rows)")
    print(f"   ✓ Saved fund_metadata.csv ({len(metadata)} funds)")

def print_summary(df_returns, metadata):
    """
    Print summary statistics.
    """
    print("\n📊 Summary Statistics:")
    print(f"   Funds: {len(metadata)}")
    print(f"   Date range: {df_returns['date'].min()} to {df_returns['date'].max()}")
    print(f"   Trading days: {df_returns['date'].nunique()}")
    print(f"   Total observations: {len(df_returns)}")
    
    # Calculate average return safely
    mean_return = df_returns['return'].mean()
    if not np.isnan(mean_return) and not np.isinf(mean_return):
        print(f"   Average daily return: {mean_return*100:.4f}%")
    
    print(f"   Median AUM: R${metadata['aum_millions'].median():.1f}M")

def main():
    """Main conversion process."""
    
    # Load all CVM files
    df = load_all_cvm_files()
    if df is None:
        return
    
    # Convert to pipeline format
    df_returns = convert_to_pipeline_format(df)
    
    # Create metadata
    metadata = create_metadata(df_returns)
    
    # Save
    save_pipeline_data(df_returns, metadata)
    
    # Print summary
    print_summary(df_returns, metadata)
    
    print("\n✅ Conversion complete!")
    print("🚀 You can now run: python -m src.pipeline")

if __name__ == "__main__":
    main()