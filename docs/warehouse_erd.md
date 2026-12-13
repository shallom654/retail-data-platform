
# Warehouse Entity Relationship Diagram

## Overview
The warehouse follows a dimensional star-schema design. It contains three dimension tables and one central fact table.

## ERD

```mermaid
erDiagram
    DIM_CUSTOMER ||--o{ FACT_ORDER_ITEMS : places
    DIM_PRODUCT ||--o{ FACT_ORDER_ITEMS : contains
    DIM_DATE ||--o{ FACT_ORDER_ITEMS : records

    DIM_CUSTOMER {
        varchar customer_key PK
        integer customer_id
        varchar first_name
        varchar last_name
        varchar email
        date signup_date
        boolean is_active
    }

    DIM_PRODUCT {
        varchar product_key PK
        integer product_id
        integer category_id
        varchar sku
        varchar product_name
        decimal unit_price
        decimal cost_price
        boolean is_active
    }

    DIM_DATE {
        integer date_key PK
        date full_date
        integer day
        integer month
        integer year
        varchar month_name
        varchar day_name
        integer quarter
    }

    FACT_ORDER_ITEMS {
        integer order_item_id PK
        integer order_id
        varchar customer_key FK
        varchar product_key FK
        integer date_key FK
        integer quantity
        decimal unit_price
        decimal discount_pct
        decimal gross_revenue
        decimal net_revenue
        varchar order_status
    }
```

## Fact Table Grain
The grain of `fact_order_items` is one row per individual order item. Each record represents a product purchased within a specific customer order.

## Design Decision
Surrogate keys are generated using MD5 hashes for customers and products, while the date dimension uses an integer key in YYYYMMDD format. This separates warehouse identifiers from source-system identifiers and supports consistent joins between fact and dimension tables.

## Incremental Model
The warehouse also includes `fct_orders_incremental`, which uses `order_id` as its unique key and an incremental loading strategy to process changing order records.
