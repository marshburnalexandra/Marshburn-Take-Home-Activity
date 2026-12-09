# Website Sessions Take-Home Activity

This project converts website session records from CSV to Parquet, cleans them with DuckDB, and presents the cleaned data in a Streamlit dashboard. The analysis uses DuckDB SQL directly and does not use pandas.

## Setup and run

```bash
python -m pip install -r requirements.txt
python extract.py
python transform.py
streamlit run app.py
```

The dashboard defaults to the cleaned Silver layer. Use the sidebar to switch between raw Bronze and cleaned Silver data. The Silver view includes session totals, unique session IDs, average session duration, sessions by browser, and average duration by operating system. The SQL panel exposes the selected Parquet file through DuckDB as the `activity` view.
