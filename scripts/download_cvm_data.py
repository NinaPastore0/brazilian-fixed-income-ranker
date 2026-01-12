"""
Automated CVM Data Downloader
Downloads and extracts CVM data automatically
"""

import requests
import os
import zipfile
from datetime import datetime, timedelta
from pathlib import Path

def download_and_extract_cvm(year_month):
    """
    Download CVM file (handles both .zip and .csv) and extract if needed.
    
    Args:
        year_month: Format YYYYMM (e.g., '202501')
    
    Returns:
        Path to extracted CSV file, or None if failed
    """
    base_filename = f'inf_diario_fi_{year_month}'
    csv_path = f'data/raw/{base_filename}.csv'
    
    # Check if CSV already exists
    if os.path.exists(csv_path):
        print(f"✓ {base_filename}.csv already exists, skipping")
        return csv_path
    
    # Create directory if needed
    os.makedirs('data/raw', exist_ok=True)
    
    # Try ZIP first (most common format)
    zip_url = f'https://dados.cvm.gov.br/dados/FI/DOC/INF_DIARIO/DADOS/{base_filename}.zip'
    zip_path = f'data/raw/{base_filename}.zip'
    
    print(f"📥 Downloading {base_filename}...")
    print(f"   Trying: {zip_url}")
    
    try:
        # Download ZIP
        response = requests.get(zip_url, timeout=120)
        response.raise_for_status()
        
        # Save ZIP
        with open(zip_path, 'wb') as f:
            f.write(response.content)
        
        print(f"   ✓ Downloaded ZIP")
        
        # Extract ZIP
        print(f"   📦 Extracting...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall('data/raw')
        
        # Remove ZIP file
        os.remove(zip_path)
        
        print(f"   ✓ Extracted and cleaned up")
        
        # Verify CSV exists
        if os.path.exists(csv_path):
            return csv_path
        else:
            print(f"   ⚠️ Expected CSV not found after extraction")
            return None
            
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404 or e.response.status_code == 403:
            # Try direct CSV (fallback)
            csv_url = f'https://dados.cvm.gov.br/dados/FI/DOC/INF_DIARIO/DADOS/{base_filename}.csv'
            print(f"   ZIP not found, trying CSV: {csv_url}")
            
            try:
                response = requests.get(csv_url, timeout=120)
                response.raise_for_status()
                
                with open(csv_path, 'wb') as f:
                    f.write(response.content)
                
                print(f"   ✓ Downloaded CSV directly")
                return csv_path
                
            except Exception as e2:
                print(f"   ❌ File not available (this month may not be published yet)")
                return None
        else:
            print(f"   ❌ Error: {e}")
            return None
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return None

def get_available_months(lookback_months=18):
    """
    Generate list of year-months to try downloading.
    Goes back from January 2025.
    
    Args:
        lookback_months: How many months to look back
    
    Returns:
        List of YYYYMM strings
    """
    months = []
    
    # Start from January 2025 (latest available as of now)
    start = datetime(2025, 1, 1)
    
    for i in range(lookback_months):
        # Go backwards month by month
        target = start - timedelta(days=30 * i)
        year_month = target.strftime('%Y%m')
        months.append(year_month)
    
    return months

def download_available_data():
    """
    Download all available CVM data.
    """
    print("\n" + "="*70)
    print("AUTOMATED CVM DATA DOWNLOAD")
    print("="*70 + "\n")
    
    # Get list of months to try
    months = get_available_months(18)  # Try last 18 months
    
    print(f"Will attempt to download {len(months)} months of data")
    print(f"Range: {months[0]} (newest) to {months[-1]} (oldest)\n")
    
    downloaded = []
    
    for i, year_month in enumerate(months, 1):
        print(f"\n[{i}/{len(months)}] Attempting {year_month}...")
        
        filepath = download_and_extract_cvm(year_month)
        if filepath:
            downloaded.append(filepath)
        
        # Small delay to be nice to CVM servers
        import time
        time.sleep(0.5)
    
    print("\n" + "="*70)
    print("✅ DOWNLOAD COMPLETE")
    print("="*70)
    print(f"   Successfully downloaded: {len(downloaded)} files")
    
    if downloaded:
        print("\n📁 Downloaded files:")
        for f in downloaded:
            print(f"   ✓ {f}")
    else:
        print("\n⚠️  No new files were downloaded")
        print("   This might mean:")
        print("   - All files already exist locally")
        print("   - CVM hasn't published recent months yet")
    
    return downloaded

def main():
    """Main function."""
    files = download_available_data()
    
    if files:
        print("\n🚀 Next step: Run 'python scripts/load_cvm_data.py'")
    else:
        print("\n💡 If you already have files, run: python scripts/load_cvm_data.py")

if __name__ == "__main__":
    main()