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

These timestamps were also observed in the warehouse, indicating that the anomaly originated upstream rather than being introduced by the warehouse loader.

The loader was adjusted to exclude future-dated records from incremental extraction and prevent the watermark from advancing beyond the current UTC time.

**Outstanding issue:** The source timestamps remain future-dated. The source data should be investigated and corrected by the data owner.

### 5. Incremental Load Validation

The incremental loader was executed again after the initial extraction.

- The subsequent run extracted zero records across all seven tables.
- The pipeline completed successfully.
- The loader retained its five-minute overlap strategy.
- Primary-key upserts support repeatable processing without creating duplicate records.
- Future-dated source records are excluded from eligible extraction until their timestamps become valid.

This confirms that the subsequent run completed successfully without processing additional records.e.

### 6. Order Status Consistency

An analysis of the 1,500 records in `raw.orders` identified eight distinct original status values.

The observed values and record counts were:

| Original status | Record count |
|---|---:|
| cancelled | 118 |
| COMPLETE | 68 |
| completed | 822 |
| Completed | 69 |
| pending | 85 |
| processing | 126 |
| refunded | 59 |
| shipped | 153 |
| **Total** | **1,500** |

The values `completed` and `Completed` represent capitalization inconsistencies and normalize to the same lowercase value. However, `COMPLETE` is a different text value and may represent a separate business status.

**Recommendation:** Standardize capitalization and whitespace during transformation, but confirm the intended business meaning of `COMPLETE` before mapping it to another status. Preserve the original source value for traceability.
### 7. Recommendations

1. Investigate and correct the 15 future-dated timestamps in the source system.
2. Continue monitoring timestamp anomalies during incremental loads.
3. Retain primary-key and referential-integrity checks in future pipeline runs.
4. Keep the incremental loader idempotent so overlapping extraction windows do not create duplicate records.
5. Expand automated data quality tests as the warehouse develops.

**Overall assessment:** The tested warehouse data passed the recorded primary-key and referential-integrity checks. The future-timestamp anomaly remains documented as an outstanding source-data issue.