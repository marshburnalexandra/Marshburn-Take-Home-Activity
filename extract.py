import duckdb
import os

SOURCE_FILE = "website_sessions.csv"
BRONZE_FILE = "bronze.parquet"

if not os.path.exists(SOURCE_FILE):
    raise FileNotFoundError(f"Source file '{SOURCE_FILE}' not found.")

con = duckdb.connect()

con.execute(f"""
    COPY (
        SELECT *
        FROM read_csv_auto('{SOURCE_FILE}', header = TRUE)
        )
        TO '{BRONZE_FILE}'
        (FORMAT PARQUET);
        """)

print("Extration completed. Data saved to 'bronze.parquet'.")
print(f"Bronze file created: {BRONZE_FILE}")

con.close()