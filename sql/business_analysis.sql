
-- 1. Top 10 products by quantity sold
SELECT
    p.product_id,
    p.product_name,
    SUM(oi.quantity) AS total_quantity_sold
FROM raw.order_items oi
JOIN raw.products p
    ON oi.product_id = p.product_id
GROUP BY p.product_id, p.product_name
ORDER BY total_quantity_sold DESC
LIMIT 10;


-- 2. Top 10 customers by total spending
SELECT
    c.customer_id,
    c.first_name,
    c.last_name,
    SUM(o.total_amount) AS total_spent
FROM raw.customers c
JOIN raw.orders o
    ON c.customer_id = o.customer_id
GROUP BY
    c.customer_id,
    c.first_name,
    c.last_name
ORDER BY total_spent DESC
LIMIT 10;


-- 3. Monthly revenue
SELECT
    DATE_TRUNC('month', order_date) AS sales_month,
    COUNT(order_id) AS total_orders,
    SUM(total_amount) AS monthly_revenue
FROM raw.orders
GROUP BY DATE_TRUNC('month', order_date)
ORDER BY sales_month;


-- 4. Orders by status
SELECT
    status,
    COUNT(*) AS total_orders,
    SUM(total_amount) AS total_revenue
FROM raw.orders
GROUP BY status
ORDER BY total_orders DESC;


-- 5. Payment methods analysis
SELECT
    payment_method,
    COUNT(*) AS total_payments,
    SUM(amount) AS total_payment_amount
FROM raw.payments
GROUP BY payment_method
ORDER BY total_payment_amount DESC;
