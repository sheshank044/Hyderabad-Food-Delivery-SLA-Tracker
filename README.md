Hyderabad Food Delivery Operational Performance & SLA Tracker


Business Question

Where and when do 30-minute Service Level Agreement (SLA) breaches occur across five major Hyderabad tech corridors (Gachibowli, Madhapur, HITEC City, Kondapur, and Kukatpally), and how can rider capacity be rebalanced during peak rush windows without adding headcount?

Dataset & Tools

• Dataset: 50,000-row synthetic operational delivery dataset modeled across 5 Hyderabad tech corridors, including simulated rush-hour surges, 4% missing values, and 0.5% extreme latency anomalies. Delays were deliberately added to Gachibowli (7–9 PM) and Madhapur (12–2 PM) when generating the data—the goal of the project is to demonstrate that Python, SQL, and Power BI can isolate and quantify these bottleneck patterns, rather than claiming a real-world discovery.
• Tech Stack: Python (Pandas, NumPy, Matplotlib, Seaborn), MS SQL Server (SSMS, T-SQL), SQLAlchemy, pymssql, and Power BI Desktop (DAX, Power Query).

Steps Taken

1. Data Cleaning (Python): Applied zone-level median imputation to fill missing delivery times and IQR filtering to remove extreme outliers, retaining 47,782 valid operational records (95.6%).
2. Database & T-SQL Querying (MS SQL Server): Loaded cleaned logs into delivery_logs_clean and authored chained CTEs with DENSE_RANK() OVER (PARTITION BY delivery_zone ...) to rank peak SLA breach hours per corridor.
3. Interactive Dashboarding (Power BI): Built a 1-page dashboard featuring KPI cards (47,782 orders, 26.9 mins avg latency, 22.0% overall SLA breach rate), corridor breach comparisons, hourly volume-vs-latency trends, and a 24-hour zone heatmap.

Key Findings & Suggested Next Step

• Primary SLA Hotspots: Gachibowli (29.3% breach rate, peaking at 7–9 PM) and Madhapur (28.2% breach rate, peaking at 12–2 PM) show the highest SLA breach rates—about double the breach rate of the other three corridors (~14.6%).
• Suggested Next Step: Test shifting riders from lower-volume corridors (Kondapur and Kukatpally) to the peak windows (Gachibowli 7–9 PM and Madhapur 12–2 PM). Because the dataset does not include rider counts or shift capacity, this operational change would need to be validated with live fleet data first.

Limitations

• Global IQR Trade-Off: Calculating IQR bounds globally across all zones set the upper fence at 39.25 minutes, which removed some genuine peak-hour delays alongside the 240 system glitches; in production, per-zone IQR bounds or a domain threshold (e.g., 100 minutes) would preserve extreme rush-hour delays.
• No Fleet or Rider Capacity Data: The dataset tracks order timestamps and delivery latency without rider headcount or active fleet logs, so rider reallocation is inferred from order volume differentials.
• Overnight Sample Variance: Low order volumes between 12 AM and 5 AM create noisy percentage spikes in the hourly heatmap.

Files in This Repository

• hyderabad_delivery_pipeline.py — Data simulation, cleaning, chart generation, and SQL Server export script.
• bottleneck_analysis.sql — T-SQL script using chained CTEs and DENSE_RANK() to isolate peak bottleneck hours.
• dashboard_1_preview.png — Power BI dashboard screenshot.
• zone_sla_performance.png & hourly_latency_trend.png — Exploratory Seaborn visualizations.

Note on zone_sla_performance.png: The initial exploratory average-time chart shows all zones sitting below the 30-minute SLA line (peaking at 27.8 minutes) because delays only occur during 3-hour rush windows and 24-hour daily averages wash them out—which is why the final Power BI dashboard tracks 30-minute SLA breach rate (%) instead.
