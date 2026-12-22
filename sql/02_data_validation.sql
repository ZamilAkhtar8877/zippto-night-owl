SELECT
    COUNT(*) AS total_records,

    COUNT(*) FILTER (
        WHERE c.customer_id IS NULL
    ) AS missing_customers,

    COUNT(*) FILTER (
        WHERE s.store_id IS NULL
    ) AS missing_stores,

    COUNT(*) FILTER (
        WHERE r.rider_id IS NULL
    ) AS missing_riders,

    COUNT(*) FILTER (
        WHERE e.customer_id IS NULL
    ) AS missing_experiment_assignments,

    COUNT(*) FILTER (
        WHERE rc.hour IS NULL
    ) AS missing_rider_costs

FROM silver_orders o

LEFT JOIN silver_customers c
    ON o.customer_id = c.customer_id

LEFT JOIN silver_stores s
    ON o.store_id = s.store_id

LEFT JOIN silver_riders r
    ON o.rider_id = r.rider_id

LEFT JOIN silver_experiment_assignment e
    ON o.customer_id = e.customer_id

LEFT JOIN silver_rider_costs rc
    ON EXTRACT(HOUR FROM o.created_at_ist) = rc.hour;