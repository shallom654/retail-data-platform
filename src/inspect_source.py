from sqlalchemy import inspect
from src.extract import get_source_engine

TABLES = [
    "categories",
    "customers",
    "addresses",
    "products",
    "orders",
    "order_items",
    "payments"
]

engine = get_source_engine()

try:
    inspector = inspect(engine)

    for table in TABLES:
        print(f"\n--- {table.upper()} ---")

        columns = inspector.get_columns(table, schema="shop")

        for column in columns:
            print(f"{column['name']}: {column['type']}")

        primary_key = inspector.get_pk_constraint(
            table,
            schema="shop"
        )

        print("PRIMARY KEY:", primary_key["constrained_columns"])

finally:
    engine.dispose()