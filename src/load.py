import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from src.config import SOURCE_DB, WAREHOUSE_DB
from src.extract import get_source_engine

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
    """Retrieve the last successful ETL timestamp for a table."""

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
def extract_incremental(source_engine, table_name, watermark):
    """Extract records while excluding future-dated timestamps."""

    if watermark is None:
        query = text(f"""
            SELECT *
            FROM shop."{table_name}"
            WHERE updated_at <= CURRENT_TIMESTAMP
        """)
        dataframe = pd.read_sql(query, source_engine)

    else:
        query = text(f"""
            SELECT *
            FROM shop."{table_name}"
            WHERE updated_at >= :watermark - INTERVAL '5 minutes'
              AND updated_at <= CURRENT_TIMESTAMP
        """)

        dataframe = pd.read_sql(
            query,
            source_engine,
            params={"watermark": watermark},
        )

    print(
        f"Extracted {len(dataframe)} records "
        f"from {table_name}."
    )

    return dataframe

def update_watermark(engine, table_name, dataframe):
    """Save the latest valid source update timestamp."""

    if dataframe.empty:
        return

    timestamps = pd.to_datetime(
        dataframe["updated_at"],
        utc=True,
        errors="coerce"
    )

    timestamps = timestamps.dt.tz_localize(None)

    current_time = pd.Timestamp.now(tz="UTC").tz_localize(None)

    valid_timestamps = timestamps[
        timestamps.notna() & (timestamps <= current_time)
    ]

    if valid_timestamps.empty:
        print(f"No valid timestamps to update for {table_name}.")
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
            }
        )

    print(
        f"Watermark updated for {table_name}: "
        f"{latest_timestamp}"
    )
def upsert_table(engine, table_name, primary_key, dataframe):
    """Safely stage, upsert, and clean up records."""

    if dataframe.empty:
        print(f"No new or changed records for {table_name}.")
        return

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

    # Keep staging, upsert, and cleanup in one transaction.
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

    print(
        f"Successfully upserted {len(dataframe)} "
        f"records into raw.{table_name}."
    )

TABLES = {
    "categories": "category_id",
    "customers": "customer_id",
    "addresses": "address_id",
    "products": "product_id",
    "orders": "order_id",
    "order_items": "order_item_id",
    "payments": "payment_id",
}


def main():
    """Run the retail data extraction and loading pipeline."""

    source_engine = get_source_engine()
    warehouse_engine = get_warehouse_engine()

    try:
        create_watermark_table(warehouse_engine)

        for table_name, primary_key in TABLES.items():
            print(f"\nProcessing {table_name}...")

            watermark = get_watermark(
                warehouse_engine,
                table_name,
            )

            dataframe = extract_incremental(
                source_engine,
                table_name,
                watermark,
            )

            upsert_table(
                warehouse_engine,
                table_name,
                primary_key,
                dataframe,
            )

            update_watermark(
                warehouse_engine,
                table_name,
                dataframe,
            )

        print("\nRetail data pipeline completed successfully.")

    finally:
        source_engine.dispose()
        warehouse_engine.dispose()


if __name__ == "__main__":
    main()
