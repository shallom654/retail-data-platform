{{ config(materialized='table') }}

SELECT
    p.payment_id,
    p.order_id,
    o.customer_id,
    p.payment_method,
    p.payment_status,
    p.amount,
    p.transaction_ref,
    p.created_at,
    p.updated_at
FROM {{ ref('stg_payments') }} AS p
LEFT JOIN {{ ref('stg_orders') }} AS o
    ON p.order_id = o.order_id