{{ config(materialized='table') }}

SELECT
    MD5(CAST(product_id AS TEXT)) AS product_key,
    product_id,
    category_id,
    sku,
    product_name,
    unit_price,
    cost_price,
    is_active,
    created_at,
    updated_at

FROM {{ ref('stg_products') }}