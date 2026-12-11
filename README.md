
# Retail Data Platform — Data Engineering Capstone

## 1. Project Overview

The Retail Data Platform is a data engineering project that extracts, loads, transforms and analyses retail data using Python, PostgreSQL and dbt.

The project uses a Supabase PostgreSQL database as its source and a local PostgreSQL database as its data warehouse.

## 2. Project Objectives

- Extract data from a PostgreSQL source database.
- Load data into a local PostgreSQL warehouse.
- Implement incremental data loading using timestamps and watermarks.
- Perform data validation and quality checks.
- Transform raw data using dbt.
- Develop analytical SQL queries for business reporting.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data extraction and loading |
| pandas | Data processing |
| SQLAlchemy | Database connectivity |
| psycopg2 | PostgreSQL connectivity |
| PostgreSQL 18 | Source and warehouse databases |
| pgAdmin 4 | Database management |
| dbt | Data transformation |
| SQL | Data analysis |
| python-dotenv | Environment configuration |

## 4. Source Data

The source database contains seven tables:

- categories
- customers
- addresses
- products
- orders
- order_items
- payments

The source database is accessed in read-only mode.

## 5. Warehouse Structure

The local warehouse database is named `retail_dw`.

The `raw` schema contains the seven extracted source tables and the `etl_watermarks` table.

The dbt project contains staging models and analytical marts.

## 6. Data Pipeline

The pipeline follows these steps:

1. Connect to the Supabase PostgreSQL source.
2. Extract source records using Python.
3. Load records into the local PostgreSQL warehouse.
4. Track incremental progress using watermarks.
5. Upsert records using their primary keys.
6. Transform warehouse data using dbt.
7. Run analytical SQL queries.

## 7. Data Volume

The initial extraction loaded 7,565 records.

| Table | Records |
|---|---:|
| categories | 8 |
| customers | 310 |
| addresses | 465 |
| products | 48 |
| orders | 1,500 |
| order_items | 3,651 |
| payments | 1,583 |
| **Total** | **7,565** |

## 8. Data Quality

Validation included:

- Primary-key checks.
- Duplicate ID checks.
- Referential-integrity checks.
- Timestamp validation.
- Incremental loading validation.

A future-timestamp anomaly affecting 15 source order-item records was identified and documented.

See `docs/data_quality_report.md` for details.

## 9. Business Analysis

Five SQL analyses were developed:

1. Top 10 products by quantity sold.
2. Top 10 customers by total spending.
3. Monthly sales revenue.
4. Order status distribution.
5. Payment method analysis.

See `sql/business_analysis.sql`.

## 10. Project Documentation

- `docs/architecture.md` — System architecture.
- `docs/data_quality_report.md` — Data quality findings.
- `sql/business_analysis.sql` — Business analysis queries.

## 11. Configuration

Database credentials are stored in a local `.env` file.

Create your own `.env` file using the variable names documented in `.env.example`.

Never commit database passwords or secrets to version control.

## 12. Running the Pipeline

From the project root, install dependencies:

```powershell
pip install -r requirements.txt
```

Run the extraction and loading pipeline:

```powershell
python -m src.load
```

Run dbt:

```powershell
dbt debug --project-dir .\retail_analytics
dbt run --project-dir .\retail_analytics
dbt test --project-dir .\retail_analytics
```

Use the configured Python environment and database credentials before running the commands.

## 13. Conclusion

This project demonstrates an end-to-end retail data engineering workflow using Python, PostgreSQL and dbt, with incremental extraction, warehouse loading, transformation and SQL-based business analysis.
