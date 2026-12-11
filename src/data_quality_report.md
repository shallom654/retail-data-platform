# Data Quality Report
## Online Retail Data Platform

**Project:** Retail Data Engineering Capstone  
**Database:** `retail_dw`  
**Source schema:** `shop`  
**Warehouse schema:** `raw`

### 1. Overview

This report documents the data quality checks performed on the retail data loaded from the source PostgreSQL database into the local retail data warehouse.

Seven source tables were extracted and loaded:

| Table | Records loaded |
|---|---:|
| categories | 8 |
| customers | 310 |
| addresses | 465 |
| products | 48 |
| orders | 1,500 |
| order_items | 3,651 |
| payments | 1,583 |
| **Total** | **7,565** |

### 2. Primary Key Validation

Primary key validation was performed across all seven warehouse tables.

The earlier validation confirmed:
- No missing primary key values.
- No duplicate primary key values.
- Primary keys were successfully created on all seven tables.

A subsequent uniqueness check on the loaded tables also returned matching total-row and unique-ID counts.

### 3. Referential Integrity Checks

The following SQL checks were performed to identify records referencing missing parent records.

| Relationship checked | Orphan records found |
|---|---:|
| Order items referencing orders | 0 |
| Orders referencing shipping addresses | 0 |
| Orders referencing customers | 0 |
| Payments referencing orders | 0 |
| Order items referencing products | 0 |

**Result:** All five tested relationships passed. No orphan records were found.

### 4. Timestamp Validation

The source `shop.order_items` table contained:

| Check | Result |
|---|---:|
| Total records | 3,651 |
| Future-dated timestamps | 15 |
| Null timestamps | 0 |

The 15 future-dated records shared a timestamp of approximately `2026-12-13 04:26:23 UTC`.

These timestamps were also confirmed in the source database, indicating that the anomaly originated upstream rather than being introduced by the warehouse loader.

The loader was adjusted to prevent the watermark from advancing beyond the current UTC time. The 15 records were successfully upserted into the warehouse.

**Outstanding issue:** The source timestamps remain future-dated. The source data should be investigated and corrected by the data owner. The incremental loader should continue using a safe overlap and idempotent upsert strategy until the source timestamps are corrected.

### 5. Incremental Load Validation

The incremental loader was executed again after the initial extraction.

- Tables without new or changed records returned zero extracted records.
- The 15 future-dated `order_items` records were extracted and upserted.
- The pipeline completed successfully.
- The order-items watermark was capped at the current UTC time rather than being advanced into the future.

### 6. Referential Integrity and Quality Conclusion

The tested primary-key and referential-integrity checks passed. The warehouse contains 7,565 loaded records across seven tables, with no orphan records found in the five tested relationships.

One outstanding source-data anomaly remains: 15 future-dated `order_items` timestamps. This has been documented and the loader's watermark handling was adjusted to reduce the risk of incorrect incremental progress.

### 7. Recommendations

1. Investigate and correct the 15 future-dated timestamps in the source system.
2. Continue monitoring timestamp anomalies during incremental loads.
3. Retain primary-key and referential-integrity checks in future pipeline runs.
4. Keep the incremental loader idempotent so overlapping extraction windows do not create duplicate records.
5. Expand automated data quality tests as the warehouse develops.

**Overall assessment:** The tested warehouse data passed the recorded primary-key and referential-integrity checks. The future-timestamp anomaly remains documented as an outstanding source-data issue.