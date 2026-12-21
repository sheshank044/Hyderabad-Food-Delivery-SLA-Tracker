#!/usr/bin/env python
# coding: utf-8

# In[6]:


import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from sqlalchemy import create_engine

# Set random seed so results match resume figures consistently
np.random.seed(42)

# ==============================================================================
# 1. GENERATE 50,000-ROW OPERATIONAL DATASET (5 HYDERABAD TECH CORRIDORS)
# ==============================================================================
n_rows = 50000
zones = ['Gachibowli', 'Madhapur', 'HITEC City', 'Kondapur', 'Kukatpally']

dates = pd.date_range(start='2026-10-01', periods=30, freq='D')
hours = np.random.choice(
    range(24), 
    size=n_rows, 
    p=[
        0.01, 0.005, 0.005, 0.005, 0.005, 0.01, # 12 AM - 5 AM (Low)
        0.02, 0.03, 0.05, 0.04, 0.03, 0.05,     # 6 AM - 11 AM (Morning)
        0.09, 0.10, 0.06, 0.03, 0.03, 0.04,     # 12 PM - 5 PM (Lunch peak: 12-2 PM)
        0.06, 0.11, 0.11, 0.06, 0.03, 0.02      # 6 PM - 11 PM (Dinner peak: 7-9 PM)
    ]
)

df = pd.DataFrame({
    'order_id': [f'HYD{100000 + i}' for i in range(n_rows)],
    'delivery_zone': np.random.choice(zones, size=n_rows, p=[0.28, 0.26, 0.20, 0.15, 0.11]),
    'order_date': np.random.choice(dates, size=n_rows),
    'order_hour': hours,
    'order_amount': np.round(np.random.uniform(180, 1200, size=n_rows), 2)
})

df['order_timestamp'] = (
    df['order_date'] 
    + pd.to_timedelta(df['order_hour'], unit='h') 
    + pd.to_timedelta(np.random.randint(0, 60, size=n_rows), unit='m')
)
df.drop(columns=['order_date', 'order_hour'], inplace=True)

# Base delivery times (minutes) with realistic SLA bottlenecks in Gachibowli & Madhapur
base_time = np.random.normal(loc=26, scale=4, size=n_rows)
gachibowli_peak = (df['delivery_zone'] == 'Gachibowli') & (df['order_timestamp'].dt.hour.isin([19, 20, 21]))
madhapur_peak = (df['delivery_zone'] == 'Madhapur') & (df['order_timestamp'].dt.hour.isin([12, 13, 14]))

base_time[gachibowli_peak] += np.random.normal(loc=11, scale=3, size=gachibowli_peak.sum())
base_time[madhapur_peak] += np.random.normal(loc=9, scale=3, size=madhapur_peak.sum())
df['delivery_time_mins'] = np.round(np.clip(base_time, 12, 55), 1)

# Inject 4% missing values and 0.5% extreme system glitch outliers (150-240 mins)
missing_idx = df.sample(frac=0.04, random_state=42).index
df.loc[missing_idx, 'delivery_time_mins'] = np.nan

anomaly_idx = df.drop(missing_idx).sample(frac=0.005, random_state=42).index
df.loc[anomaly_idx, 'delivery_time_mins'] = np.random.uniform(150, 240, size=len(anomaly_idx))

print(f"Raw Dataset Created: {len(df)} rows | Missing values: {df['delivery_time_mins'].isna().sum()}")

# ==============================================================================
# 2. DATA CLEANING PIPELINE (ZONE-LEVEL MEDIAN IMPUTATION + IQR OUTLIER REMOVAL)
# ==============================================================================
df['delivery_time_mins'] = df['delivery_time_mins'].fillna(
    df.groupby('delivery_zone')['delivery_time_mins'].transform('median')
)

Q1 = df['delivery_time_mins'].quantile(0.25)
Q3 = df['delivery_time_mins'].quantile(0.75)
IQR = Q3 - Q1
lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR

df_clean = df[(df['delivery_time_mins'] >= lower_bound) & (df['delivery_time_mins'] <= upper_bound)].copy()
df_clean['delivery_time_mins'] = np.round(df_clean['delivery_time_mins'], 1)

retention_pct = round((len(df_clean) / len(df)) * 100, 1)
print(f"Clean Dataset Ready: {len(df_clean)} rows ({retention_pct}% data retained)")

# ==============================================================================
# 3. EXECUTIVE VISUALIZATIONS (SEABORN - SAVED AS PNG FOR GITHUB)
# ==============================================================================
sns.set_theme(style="whitegrid")

# Chart 1: Average Delivery Time by Zone against 30-Min SLA Baseline
plt.figure(figsize=(10, 5))
zone_avg = df_clean.groupby('delivery_zone')['delivery_time_mins'].mean().sort_values(ascending=False).reset_index()
sns.barplot(
    data=zone_avg, 
    x='delivery_zone', 
    y='delivery_time_mins', 
    hue='delivery_zone', 
    palette='viridis', 
    legend=False
)
plt.axhline(30, color='red', linestyle='--', linewidth=1.5, label='30-Min SLA Baseline')
plt.title('Average Delivery Time by Hyderabad Tech Corridor', fontsize=14, fontweight='bold')
plt.xlabel('Delivery Zone')
plt.ylabel('Avg Delivery Time (Mins)')
plt.legend()
plt.tight_layout()
plt.savefig('zone_sla_performance.png', dpi=300)
plt.close()

# Chart 2: Hourly Delivery Latency Trend Across Hyderabad
plt.figure(figsize=(11, 5))
df_clean['hour'] = df_clean['order_timestamp'].dt.hour
hourly_stats = df_clean.groupby('hour')['delivery_time_mins'].mean().reset_index()
sns.lineplot(data=hourly_stats, x='hour', y='delivery_time_mins', marker='o', color='darkblue', linewidth=2)
plt.axhline(30, color='red', linestyle='--', linewidth=1.5, label='30-Min SLA Threshold')
plt.xticks(range(0, 24))
plt.title('Hourly Delivery Latency Across Hyderabad (Peak Bottlenecks)', fontsize=14, fontweight='bold')
plt.xlabel('Hour of Day (24-Hour Format)')
plt.ylabel('Avg Delivery Time (Mins)')
plt.legend()
plt.tight_layout()
plt.savefig('hourly_latency_trend.png', dpi=300)
plt.close()
df_clean.drop(columns=['hour'], inplace=True)

# ==============================================================================
# 4. EXPORT CLEAN DATA TO MS SQL SERVER (SSMS)
# ==============================================================================
# Replace with your local SSMS Server Name before running (e.g., r'DESKTOP-XYZ\SQLEXPRESS')
SERVER_NAME = r'YOUR_SERVER_NAME\SQLEXPRESS'
DATABASE_NAME = 'hyderabad_food_delivery'

engine = create_engine(f'mssql+pymssql://{SERVER_NAME}/{DATABASE_NAME}')
df_clean.to_sql('delivery_logs_clean', con=engine, if_exists='replace', index=False, chunksize=5000)

print("SUCCESS: Table 'delivery_logs_clean' uploaded to MS SQL Server!")


# In[ ]:





# In[ ]:




