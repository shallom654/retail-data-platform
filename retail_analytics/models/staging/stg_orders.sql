WITH status_mapping AS (
    SELECT
        LOWER(TRIM(original_status)) AS status_key,
        MAX(LOWER(TRIM(normalized_status))) AS normalized_status
    FROM {{ ref('order_status_mapping') }}
    GROUP BY LOWER(TRIM(original_status))
)

SELECT
    orders.order_id,
    orders.customer_id,
    orders.shipping_address_id,
    orders.order_date,
    orders.status AS original_status,

    COALESCE(
        status_map.normalized_status,
        NULLIF(LOWER(TRIM(orders.status)), '')
    ) AS normalized_status,

    orders.total_amount,
    orders.created_at,
    orders.updated_at

FROM {{ source('retail_source', 'orders') }} AS orders

LEFT JOIN status_mapping AS status_map
    ON LOWER(TRIM(orders.status)) = status_map.status_key