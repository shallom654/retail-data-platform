SELECT
    order_id,
    customer_id,
    shipping_address_id,
    order_date,

    -- Preserve the original source status
    status AS original_status,

    -- Standardize capitalization and whitespace
    NULLIF(LOWER(TRIM(status)), '') AS normalized_status,

    total_amount,
    created_at,
    updated_at

FROM {{ source('retail_source', 'orders') }}