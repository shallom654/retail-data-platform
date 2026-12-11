from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from src.config import WAREHOUSE_DB


PRIMARY_KEYS = {
    "addresses": "address_id",
    "categories": "category_id",
    "customers": "customer_id",
    "order_items": "order_item_id",
    "orders": "order_id",
    "payments": "payment_id",
    "products": "product_id",
}


def main():
    url = URL.create(
        "postgresql+psycopg2",
        username=WAREHOUSE_DB["user"],
        password=WAREHOUSE_DB["password"],
        host=WAREHOUSE_DB["host"],
        port=int(WAREHOUSE_DB["port"]),
        database=WAREHOUSE_DB["database"],
    )

    engine = create_engine(url)

    try:
        print("\nWAREHOUSE DATA QUALITY REPORT")
        print("=" * 45)

        with engine.connect() as connection:
            for table, primary_key in PRIMARY_KEYS.items():

                result = connection.execute(text(f"""
                    SELECT
                        COUNT(*) AS total_rows,
                        COUNT(*) FILTER (
                            WHERE "{primary_key}" IS NULL
                        ) AS missing_keys,
                        COUNT("{primary_key}") -
                        COUNT(DISTINCT "{primary_key}") AS duplicate_keys
                    FROM raw."{table}"
                """)).fetchone()

                print(f"\nTable: {table}")
                print(f"Total rows: {result[0]}")
                print(f"Missing primary keys: {result[1]}")
                print(f"Duplicate primary keys: {result[2]}")

        print("\nData quality checks completed.")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()