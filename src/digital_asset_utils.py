from __future__ import annotations

import pandas as pd


def clean_fault_log(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["opened_at"] = pd.to_datetime(df["opened_at"])
    df["closed_at"] = pd.to_datetime(df["closed_at"])
    df["resolution_hours"] = (df["closed_at"] - df["opened_at"]).dt.total_seconds() / 3600
    df["sla_met"] = df["resolution_hours"] <= df["sla_target_hours"]
    df["opened_date"] = df["opened_at"].dt.date
    return df


def calculate_kpis(df: pd.DataFrame) -> dict[str, float | int]:
    return {
        "total_work_orders": int(len(df)),
        "unique_assets": int(df["asset_id"].nunique()),
        "average_resolution_hours": round(float(df["resolution_hours"].mean()), 2),
        "sla_pass_rate_percent": round(float(df["sla_met"].mean() * 100), 2),
        "high_severity_count": int((df["severity"] == "high").sum()),
        "repeat_fault_assets": int((df.groupby("asset_id").size() >= 5).sum()),
    }
