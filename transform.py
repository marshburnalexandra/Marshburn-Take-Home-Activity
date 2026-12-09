import duckdb
import os

if not os.path.exists("bronze.parquet"):
    raise FileNotFoundError("Bronze file 'bronze.parquet' not found.")

website_sessions = duckdb.read_parquet("bronze.parquet")

silver_data = duckdb.sql("""
    SELECT DISTINCT
    
        TRIM(session_id) AS session_id,

        SPLIT_PART(browser_os, '|', 1) AS web_browser,

        SPLIT_PART(browser_os, '|', 2) AS operating_system,

        CONCAT(
        TRIM(SPLIT_PART(browser_os, '|', 1)),
        ' - ',
        TRIM(SPLIT_PART(browser_os, '|', 2))
        ) AS browser_os_combined,

        COALESCE(session_duration_minutes, 0)
        AS session_duration_minutes

    FROM website_sessions

    WHERE session_id IS NOT NULL
        AND TRIM(session_id) != ''
        AND COALESCE(session_duration_minutes, 0) >= 0
    """)

print("\nSILVER LAYER DATA:")
print(silver_data)

duckdb.sql("""
    COPY (
    SELECT DISTINCT
        
            TRIM(session_id) AS session_id,

            COALESCE(
                NULLIF(TRIM(SPLIT_PART(browser_os, '|', 1)), ''),
                'Unknown'
                ) AS web_browser,

            COALESCE(
                NULLIF(TRIM(SPLIT_PART(browser_os, '|', 2)), ''),
                'Unknown'
                ) AS operating_system,

            CONCAT(
                COALESCE(NULLIF(TRIM(SPLIT_PART(browser_os, '|', 1)), ''), 'Unknown'),
                ' - ',
                COALESCE(NULLIF(TRIM(SPLIT_PART(browser_os, '|', 2)), ''), 'Unknown')
                ) AS browser_and_os,
            
            COALESCE(session_duration_minutes, 0) AS session_duration_minutes

    FROM website_sessions

    WHERE session_id IS NOT NULL
    AND TRIM(session_id) != ''
    AND COALESCE(session_duration_minutes, 0) >= 0
    )
    TO 'silver.parquet'
    (FORMAT PARQUET, COMPRESSION ZSTD)
""")

print("\nTransformation completed. Silver layer data saved to 'silver.parquet'.")
print("Silver file created: silver.parquet")