"""
Wind tunnel data processor.

Converts raw force and tunnel measurements into lift/drag coefficients
and plots Cl, Cd, and the Cl/Cd efficiency ratio against angle of attack.

The sample data is for a symmetric-ish aerofoil section at a low Reynolds number.
Best Cl/Cd is usually somewhere around 5-8 degrees for a flat plate geometry.
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "wind_tunnel" / "aerofoil_force_sample.csv"
OUTPUT_DIR = ROOT / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)


def calculate_coefficients(df):
    df = df.copy()

    # Dynamic pressure q = 0.5 * rho * V^2
    df["dynamic_pressure_pa"] = 0.5 * df["air_density_kg_m3"] * df["wind_speed_m_s"] ** 2

    df["cl"] = df["lift_n"]  / (df["dynamic_pressure_pa"] * df["wing_area_m2"])
    df["cd"] = df["drag_n"]  / (df["dynamic_pressure_pa"] * df["wing_area_m2"])
    df["cl_cd_ratio"] = df["cl"] / df["cd"]

    return df


def plot_coefficients(result):
    # Cl and Cd vs angle
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(result["angle_deg"], result["cl"], marker="o", label="Cl (lift)")
    ax.plot(result["angle_deg"], result["cd"], marker="o", label="Cd (drag)")
    ax.set_xlabel("Angle of attack (deg)")
    ax.set_ylabel("Coefficient")
    ax.set_title("Aerodynamic Coefficients vs Angle of Attack")
    ax.grid(True, alpha=0.3)
    ax.legend()
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "wind_tunnel_coefficients.png", dpi=180)
    plt.close()

    # Efficiency ratio (Cl/Cd) — this is the useful one for finding best operating angle
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(result["angle_deg"], result["cl_cd_ratio"], marker="o", color="tab:green")
    ax.set_xlabel("Angle of attack (deg)")
    ax.set_ylabel("Cl / Cd")
    ax.set_title("Aerodynamic Efficiency (Cl/Cd) vs Angle of Attack")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "wind_tunnel_cl_cd_ratio.png", dpi=180)
    plt.close()


def main():
    raw = pd.read_csv(DATA_PATH)
    result = calculate_coefficients(raw)
    result.to_csv(OUTPUT_DIR / "wind_tunnel_results.csv", index=False)
    plot_coefficients(result)

    best = result.loc[result["cl_cd_ratio"].idxmax()]
    print(result[["angle_deg", "cl", "cd", "cl_cd_ratio"]].round(4).to_string(index=False))
    print(f"\nBest Cl/Cd at {best['angle_deg']} degrees (ratio = {best['cl_cd_ratio']:.2f})")
    print("Saved outputs/wind_tunnel_coefficients.png and wind_tunnel_cl_cd_ratio.png")


if __name__ == "__main__":
    main()
