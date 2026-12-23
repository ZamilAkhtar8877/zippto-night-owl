-- Q1: Total delivered orders across the entire dataset
SELECT COUNT(*) AS total_delivered_orders 
FROM gold_delivered_orders;


-- Q2. Net GMV by city since launch
SELECT
    city,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(SUM(refunded_gmv), 2) AS total_refunds,
    ROUND(SUM(net_gmv), 2) AS total_net_gmv
FROM gold_order_analysis
WHERE order_date >= DATE '2026-09-28'
GROUP BY city
ORDER BY total_net_gmv DESC;


-- Q3. Percentage of night orders since launch

SELECT
    COUNT(*) AS total_orders,

    COUNT(*) FILTER (
        WHERE hour_band = 'Night'
    ) AS night_orders,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE hour_band = 'Night'
        ) / COUNT(*), 2
    ) AS night_order_percentage

FROM gold_delivered_orders
WHERE order_date >= DATE '2026-09-28';


-- Q4. Average order value by hour band since launch

SELECT
    hour_band,
    COUNT(*) AS total_orders,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(AVG(gmv), 2) AS avg_order_value
FROM gold_delivered_orders
WHERE order_date >= DATE '2026-09-28'
GROUP BY hour_band;

-- Q5. On-time delivery percentage by hour band

SELECT
    hour_band,
    COUNT(*) AS total_orders,

    COUNT(*) FILTER (
        WHERE delivered_minutes <= promised_minutes
    ) AS on_time_orders,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE delivered_minutes <= promised_minutes
        ) / COUNT(*), 2
    ) AS on_time_percentage

FROM gold_delivered_orders
WHERE order_date >= DATE '2026-09-28'
GROUP BY hour_band;


-- Q6. Contribution margin per order by hour band

WITH order_summary AS (
    SELECT
        hour_band,
        COUNT(*) AS total_orders,
        SUM(net_revenue) AS total_revenue,
        SUM(variable_cost) AS total_variable_cost
    FROM gold_order_economics
    WHERE order_date BETWEEN DATE '2026-09-28'
                         AND DATE '2026-11-22'
    GROUP BY hour_band
),

cost_summary AS (
    SELECT
        *,
        CASE
            WHEN hour_band = 'Night' THEN (
                SELECT SUM(fixed_store_cost)
                FROM gold_store_night_economics
            )
            ELSE 0
        END AS total_fixed_cost
    FROM order_summary
)

SELECT
    hour_band,
    total_orders,
    ROUND(total_revenue, 2) AS total_revenue,
    ROUND(total_variable_cost, 2) AS total_variable_cost,
    ROUND(total_fixed_cost, 2) AS total_fixed_cost,

    ROUND(
        total_revenue - total_variable_cost - total_fixed_cost,
        2
    ) AS total_contribution,

    ROUND(
        (total_revenue - total_variable_cost - total_fixed_cost)
        / NULLIF(total_orders, 0), 2
    ) AS contribution_per_order

FROM cost_summary;