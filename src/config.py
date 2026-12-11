import os
from dotenv import load_dotenv

load_dotenv()

SOURCE_DB = {
    "host": os.getenv("SOURCE_DB_HOST"),
    "port": os.getenv("SOURCE_DB_PORT"),
    "database": os.getenv("SOURCE_DB_NAME"),
    "user": os.getenv("SOURCE_DB_USER"),
    "password": os.getenv("SOURCE_DB_PASSWORD"),
}

WAREHOUSE_DB = {
    "host": os.getenv("WAREHOUSE_DB_HOST", "localhost"),
    "port": os.getenv("WAREHOUSE_DB_PORT", "5432"),
    "database": os.getenv("WAREHOUSE_DB_NAME", "retail_dw"),
    "user": os.getenv("WAREHOUSE_DB_USER"),
    "password": os.getenv("WAREHOUSE_DB_PASSWORD"),
}