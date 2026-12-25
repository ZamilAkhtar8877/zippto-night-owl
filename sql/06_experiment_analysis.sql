-- Experiment assignment distribution

SELECT
    experiment_group,
    COUNT(*) AS assigned_users,
    ROUND(
        100.0 * COUNT(*) / SUM(COUNT(*)) OVER (),
        2
    ) AS allocation_percentage
FROM silver_experiment_assignment
GROUP BY experiment_group;

-- Pre-launch customer behaviour

WITH pre_launch AS (
    SELECT
        customer_id,
        COUNT(*) AS pre_launch_orders,
        SUM(gmv) AS pre_launch_gmv
    FROM gold_delivered_orders
    WHERE order_date < DATE '2026-09-28'
    GROUP BY customer_id
)

SELECT
    e.customer_id,
    e.experiment_group,
    COALESCE(p.pre_launch_orders, 0) AS pre_launch_orders,
    COALESCE(p.pre_launch_gmv, 0) AS pre_launch_gmv

FROM silver_experiment_assignment e

LEFT JOIN pre_launch p
    ON e.customer_id = p.customer_id;


-- Experiment group balance across customer cities

SELECT
    e.experiment_group,
    c.city,
    COUNT(*) AS assigned_users,
    ROUND(
        100.0 * COUNT(*)
        / SUM(COUNT(*)) OVER (
            PARTITION BY e.experiment_group
        ), 2
    ) AS city_percentage

FROM silver_experiment_assignment e

LEFT JOIN silver_customers c
    ON e.customer_id = c.customer_id

GROUP BY e.experiment_group, c.city
ORDER BY c.city, e.experiment_group;


-- Customer-level experiment performance

WITH night_activity AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders,
        SUM(gmv) AS night_gmv,
        SUM(delivery_fee) AS night_delivery_fees,
        SUM(contribution_before_store_cost)
            AS contribution_before_fixed,
        SUM(contribution_margin) AS night_contribution
    FROM gold_order_analysis
    WHERE hour_band = 'Night'
        AND order_date >= DATE '2026-09-28'
    GROUP BY customer_id
)

SELECT
    e.customer_id,
    e.experiment_group,
    COALESCE(n.night_orders, 0) AS night_orders,
    COALESCE(n.night_gmv, 0) AS night_gmv,
    COALESCE(n.night_delivery_fees, 0) AS night_delivery_fees,
    COALESCE(n.contribution_before_fixed, 0)
        AS contribution_before_fixed,
    COALESCE(n.night_contribution, 0) AS night_contribution

FROM silver_experiment_assignment e

LEFT JOIN night_activity n
    ON e.customer_id = n.customer_id;


-- Weekly night orders by experiment group

SELECT
    week_start,
    experiment_group,
    COUNT(*) AS night_orders
FROM gold_order_analysis
WHERE hour_band = 'Night'
    AND order_date >= DATE '2026-09-28'
    AND order_date < DATE '2026-11-23'
GROUP BY week_start, experiment_group
ORDER BY week_start, experiment_group;