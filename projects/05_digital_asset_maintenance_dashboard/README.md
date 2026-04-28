# 05 Digital Asset Maintenance Dashboard

Cleans and analyses a maintenance fault log for digital display assets — screens, ticket machines, gate hardware, that kind of thing.

This is the most operations-focused project. The structure (work orders, SLA tracking, repeat faults, CRM source) mirrors the kind of data I've seen in rail/transport maintenance environments.

## What it produces

**KPIs:**
- Total work orders
- SLA pass rate (%)
- Average close time
- Number of repeat faults
- Fault type split
- Source/CRM split

**Charts:**
- Fault type distribution bar chart
- Repeat fault count by asset and location

**Streamlit dashboard** (`app.py` at the repo root) — interactive view with the same KPIs and charts plus the full work order table.

## Data

`maintenance_fault_log.csv` is a synthetic dataset with ~200 work orders across a handful of assets at different sites. It includes:

- Asset ID and location
- Fault type and severity
- Opened/closed timestamps
- SLA met flag
- CRM source (call, email, auto-alert, etc.)

## Notes

The `clean_fault_log` and `calculate_kpis` functions live in `src/digital_asset_utils.py` so they can be imported by both the analysis script and the Streamlit app without duplication.

If you change the CSV column names it'll break — there's no schema validation at the moment.
