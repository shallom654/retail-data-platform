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

LEFT JOIN {{ ref('order_status_mapping') }} AS status_map
    ON LOWER(TRIM(orders.status)) =
       LOWER(TRIM(status_map.original_status))