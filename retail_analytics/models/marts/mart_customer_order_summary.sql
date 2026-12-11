{{ config(materialized='table') }}

SELECT
    c.customer_id,
    c.first_name,
    c.last_name,
    c.email,
    c.is_active,

    COUNT(o.order_id) AS total_orders,

    COALESCE(
        SUM(o.total_amount),
        0
    ) AS lifetime_order_value,

    COALESCE(
        AVG(o.total_amount),
        0
    ) AS average_order_value,

    MIN(o.order_date) AS first_order_date,
    MAX(o.order_date) AS most_recent_order_date

FROM {{ ref('stg_customers') }} c

LEFT JOIN {{ ref('stg_orders') }} o
    ON c.customer_id = o.customer_id

GROUP BY
    c.customer_id,
    c.first_name,
    c.last_name,
    c.email,
    c.is_active