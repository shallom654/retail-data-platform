
# Data Quality Report
## Retail Data Platform Capstone Project

### 1. Overview

This report documents the data quality checks performed on the retail source data and the local PostgreSQL data warehouse.

The pipeline extracts data from the Supabase source database and loads it into the local PostgreSQL warehouse under the `raw` schema.

### 2. Data Volume Validation

The following record counts were verified in the warehouse:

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

The warehouse counts matched the expected initial extraction counts.

### 3. Primary Key Validation

Primary keys were configured for all seven source tables.

Checks were performed for missing and duplicate primary-key values.

The initial data quality checks reported:

- Missing primary keys: 0
- Duplicate primary keys: 0

All seven tables passed these initial primary-key checks.

### 4. Referential Integrity

Referential integrity checks were performed on order relationships.

- Orphan order items: 0
- Orders referencing missing shipping addresses: 0

These checks indicate that the tested order relationships were valid.

### 5. Timestamp Quality

During incremental loading, 15 future-dated records were identified in the source `shop.order_items` table.

The same 15 records were identified in the local warehouse.

The loader was adjusted to prevent the order_items watermark from advancing beyond the current UTC time.

The subsequent incremental run successfully processed the 15 records.

This issue is documented for further investigation because the future timestamps originate from the source system.

### 6. Order Status Consistency

The order status analysis identified eight distinct status values.

Some values appeared to use inconsistent capitalization or formatting, including:

- completed
- Completed
- Uppercase variants of completed

This indicates a data standardization issue.

A future transformation should normalize status values before analytical reporting.

### 7. Incremental Loading Validation

The Python extraction and loading pipeline was executed successfully.

The initial extraction loaded 7,565 records across seven tables.

A subsequent incremental run identified 15 order item records requiring processing. The upsert operation maintained the warehouse's unique order item IDs. The source timestamps remain subject to further investigation.

The warehouse retained 3,651 unique order item IDs after processing.

### 8. dbt Data Quality Testing

The dbt testing framework was executed against the retail source models.

A total of 22 data tests were completed successfully:

- Tests passed: 22
- Tests failed: 0
- Errors: 0
- Skipped: 0

The tests covered primary-key uniqueness, non-null constraints, and configured relationship checks across the source tables.

These results indicate that all configured dbt tests passed at the time of execution.



### 9. Conclusion

The initial validation checks showed that:

- All seven warehouse tables were populated.
- Primary-key checks passed.
- Tested order relationships had no orphan records.
- Incremental extraction and upsert processing completed successfully.
- Source timestamp anomalies and inconsistent order status formatting were identified.

The identified issues should be addressed through further source investigation and dbt transformation rules.

