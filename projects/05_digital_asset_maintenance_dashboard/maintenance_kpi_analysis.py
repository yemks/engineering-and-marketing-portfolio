"""
Digital asset maintenance KPI analysis.

Cleans a fault log CSV and produces:
  - KPI summary (total work orders, SLA pass rate, repeat fault count, etc.)
  - Fault type split bar chart
  - Repeat fault count by asset

The "digital assets" here are things like passenger information screens,
ticket machines, and gate hardware — the kind of kit that gets maintained
on a schedule in rail/transport environments. The dataset is synthetic but
follows the same structure as real maintenance work order exports.
"""

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from src.digital_asset_utils import calculate_kpis, clean_fault_log


DATA_PATH  = ROOT / "data" / "digital_assets" / "maintenance_fault_log.csv"
OUTPUT_DIR = ROOT / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)


def create_plots(df):
    # Fault type split — most common faults first
    fault_counts = df["fault_type"].value_counts()
    plt.figure(figsize=(9, 5))
    fault_counts.plot(kind="bar")
    plt.xlabel("Fault type")
    plt.ylabel("Work orders")
    plt.title("Fault Type Distribution")
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "digital_asset_fault_type_split.png", dpi=180)
    plt.close()

    # Repeat faults per asset — useful for identifying problem hardware
    asset_counts = (
        df.groupby(["asset_id", "location"])
          .size()
          .reset_index(name="fault_count")
          .sort_values("fault_count", ascending=False)
    )
    labels = asset_counts["asset_id"] + " – " + asset_counts["location"]

    plt.figure(figsize=(9, 5))
    plt.bar(labels, asset_counts["fault_count"])
    plt.xlabel("Asset")
    plt.ylabel("Fault count")
    plt.title("Repeat Faults by Asset")
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "digital_asset_repeat_faults.png", dpi=180)
    plt.close()


def main():
    raw     = pd.read_csv(DATA_PATH)
    cleaned = clean_fault_log(raw)
    kpis    = calculate_kpis(cleaned)

    cleaned.to_csv(OUTPUT_DIR / "digital_asset_cleaned_fault_log.csv", index=False)
    pd.DataFrame([kpis]).to_csv(OUTPUT_DIR / "digital_asset_kpis.csv", index=False)

    create_plots(cleaned)

    print("Maintenance KPIs")
    print("-" * 30)
    for key, val in kpis.items():
        # format key as readable label
        label = key.replace("_", " ").title()
        print(f"  {label}: {val}")

    print("\nSaved charts to outputs/")


if __name__ == "__main__":
    main()
