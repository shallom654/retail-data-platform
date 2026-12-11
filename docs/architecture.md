
# Retail Data Platform Architecture

## 1. Project Overview

The Retail Data Platform is a data engineering project designed to extract, load, transform and analyse retail data.

The platform uses a Supabase PostgreSQL database as its source and a local PostgreSQL database as its data warehouse.

Python is used for data extraction and loading, while dbt is used for data transformation and testing.

## 2. Architecture Diagram

```text
        SUPABASE POSTGRESQL
          Source Database
             shop schema
                 |
                 |
                 v
          PYTHON ETL PIPELINE
        -----------------------
        Data Extraction
        Incremental Loading
        Data Validation
        Watermark Management
        -----------------------
                 |
                 v
        LOCAL POSTGRESQL
          Database: retail_dw
                 |
                 v
             RAW SCHEMA
        -----------------------
        categories
        customers
        addresses
        products
        orders
        order_items
        payments
        -----------------------
                 |
                 v
             DBT
        -----------------------
        Source Definitions
        Staging Models
        Data Transformations
        Data Quality Tests
        -----------------------
                 |
                 v
           ANALYTICS
          Schema / Marts
                 |
                 v
        BUSINESS ANALYSIS
        -----------------------
        Product Sales
        Customer Spending
        Monthly Revenue
        Order Status
        Payment Methods
        -----------------------
```

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Supabase PostgreSQL | Source database |
| PostgreSQL 18 | Local data warehouse |
| Python 3.13 | Extraction and loading |
| pandas | Data manipulation |
| SQLAlchemy | Database connectivity |
| psycopg2 | PostgreSQL driver |
| dbt | Data transformation and testing |
| pgAdmin 4 | Database administration |
| Git | Version control |

## 4. Data Sources

The source database contains seven tables:

- categories
- customers
- addresses
- products
- orders
- order_items
- payments

The source database is treated as read-only.

## 5. Extraction and Loading

The Python ETL pipeline connects to the source database and extracts records.

The pipeline loads the extracted records into the local PostgreSQL warehouse under the `raw` schema.

Incremental loading uses the `updated_at` timestamp and a watermark table named `raw.etl_watermarks`.

The pipeline uses primary keys to identify existing records and perform upserts.

## 6. Transformation Layer

dbt is used to transform the raw warehouse tables into staging models and analytical models.

The staging layer provides structured representations of the raw source tables.

The marts layer contains analytical models used for reporting and business analysis.

## 7. Data Quality

Data quality checks include:

- Primary-key uniqueness.
- Missing primary-key checks.
- Referential integrity checks.
- Record-count validation.
- Timestamp anomaly investigation.
- dbt model tests.

## 8. Analytical Outputs

The platform supports business analysis covering:

1. Top-selling products.
2. Highest-spending customers.
3. Monthly revenue trends.
4. Order status distribution.
5. Payment method performance.

## 9. Conclusion

The architecture demonstrates an end-to-end retail data engineering workflow, from source extraction through warehouse loading and transformation to analytical reporting.
```

**Now press `Ctrl + S`.**

Make sure the filename remains `architecture.md` and that it is inside `docs`.

Then tell me when saved.