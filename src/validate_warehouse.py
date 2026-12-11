from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from src.config import WAREHOUSE_DB

url = URL.create(
    "postgresql+psycopg2",
    username=WAREHOUSE_DB["user"],
    password=WAREHOUSE_DB["password"],
    host=WAREHOUSE_DB["host"],
    port=int(WAREHOUSE_DB["port"]),
    database=WAREHOUSE_DB["database"],
)

engine = create_engine(url)

with engine.connect() as connection:
    tables = connection.execute(text("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'raw'
        ORDER BY table_name
    """)).fetchall()

    print("\nWAREHOUSE TABLE VALIDATION")
    print("-" * 40)

    for table in tables:
        table_name = table[0]

        count = connection.execute(
            text(f'SELECT COUNT(*) FROM raw."{table_name}"')
        ).scalar()

        print(f"{table_name}: {count} rows")

engine.dispose()