"""Streamlit entry point."""

import os

import streamlit as st

from reports import (
    MAX_ROWS,
    REPORT_LABELS,
    SNOWFLAKE_CONNECTION,
    ExplorerError,
    run_demo,
    run_snowflake,
)


st.set_page_config(page_title="SQL Explorer", layout="wide")
st.title("SQL Explorer")

sources = {"SQLite demo": run_demo}
if os.environ.get(SNOWFLAKE_CONNECTION, "").strip():
    sources["Snowflake"] = run_snowflake
source = st.sidebar.selectbox("Data source", tuple(sources))
if st.session_state.get("source") != source:
    st.session_state.pop("last_report", None)
    st.session_state["source"] = source

if source == "SQLite demo":
    st.caption("Explore fictional facilities tasks in a local SQLite database.")

with st.form("report_filters"):
    report_type, area_filter, row_limit = st.columns((1, 2, 1))
    key = report_type.selectbox(
        "Report", tuple(REPORT_LABELS), format_func=REPORT_LABELS.__getitem__, key="report"
    )
    area = area_filter.text_input("Area contains", max_chars=120, placeholder="All areas", key="area")
    limit = row_limit.number_input(
        "Maximum rows", min_value=1, max_value=MAX_ROWS, value=100, key="limit"
    )
    submit = st.form_submit_button("Run report", type="primary")

if submit:
    st.session_state.pop("last_report", None)
    try:
        with st.spinner("Running report…"):
            report, result = sources[source](key, area, limit)
        st.session_state["last_report"] = (key, area, report, result)
    except (ExplorerError, ValueError) as error:
        st.error(str(error))

if "last_report" in st.session_state:
    ran_key, ran_area, report, result = st.session_state["last_report"]
    st.subheader(REPORT_LABELS[ran_key])
    summary = f"Area contains “{ran_area.strip()}”" if ran_area.strip() else "All areas"
    st.text(f"{source} · {summary} · {len(result.rows):,} rows")
    if result.truncated:
        st.info(f"Results are limited to the first {report.limit:,} rows.")
    if result.rows:
        columns = dict(zip(result.columns, zip(*result.rows)))
        st.dataframe(columns, hide_index=True, width="stretch")
    else:
        st.info("No rows match the selected filters.")
    st.download_button("Download CSV", result.as_csv(), f"{ran_key}.csv", "text/csv")
    with st.expander("View SQL"):
        st.code(report.sql, language="sql")
