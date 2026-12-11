
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import URL

from src.config import WAREHOUSE_DB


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
        inspector = inspect(engine)

        with engine.begin() as connection:
            for table, key in TABLES.items():

                existing = inspector.get_pk_constraint(
                    table,
                    schema="raw"
                )["constrained_columns"]

                if existing:
                    print(f"{table}: Primary key already exists.")
                    continue

                connection.execute(text(f"""
                    ALTER TABLE raw."{table}"
                    ADD CONSTRAINT "pk_{table}"
                    PRIMARY KEY ("{key}")
                """))

                print(f"{table}: Primary key added on {key}.")

        print("\nPrimary key setup completed.")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
