"""
Streamlit dashboard for the digital asset maintenance data.

Run with:
    streamlit run app.py

Nothing fancy — just a quick way to explore the fault log interactively
rather than staring at CSVs.
"""

from pathlib import Path

import pandas as pd
import streamlit as st

from src.digital_asset_utils import calculate_kpis, clean_fault_log


ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "digital_assets" / "maintenance_fault_log.csv"

st.set_page_config(page_title="Asset Maintenance Dashboard", layout="wide")

st.title("Digital Asset Maintenance Dashboard")
st.write("Fault log explorer for digital display and ticketing assets.")

# Load and clean data
raw = pd.read_csv(DATA_PATH)
df  = clean_fault_log(raw)
kpis = calculate_kpis(df)

# KPI strip at the top
st.subheader("Summary KPIs")
cols = st.columns(len(kpis))
for col, (name, value) in zip(cols, kpis.items()):
    col.metric(name.replace("_", " ").title(), value)

st.divider()

# Charts
col1, col2 = st.columns(2)
with col1:
    st.subheader("Fault type split")
    st.bar_chart(df["fault_type"].value_counts())

with col2:
    st.subheader("SLA pass rate by severity")
    sla_by_severity = df.groupby("severity")["sla_met"].mean().mul(100).round(1)
    st.bar_chart(sla_by_severity)

st.subheader("Work order log")
# Most recent first
st.dataframe(
    df.sort_values("opened_at", ascending=False),
    use_container_width=True,
)
