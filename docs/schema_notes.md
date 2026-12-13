# Retail Database Schema Notes

## Overview
The retail source database contains seven tables:

- categories
- customers
- addresses
- products
- orders
- order_items
- payments

## Primary Keys
Each table uses its own primary key to uniquely identify records:

- categories: category_id
- customers: customer_id
- addresses: address_id
- products: product_id
- orders: order_id
- order_items: order_item_id
- payments: payment_id

## Key Relationships
The following foreign-key relationships were identified:

- addresses.customer_id references customers.customer_id
- products.category_id references categories.category_id
- orders.customer_id references customers.customer_id
- order_items.order_id references orders.order_id

## Warehouse Architecture
Source data is extracted from the Supabase PostgreSQL database and loaded into the local PostgreSQL warehouse.

The warehouse stores raw data in the `raw` schema. dbt uses this data to build staging models and analytical models for reporting.

## Data Processing
The Python ETL pipeline handles extraction, incremental loading, and upserts. dbt models transform the warehouse data, while SQL queries support business analysis.