import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

from src.config import SOURCE_DB


def get_source_engine():
    """Create a read-only connection to the Supabase source database."""

    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username=SOURCE_DB["user"],
        password=SOURCE_DB["password"],
        host=SOURCE_DB["host"],
        port=int(SOURCE_DB["port"]),
        database=SOURCE_DB["database"],
        query={"sslmode": "require"}
    )

    return create_engine(connection_url)


def extract_table(table_name):
    """Extract all rows from one table in the shop schema."""

    engine = get_source_engine()

    try:
        query = f'SELECT * FROM shop."{table_name}"'

        dataframe = pd.read_sql(query, engine)

        print(f"Extracted {len(dataframe)} rows from {table_name}")

        return dataframe

    finally:
        engine.dispose()


if __name__ == "__main__":
    tables = [
        "categories",
        "customers",
        "addresses",
        "products",
        "orders",
        "order_items",
        "payments"
    ]

    for table in tables:
        extract_table(table)