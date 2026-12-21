IF DB_ID('hyderabad_food_delivery') IS NULL
BEGIN
    CREATE DATABASE hyderabad_food_delivery;
END
GO

USE hyderabad_food_delivery;
GO

-- Chained CTEs & Spatial-Temporal Window Rankings
WITH BaseOperationalAggregates AS (
    SELECT 
        delivery_zone,
        DATEPART(HOUR, order_timestamp) AS order_hour,
        COUNT(order_id) AS total_orders_handled,
        CAST(AVG(delivery_time_mins * 1.0) AS DECIMAL(10,1)) AS avg_delivery_time_mins,
        CAST(
            SUM(CASE WHEN delivery_time_mins > 30 THEN 1.0 ELSE 0 END) * 100.0 
            / NULLIF(COUNT(order_id), 0) 
            AS DECIMAL(5,1)
        ) AS sla_breach_pct,
        ROUND(SUM(order_amount), 0) AS total_revenue_generated
    FROM delivery_logs_clean
    GROUP BY delivery_zone, DATEPART(HOUR, order_timestamp)
),

RankedLogisticalBottlenecks AS (
    SELECT 
        delivery_zone,
        order_hour,
        total_orders_handled,
        avg_delivery_time_mins,
        sla_breach_pct,
        total_revenue_generated,
        -- Rank peak SLA breach windows per corridor
        DENSE_RANK() OVER (
            PARTITION BY delivery_zone 
            ORDER BY sla_breach_pct DESC, avg_delivery_time_mins DESC
        ) AS stress_rank
    FROM BaseOperationalAggregates
)

-- Isolating the top SLA bottleneck hour for each distinct tech corridor
SELECT 
    delivery_zone,
    order_hour AS critical_peak_hour,
    total_orders_handled AS peak_hour_order_volume,
    avg_delivery_time_mins AS peak_hour_latency_mins,
    sla_breach_pct AS peak_hour_sla_breach_pct,
    total_revenue_generated AS peak_hour_financial_yield
FROM RankedLogisticalBottlenecks
WHERE stress_rank = 1
ORDER BY peak_hour_sla_breach_pct DESC;
