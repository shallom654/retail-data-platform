
import logging
import time
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from src.config import SOURCE_DB, WAREHOUSE_DB
from src.extract import get_source_engine


# --------------------------------------------------
# Logging configuration
# --------------------------------------------------

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=LOG_DIR / "etl.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    encoding="utf-8",
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# Database connections
# --------------------------------------------------

def get_warehouse_engine():
    """Create a connection to the local PostgreSQL warehouse."""

    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username=WAREHOUSE_DB["user"],
        password=WAREHOUSE_DB["password"],
        host=WAREHOUSE_DB["host"],
        port=int(WAREHOUSE_DB["port"]),
        database=WAREHOUSE_DB["database"],
    )

    return create_engine(connection_url)


# --------------------------------------------------
# Watermark management
# --------------------------------------------------

def create_watermark_table(engine):
    """Create the ETL watermark tracking table."""

    with engine.begin() as connection:
        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS raw.etl_watermarks (
                table_name TEXT PRIMARY KEY,
                last_updated_at TIMESTAMP
            )
        """))

    print("Watermark table is ready.")


def get_watermark(engine, table_name):
    """Retrieve the last successful ETL timestamp."""

    with engine.connect() as connection:
        result = connection.execute(
            text("""
                SELECT last_updated_at
                FROM raw.etl_watermarks
                WHERE table_name = :table_name
            """),
            {"table_name": table_name},
        ).scalar_one_or_none()

    return result


def update_watermark(engine, table_name, dataframe):
    """Save the latest valid source update timestamp."""

    if dataframe.empty or "updated_at" not in dataframe.columns:
        return

    timestamps = pd.to_datetime(
        dataframe["updated_at"],
        utc=True,
        errors="coerce",
    )

    timestamps = timestamps.dt.tz_localize(None)

    current_time = pd.Timestamp.now(tz="UTC").tz_localize(None)

    valid_timestamps = timestamps[
        timestamps.notna() & (timestamps <= current_time)
    ]

    if valid_timestamps.empty:
        logger.warning(
            "No valid timestamps to update for %s", table_name
        )
        return

    latest_timestamp = valid_timestamps.max()

    with engine.begin() as connection:
        connection.execute(
            text("""
                INSERT INTO raw.etl_watermarks (
                    table_name,
                    last_updated_at
                )
                VALUES (
                    :table_name,
                    :last_updated_at
                )
                ON CONFLICT (table_name)
                DO UPDATE SET
                    last_updated_at = GREATEST(
                        raw.etl_watermarks.last_updated_at,
                        EXCLUDED.last_updated_at
                    )
            """),
            {
                "table_name": table_name,
                "last_updated_at": latest_timestamp,
            },
        )

    logger.info(
        "Watermark updated for %s: %s",
        table_name,
        latest_timestamp,
    )


# --------------------------------------------------
# Incremental extraction with chunking and retries
# --------------------------------------------------

def extract_incremental(source_engine, table_name, watermark):
    """Extract source records in chunks, retrying failures."""

    if watermark is None:
        query = text(f"""
            SELECT *
            FROM shop."{table_name}"
            WHERE updated_at <= CURRENT_TIMESTAMP
        """)
        params = None

    else:
        query = text(f"""
            SELECT *
            FROM shop."{table_name}"
            WHERE updated_at >= :watermark - INTERVAL '5 minutes'
              AND updated_at <= CURRENT_TIMESTAMP
        """)
        params = {"watermark": watermark}

    for attempt in range(1, 4):
        try:
            chunks = pd.read_sql(
                query,
                source_engine,
                params=params,
                chunksize=1000,
            )

            dataframes = list(chunks)

            if dataframes:
                dataframe = pd.concat(
                    dataframes,
                    ignore_index=True,
                )
            else:
                dataframe = pd.DataFrame()

            logger.info(
                "Extracted %s rows from %s",
                len(dataframe),
                table_name,
            )

            print(
                f"Extracted {len(dataframe)} records "
                f"from {table_name}."
            )

            return dataframe

        except Exception as error:
            logger.exception(
                "Extraction attempt %s failed for %s",
                attempt,
                table_name,
            )

            if attempt == 3:
                raise

            print(
                f"Extraction attempt {attempt} failed for "
                f"{table_name}. Retrying in 5 seconds..."
            )

            time.sleep(5)

    raise RuntimeError(f"Extraction failed for {table_name}")


# --------------------------------------------------
# Idempotent warehouse upsert
# --------------------------------------------------

def upsert_table(engine, table_name, primary_key, dataframe):
    """Safely stage, upsert, and clean up records."""

    if dataframe.empty:
        print(f"No new or changed records for {table_name}.")
        return 0

    staging_table = f"_stage_{table_name}"

    columns = list(dataframe.columns)

    quoted_columns = ", ".join(
        f'"{column}"' for column in columns
    )

    update_columns = [
        column for column in columns
        if column != primary_key
    ]

    if update_columns:
        update_clause = ", ".join(
            f'"{column}" = EXCLUDED."{column}"'
            for column in update_columns
        )
        conflict_action = f"DO UPDATE SET {update_clause}"
    else:
        conflict_action = "DO NOTHING"

    upsert_sql = text(f"""
        INSERT INTO raw."{table_name}" ({quoted_columns})
        SELECT {quoted_columns}
        FROM raw."{staging_table}"
        ON CONFLICT ("{primary_key}")
        {conflict_action}
    """)

    # Staging, upsert, and cleanup share one transaction.
    with engine.begin() as connection:
        dataframe.to_sql(
            name=staging_table,
            con=connection,
            schema="raw",
            if_exists="replace",
            index=False,
            chunksize=1000,
        )

        connection.execute(upsert_sql)

        connection.execute(
            text(f'DROP TABLE IF EXISTS raw."{staging_table}"')
        )

    logger.info(
        "Loaded %s rows into raw.%s",
        len(dataframe),
        table_name,
    )

    print(
        f"Successfully upserted {len(dataframe)} "
        f"records into raw.{table_name}."
    )

    return len(dataframe)


# --------------------------------------------------
# Source tables
# --------------------------------------------------

TABLES = {
    "categories": "category_id",
    "customers": "customer_id",
    "addresses": "address_id",
    "products": "product_id",
    "orders": "order_id",
    "order_items": "order_item_id",
    "payments": "payment_id",
}


# --------------------------------------------------
# Main ETL process
# --------------------------------------------------

def main():
    """Run the retail data extraction and loading pipeline."""

    run_start = time.time()

    logger.info("========== ETL RUN STARTED ==========")

    source_engine = None
    warehouse_engine = None

    try:
        source_engine = get_source_engine()
        warehouse_engine = get_warehouse_engine()

        create_watermark_table(warehouse_engine)

        total_read = 0
        total_loaded = 0

        for table_name, primary_key in TABLES.items():
            print(f"\nProcessing {table_name}...")

            logger.info("Starting table: %s", table_name)

            try:
                watermark = get_watermark(
                    warehouse_engine,
                    table_name,
                )

                dataframe = extract_incremental(
                    source_engine,
                    table_name,
                    watermark,
                )

                rows_read = len(dataframe)
                total_read += rows_read

                rows_loaded = upsert_table(
                    warehouse_engine,
                    table_name,
                    primary_key,
                    dataframe,
                )

                total_loaded += rows_loaded

                # Advance watermark only after successful loading.
                update_watermark(
                    warehouse_engine,
                    table_name,
                    dataframe,
                )

                logger.info(
                    "Completed %s | Rows read: %s | Rows loaded: %s",
                    table_name,
                    rows_read,
                    rows_loaded,
                )

            except Exception:
                logger.exception(
                    "ETL failed while processing table: %s",
                    table_name,
                )
                raise

        elapsed = round(time.time() - run_start, 2)

        logger.info(
            "ETL RUN COMPLETED | Rows read: %s | "
            "Rows loaded: %s | Duration: %s seconds",
            total_read,
            total_loaded,
            elapsed,
        )

        print("\nRetail data pipeline completed successfully.")
        print(f"Total rows read: {total_read}")
        print(f"Total rows loaded: {total_loaded}")
        print(f"Duration: {elapsed} seconds")

    except Exception:
        logger.exception("ETL RUN FAILED")
        raise

    finally:
        if source_engine is not None:
            source_engine.dispose()

        if warehouse_engine is not None:
            warehouse_engine.dispose()

        logger.info("========== ETL RUN ENDED ==========")


if __name__ == "__main__":
    main()
