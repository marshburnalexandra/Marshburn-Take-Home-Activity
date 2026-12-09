from pathlib import Path

import duckdb
import streamlit as st


ROOT = Path(__file__).resolve().parent
DATASETS = {
    "Silver (cleaned)": ROOT / "silver.parquet",
    "Bronze (raw)": ROOT / "bronze.parquet",
}

st.set_page_config(page_title="Website Sessions Dashboard", page_icon="📊", layout="wide")
st.title("Website Sessions Dashboard")
st.caption("Explore website sessions with DuckDB SQL. The dashboard reads the project’s Parquet layers directly and does not use pandas.")

@st.cache_resource
def get_connection():
    return duckdb.connect(database=":memory:")


con = get_connection()
available = {label: path for label, path in DATASETS.items() if path.exists()}
if not available:
    st.error("No Parquet files found. Run the extract and transform scripts first.")
    st.stop()

layer = st.sidebar.radio("Data layer", list(available), index=0)
path = available[layer]
escaped_path = str(path).replace("'", "''")
con.execute(f"CREATE OR REPLACE VIEW activity AS SELECT * FROM read_parquet('{escaped_path}')")

total_rows = con.execute("SELECT COUNT(*) FROM activity").fetchone()[0]
schema = con.execute("DESCRIBE activity").fetchall()
column_names = [row[0] for row in schema]

st.subheader(f"{layer} overview")
if layer.startswith("Silver"):
    sessions, unique_sessions, avg_duration = con.execute(
        "SELECT COUNT(*), COUNT(DISTINCT session_id), ROUND(AVG(session_duration_minutes), 2) FROM activity"
    ).fetchone()
    first, second, third, fourth = st.columns(4)
    first.metric("Clean sessions", f"{sessions:,}")
    second.metric("Unique session IDs", f"{unique_sessions:,}")
    third.metric("Average duration", f"{avg_duration or 0:,.2f} min")
    fourth.metric("Columns", f"{len(column_names)}")

    chart_col, table_col = st.columns(2)
    with chart_col:
        st.markdown("#### Sessions by browser")
        browser_counts = con.execute("""
            SELECT web_browser, COUNT(*) AS sessions
            FROM activity
            GROUP BY web_browser
            ORDER BY sessions DESC
        """).to_arrow_table()
        st.bar_chart(browser_counts, x="web_browser", y="sessions")
    with table_col:
        st.markdown("#### Average duration by operating system")
        os_duration = con.execute("""
            SELECT operating_system,
                   ROUND(AVG(session_duration_minutes), 2) AS avg_minutes,
                   COUNT(*) AS sessions
            FROM activity
            GROUP BY operating_system
            ORDER BY avg_minutes DESC
        """).to_arrow_table()
        st.dataframe(os_duration, use_container_width=True, hide_index=True)
else:
    st.metric("Raw rows", f"{total_rows:,}")
    st.info("Switch to the Silver layer for cleaned session metrics and browser/OS charts.")

with st.expander("Data preview and schema"):
    st.markdown("**Schema**")
    st.dataframe(con.execute("DESCRIBE activity").to_arrow_table(), use_container_width=True, hide_index=True)
    st.markdown("**First 100 rows**")
    st.dataframe(con.execute("SELECT * FROM activity LIMIT 100").to_arrow_table(), use_container_width=True, hide_index=True)

st.subheader("Run a DuckDB SQL query")
st.caption("Query the selected layer through the `activity` view. For example: `SELECT web_browser, COUNT(*) FROM activity GROUP BY 1 ORDER BY 2 DESC`.")
query = st.text_area(
    "SQL query",
    value="SELECT * FROM activity LIMIT 20",
    height=110,
    label_visibility="collapsed",
)
if st.button("Run query", type="primary"):
    try:
        result = con.execute(query).to_arrow_table()
        st.success(f"Returned {result.num_rows:,} rows and {result.num_columns:,} columns")
        st.dataframe(result, use_container_width=True, hide_index=True)
    except Exception as error:
        st.error(f"Query failed: {error}")
