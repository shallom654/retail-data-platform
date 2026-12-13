# Retail Data Dictionary

| Table | Purpose | Primary Key |
|---|---|---|
| categories | Stores product categories | category_id |
| customers | Stores customer information | customer_id |
| addresses | Stores customer addresses | address_id |
| products | Stores product information | product_id |
| orders | Stores customer orders and status | order_id |
| order_items | Stores individual items in orders | order_item_id |
| payments | Stores payment transactions | payment_id |

## Data Pipeline

Source: Supabase PostgreSQL (`shop` schema).

Warehouse: Local PostgreSQL (`raw` schema).

Transformation: dbt staging models and analytical marts.

Data quality: Primary-key, uniqueness, not-null and relationship tests.