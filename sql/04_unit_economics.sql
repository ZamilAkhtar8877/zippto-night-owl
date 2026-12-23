
-- Order-Level Unit Economics
-- Calculates net revenue, variable costs and contribution
-- before fixed store operating costs for delivered orders.


CREATE OR REPLACE VIEW gold_order_economics AS

WITH order_financials AS (
    SELECT
        o.*,
        o.gmv - o.discount AS gmv_after_discount,

        (o.gmv - o.discount)
        * c.gross_margin_on_goods
        + o.delivery_fee AS net_revenue,

        c.packaging_cost_per_order,

        o.rider_cost_per_order
        + c.packaging_cost_per_order AS variable_cost

    FROM gold_delivered_orders o

    CROSS JOIN silver_cost_sheet c
)
SELECT *,
    net_revenue - variable_cost
        AS contribution_before_store_cost

FROM order_financials;



-- Store-Night Operating Economics
-- Generates all eligible store-night combinations and applies
-- fixed operating costs, including nights with zero orders.


CREATE OR REPLACE VIEW gold_store_night_economics AS

WITH night_dates AS (
    SELECT CAST(night_date AS DATE) AS night_date
    FROM generate_series(
        DATE '2026-09-28',
        DATE '2026-11-22',
        INTERVAL '1 day'
    ) AS d(night_date)
),

store_nights AS (
    SELECT
        s.store_id,
        s.city,
        d.night_date
    FROM silver_stores s
    CROSS JOIN night_dates d
    WHERE s.night_enabled = TRUE
),

night_orders AS (
    SELECT
        store_id,
        order_date,
        COUNT(*) AS total_orders,
        SUM(contribution_before_store_cost)
            AS total_contribution
    FROM gold_order_economics
    WHERE hour_band = 'Night'
    GROUP BY store_id, order_date
)

SELECT
    sn.*,
    COALESCE(n.total_orders, 0) AS total_orders,
    COALESCE(n.total_contribution, 0) AS gross_contribution,

    c.night_store_cost_per_store_per_night_inr
        AS fixed_store_cost,

    COALESCE(n.total_contribution, 0)
    - c.night_store_cost_per_store_per_night_inr
        AS final_contribution

FROM store_nights sn

LEFT JOIN night_orders n
    ON sn.store_id = n.store_id
    AND sn.night_date = n.order_date

CROSS JOIN silver_cost_sheet c;



-- Order-Level Contribution Margin
-- Allocates fixed night operating costs across delivered
-- orders and calculates contribution after allocated costs.

CREATE OR REPLACE VIEW gold_order_profitability AS

WITH allocated_costs AS (
    SELECT
        o.*,

        COALESCE(
            s.fixed_store_cost / NULLIF(s.total_orders, 0),
            0
        ) AS allocated_fixed_cost

    FROM gold_order_economics o

    LEFT JOIN gold_store_night_economics s
        ON o.store_id = s.store_id
        AND o.order_date = s.night_date
        AND o.hour_band = 'Night'
)

SELECT *,
    contribution_before_store_cost - allocated_fixed_cost
        AS contribution_margin

FROM allocated_costs;


-- Refund Aggregation
-- Links refund transactions to their original delivered orders.

CREATE OR REPLACE VIEW gold_refunds_by_order AS

SELECT
    REGEXP_REPLACE(order_id, '-R$', '') AS original_order_id,
    -SUM(gmv) AS refunded_gmv

FROM gold_orders
WHERE status = 'REFUNDED'
GROUP BY original_order_id;


-- Final Order-Level Analytical View
-- Combines unit economics and refund-adjusted GMV.

CREATE OR REPLACE VIEW gold_order_analysis AS

SELECT
    o.*,

    COALESCE(r.refunded_gmv, 0) AS refunded_gmv,

    o.gmv - COALESCE(r.refunded_gmv, 0) AS net_gmv

FROM gold_order_profitability o

LEFT JOIN gold_refunds_by_order r
    ON o.order_id = r.original_order_id;


-- City and Hour-Band Unit Economics
-- Summarizes revenue, costs and contribution since launch.

CREATE OR REPLACE VIEW gold_unit_economics_summary AS

SELECT
    city,
    hour_band,
    COUNT(*) AS total_orders,
    SUM(net_revenue) AS total_revenue,
    SUM(variable_cost) AS total_variable_cost,
    SUM(allocated_fixed_cost) AS total_fixed_cost,
    SUM(contribution_margin) AS total_contribution,
    AVG(contribution_margin) AS contribution_per_order

FROM gold_order_analysis

WHERE order_date BETWEEN DATE '2026-09-28'
                     AND DATE '2026-11-22'

GROUP BY city, hour_band;