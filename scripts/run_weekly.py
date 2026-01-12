"""
Weekly Automation Script
Runs the complete pipeline: download → convert → rank
"""

import subprocess
import sys
from datetime import datetime

def run_command(command, description):
    """
    Run a shell command and display results.
    
    Args:
        command: The command to run
        description: What this step does (for display)
    
    Returns:
        True if successful, False if failed
    """
    print(f"\n{'='*70}")
    print(f"{description}")
    print(f"{'='*70}\n")
    
    try:
        # Run the command
        result = subprocess.run(
            command,
            shell=True,
            check=True,
            text=True
        )
        print(f"\n✓ {description} completed successfully!")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"\n❌ {description} failed with error code {e.returncode}")
        return False

def main():
    """Run the complete weekly pipeline."""
    
    start_time = datetime.now()
    
    print("\n" + "="*70)
    print("WEEKLY FUND RANKING AUTOMATION")
    print(f"Started: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70)
    
    # Step 1: Download latest CVM data
    print("\n📥 STEP 1: Downloading CVM data...")
    if not run_command(
        "python scripts/download_cvm_data.py",
        "Download CVM Data"
    ):
        print("\n❌ PIPELINE FAILED at download step")
        sys.exit(1)
    
    # Step 2: Convert CVM data to pipeline format
    print("\n🔄 STEP 2: Converting data...")
    if not run_command(
        "python scripts/load_cvm_data.py",
        "Convert CVM Data"
    ):
        print("\n❌ PIPELINE FAILED at conversion step")
        sys.exit(1)
    
    # Step 3: Run the ranking pipeline
    print("\n🎯 STEP 3: Ranking funds...")
    if not run_command(
        "python -m src.pipeline",
        "Run Ranking Pipeline"
    ):
        print("\n❌ PIPELINE FAILED at ranking step")
        sys.exit(1)
    
    # Success!
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds() / 60
    
    print("\n" + "="*70)
    print("✅ WEEKLY PIPELINE COMPLETED SUCCESSFULLY!")
    print("="*70)
    print(f"   Started:  {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"   Finished: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"   Duration: {duration:.1f} minutes")
    print("="*70)
    
    print("\n📊 Results available at:")
    print("   - outputs/top5_conservative.csv")
    print("   - outputs/top5_balanced.csv")
    print("   - outputs/top5_aggressive.csv\n")

if __name__ == "__main__":
    main()