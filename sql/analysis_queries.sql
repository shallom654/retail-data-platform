
-- =========================================================
-- RETAIL DATA PLATFORM: BUSINESS ANALYSIS QUERIES
-- All queries use the warehouse analytics layer.
-- =========================================================


-- 1. Monthly revenue compared with previous month
-- Interpretation: Shows monthly revenue trends and whether
-- revenue increased or decreased compared with the prior month.

WITH monthly_revenue AS (
    SELECT
        d.year,
        d.month,
        d.month_name,
        SUM(f.net_revenue) AS revenue
    FROM public.fact_order_items f
    JOIN public.dim_date d
        ON f.date_key = d.date_key
    WHERE LOWER(f.order_status) = 'completed'
    GROUP BY d.year, d.month, d.month_name
)
SELECT
    year,
    month,
    month_name,
    revenue,
    LAG(revenue) OVER (ORDER BY year, month) AS previous_month_revenue,
    revenue - LAG(revenue) OVER (ORDER BY year, month) AS revenue_change
FROM monthly_revenue
ORDER BY year, month;


-- 2. Top 5 products by revenue within each category
-- Interpretation: Identifies the five highest-revenue products
-- in each product category.

WITH product_revenue AS (
    SELECT
        p.category_id,
        p.product_id,
        p.product_name,
        SUM(f.net_revenue) AS total_revenue
    FROM public.fact_order_items f
    JOIN public.dim_product p
        ON f.product_key = p.product_key
    WHERE LOWER(f.order_status) = 'completed'
    GROUP BY
        p.category_id,
        p.product_id,
        p.product_name
),
ranked_products AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY category_id
            ORDER BY total_revenue DESC
        ) AS revenue_rank
    FROM product_revenue
)
SELECT
    category_id,
    product_id,
    product_name,
    total_revenue,
    revenue_rank
FROM ranked_products
WHERE revenue_rank <= 5
ORDER BY category_id, revenue_rank;


-- 3. Customer lifetime value and customer tiers
-- Interpretation: Segments customers into Gold, Silver and
-- Bronze tiers based on their lifetime completed-order value.

WITH customer_values AS (
    SELECT
        c.customer_id,
        c.first_name,
        c.last_name,
        COALESCE(SUM(f.net_revenue), 0) AS lifetime_value
    FROM public.dim_customer c
    LEFT JOIN public.fact_order_items f
        ON c.customer_key = f.customer_key
        AND LOWER(f.order_status) = 'completed'
    GROUP BY
        c.customer_id,
        c.first_name,
        c.last_name
),
ranked_customers AS (
    SELECT
        *,
        NTILE(3) OVER (ORDER BY lifetime_value DESC) AS value_tier
    FROM customer_values
)
SELECT
    customer_id,
    first_name,
    last_name,
    lifetime_value,
    CASE value_tier
        WHEN 1 THEN 'Gold'
        WHEN 2 THEN 'Silver'
        ELSE 'Bronze'
    END AS customer_tier
FROM ranked_customers
ORDER BY lifetime_value DESC;


-- 4. Payment success rate by payment method
-- Interpretation: Compares the proportion of successful
-- payments across the different payment methods.

SELECT
    payment_method,
    COUNT(*) AS total_payments,
    COUNT(*) FILTER (
        WHERE LOWER(payment_status) = 'successful'
    ) AS successful_payments,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE LOWER(payment_status) = 'successful'
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS success_rate_percentage
FROM public.fact_payments
GROUP BY payment_method
ORDER BY success_rate_percentage DESC;


-- 5. New versus returning customers each month
-- Interpretation: Shows monthly customer activity, separating
-- customers making their first purchase from returning customers.

WITH customer_months AS (
    SELECT DISTINCT
        f.customer_key,
        DATE_TRUNC('month', d.full_date)::date AS order_month
    FROM public.fact_order_items f
    JOIN public.dim_date d
        ON f.date_key = d.date_key
    WHERE LOWER(f.order_status) = 'completed'
),
first_purchase AS (
    SELECT
        customer_key,
        MIN(order_month) AS first_order_month
    FROM customer_months
    GROUP BY customer_key
)
SELECT
    cm.order_month,
    COUNT(*) FILTER (
        WHERE cm.order_month = fp.first_order_month
    ) AS new_customers,
    COUNT(*) FILTER (
        WHERE cm.order_month > fp.first_order_month
    ) AS returning_customers,
    COUNT(*) AS total_active_customers
FROM customer_months cm
JOIN first_purchase fp
    ON cm.customer_key = fp.customer_key
GROUP BY cm.order_month
ORDER BY cm.order_month;
