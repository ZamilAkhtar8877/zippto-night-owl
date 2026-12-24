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


-- Q7. Rank cities by night contribution margin per order

SELECT
    city,
    total_orders,
    ROUND(total_contribution, 2) AS total_contribution,
    ROUND(contribution_per_order, 2) AS contribution_per_order
FROM gold_unit_economics_summary
WHERE hour_band = 'Night'
ORDER BY contribution_per_order ASC;


-- Q8. Night customer repeat purchase rate

WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM gold_delivered_orders
    WHERE hour_band = 'Night'
        AND order_date >= DATE '2026-09-28'
    GROUP BY customer_id
)

SELECT
    COUNT(*) AS total_night_customers,

    COUNT(*) FILTER (
        WHERE night_orders >= 2
    ) AS repeat_customers,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE night_orders >= 2
        ) / NULLIF(COUNT(*), 0), 2
    ) AS repeat_purchase_rate

FROM customer_orders;



-- Q9. Refund rate by hour band since launch

SELECT
    hour_band,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(SUM(refunded_gmv), 2) AS total_refunds,

    ROUND(
        100.0 * SUM(refunded_gmv)
        / NULLIF(SUM(gmv), 0), 2
    ) AS refund_percentage

FROM gold_order_analysis
WHERE order_date >= DATE '2026-09-28'
GROUP BY hour_band;


-- Q10. Duplicate records removed during cleaning

SELECT
    COUNT(*) AS total_raw_records,
    COUNT(DISTINCT order_id) AS unique_order_ids,

    COUNT(*) - COUNT(DISTINCT order_id)
        AS duplicate_records

FROM raw_orders;


-- Q11. Records originally recorded in UTC

SELECT
    COUNT(*) AS utc_records
FROM raw_orders
WHERE created_at LIKE '%Z';




-- Q12. Night orders per assigned user and experiment lift

WITH group_metrics AS (
    SELECT
        e.experiment_group,

        COUNT(DISTINCT e.customer_id) AS assigned_users,

        COUNT(o.order_id) AS night_orders,

        1.0 * COUNT(o.order_id)
        / NULLIF(COUNT(DISTINCT e.customer_id), 0)
            AS orders_per_user

    FROM silver_experiment_assignment e

    LEFT JOIN gold_delivered_orders o
        ON e.customer_id = o.customer_id
        AND o.hour_band = 'Night'
        AND o.order_date >= DATE '2026-09-28'

    GROUP BY e.experiment_group
),

control AS (
    SELECT orders_per_user AS control_rate
    FROM group_metrics
    WHERE LOWER(experiment_group) = 'control'
)

SELECT
    g.experiment_group,
    g.assigned_users,
    g.night_orders,

    ROUND(g.orders_per_user, 4) AS orders_per_user,

    ROUND(
        100.0 * (g.orders_per_user - c.control_rate)
        / NULLIF(c.control_rate, 0), 2
    ) AS lift_percentage

FROM group_metrics g
CROSS JOIN control c;