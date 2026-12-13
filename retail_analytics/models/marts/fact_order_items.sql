{{ config(materialized='table') }}

SELECT
    oi.order_item_id,
    oi.order_id,

    MD5(CAST(o.customer_id AS TEXT)) AS customer_key,
    MD5(CAST(oi.product_id AS TEXT)) AS product_key,

    TO_CHAR(o.order_date::date, 'YYYYMMDD')::INTEGER AS date_key,

    oi.quantity,
    oi.unit_price,
    COALESCE(oi.discount_pct, 0) AS discount_pct,

    oi.quantity * oi.unit_price AS gross_revenue,

    oi.quantity * oi.unit_price *
        (1 - COALESCE(oi.discount_pct, 0) / 100.0)
        AS net_revenue,

    o.normalized_status AS order_status,
    o.order_date

FROM {{ ref('stg_order_items') }} oi

JOIN {{ ref('stg_orders') }} o
    ON oi.order_id = o.order_id