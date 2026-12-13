{{ config(
    materialized='incremental',
    unique_key='order_id',
    incremental_strategy='delete+insert'
) }}

SELECT
    order_id,
    customer_id,
    shipping_address_id,
    order_date,
    original_status,
    normalized_status,
    total_amount,
    created_at,
    updated_at
FROM {{ ref('stg_orders') }}

{% if is_incremental() %}
WHERE updated_at >= (
    SELECT COALESCE(MAX(updated_at), '1900-01-01'::timestamp)
    FROM {{ this }}
)
{% endif %}