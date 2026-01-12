"""
Generate realistic sample data for testing the pipeline.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

# Seed for reproducibility
np.random.seed(42)

print("🔧 Generating sample data...\n")

# Create sample funds
funds = [
    {"cnpj": "12345678000190", "name": "Itaú Renda Fixa", "category": "Renda Fixa", "management_fee": 0.5, "aum_millions": 850},
    {"cnpj": "98765432000101", "name": "BTG Conservador", "category": "Renda Fixa", "management_fee": 0.6, "aum_millions": 1200},
    {"cnpj": "11111111000111", "name": "Bradesco DI", "category": "Renda Fixa", "management_fee": 0.8, "aum_millions": 600},
    {"cnpj": "22222222000122", "name": "Santander RF", "category": "Renda Fixa", "management_fee": 0.7, "aum_millions": 900},
    {"cnpj": "33333333000133", "name": "XP Crédito", "category": "Renda Fixa", "management_fee": 1.2, "aum_millions": 400},
    {"cnpj": "44444444000144", "name": "BB Renda Fixa", "category": "Renda Fixa", "management_fee": 0.9, "aum_millions": 750},
    {"cnpj": "55555555000155", "name": "Caixa Estável", "category": "Renda Fixa", "management_fee": 0.6, "aum_millions": 500},
    {"cnpj": "66666666000166", "name": "Safra DI Plus", "category": "Renda Fixa", "management_fee": 1.0, "aum_millions": 300},
    {"cnpj": "77777777000177", "name": "Modal RF", "category": "Renda Fixa", "management_fee": 1.1, "aum_millions": 200},
    {"cnpj": "88888888000188", "name": "Verde RF", "category": "Renda Fixa", "management_fee": 1.3, "aum_millions": 150},
]

# Generate 18 months of daily returns
start_date = datetime(2023, 7, 1)
end_date = datetime(2025, 1, 1)
dates = pd.date_range(start_date, end_date, freq='D')

returns_data = []

print("📊 Generating returns for 10 funds over 18 months...")

for fund in funds:
    # Each fund has slightly different characteristics
    base_return = np.random.uniform(0.0002, 0.0004)  # Daily ~0.03% (9% annual)
    volatility = np.random.uniform(0.0001, 0.0003)   # Daily vol
    
    for date in dates:
        # Generate realistic return
        daily_return = np.random.normal(base_return, volatility)
        
        # Simulate occasional small drawdowns
        if np.random.random() < 0.05:  # 5% chance of bad day
            daily_return *= -1
        
        returns_data.append({
            'cnpj': fund['cnpj'],
            'date': date.strftime('%Y-%m-%d'),
            'return': round(daily_return, 6),
            'nav': 100
        })

# Create DataFrames
metadata_df = pd.DataFrame(funds)
returns_df = pd.DataFrame(returns_data)

# Save to data/raw/
os.makedirs('data/raw', exist_ok=True)

metadata_df.to_csv('data/raw/fund_metadata.csv', index=False)
returns_df.to_csv('data/raw/fund_returns.csv', index=False)

print("\n✅ Sample data generated successfully!")
print(f"   📁 {len(metadata_df)} funds")
print(f"   📁 {len(returns_df)} return observations")
print(f"   📅 Date range: {returns_df['date'].min()} to {returns_df['date'].max()}")
print("\n💾 Files saved to data/raw/:")
print("   - fund_metadata.csv")
print("   - fund_returns.csv")
print("\n🚀 You can now run: python -m src.pipeline")