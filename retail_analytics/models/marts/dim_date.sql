{{ config(materialized='table') }}

WITH date_range AS (
    SELECT
        MIN(order_date::date) AS start_date,
        MAX(order_date::date) AS end_date
    FROM {{ ref('stg_orders') }}
),

dates AS (
    SELECT
        generate_series(
            start_date,
            end_date,
            INTERVAL '1 day'
        )::date AS date_day
    FROM date_range
)

SELECT
    TO_CHAR(date_day, 'YYYYMMDD')::INTEGER AS date_key,
    date_day AS full_date,
    EXTRACT(DAY FROM date_day)::INTEGER AS day,
    EXTRACT(MONTH FROM date_day)::INTEGER AS month,
    EXTRACT(YEAR FROM date_day)::INTEGER AS year,
    TO_CHAR(date_day, 'Month') AS month_name,
    TO_CHAR(date_day, 'Day') AS day_name,
    EXTRACT(QUARTER FROM date_day)::INTEGER AS quarter

FROM dates