import pandas as pd
from sqlalchemy import text

from src.extract import get_source_engine

engine = get_source_engine()

try:
    query = text("""
        SELECT
            order_item_id,
            updated_at
        FROM shop.order_items
        WHERE updated_at > CURRENT_TIMESTAMP
        ORDER BY updated_at DESC
    """)

    dataframe = pd.read_sql(query, engine)

    print("\nSOURCE DATABASE: FUTURE TIMESTAMP CHECK")
    print("-" * 45)
    print(f"Future-dated records: {len(dataframe)}")

    if not dataframe.empty:
        print(dataframe.to_string(index=False))
    else:
        print("No future-dated records found.")

finally:
    engine.dispose()