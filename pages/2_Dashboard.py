import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login
from app_model.analysis import DataAnalyzer

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("Dashboard")
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

df = DataAnalyzer(df).add_death_rate()
# choose what to look at
text_columns = list(df.select_dtypes(exclude="number").columns) 
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

default_index = text_columns.index("continent") if "continent" in text_columns else 0
category = st.sidebar.selectbox("Group by (text column)", text_columns, index=default_index)
value = st.sidebar.selectbox("Measure (number column)", number_columns)
ignore_zero = st.sidebar.checkbox("Ignore zero values (zero often means 'not reported')", value=True)

# filter
choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])
if ignore_zero:
    df = df[df[value] != 0]

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()
analyzer = DataAnalyzer(df)


# headline numbers
c1, c2, c3 = st.columns(3)
c1.metric("Rows", len(df))
c2.metric(f"Average {value}", round(df[value].mean(), 2))
c3.metric(f"Highest {value}", df[value].max())

# charts
left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(df[category].value_counts(), color="#ff6b4a")
right.subheader(f"Average {value} per {category}")
right.bar_chart(analyzer.average_by_continent(value, category, ignore_zero), color="#ff6b4a")

st.subheader(f"Every row: {value}")
st.line_chart(df[value].reset_index(drop=True), color="#ff6b4a")