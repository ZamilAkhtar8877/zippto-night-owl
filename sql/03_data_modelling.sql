CREATE OR REPLACE TABLE gold_orders AS

SELECT
    o.*,
    c.signup_date,
    c.city AS customer_city,
    s.night_enabled,
    e.experiment_group,
    e.assigned_at,
    rc.rider_cost_per_order,

    CAST(o.created_at_ist AS DATE) AS order_date,

    EXTRACT(HOUR FROM o.created_at_ist) AS order_hour,

    CAST(
        DATE_TRUNC('week', o.created_at_ist) AS DATE
    ) AS week_start,

    CASE
        WHEN EXTRACT(HOUR FROM o.created_at_ist)
             BETWEEN 0 AND 3 THEN 'Night'
        ELSE 'Day'
    END AS hour_band

FROM silver_orders o

LEFT JOIN silver_customers c
    ON o.customer_id = c.customer_id

LEFT JOIN silver_stores s
    ON o.store_id = s.store_id

LEFT JOIN silver_experiment_assignment e
    ON o.customer_id = e.customer_id

LEFT JOIN silver_rider_costs rc
    ON EXTRACT(HOUR FROM o.created_at_ist) = rc.hour;


create or replace view gold_delivered_orders as 
select * from gold_orders
where status = 'DELIVERED';