"""
Fluid mechanics head loss analysis.

Takes a CSV of pipe fitting measurements and calculates:
  - flow velocity from flow rate and pipe cross-section
  - Reynolds number
  - friction factor (Blasius for turbulent, standard laminar formula)
  - minor loss coefficient K

This is based on the kind of data you'd get from a hydraulics lab.
The fitting_loss_sample.csv has made-up but realistic values for a 20mm pipe.
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "fluid_mechanics" / "fitting_loss_sample.csv"
OUTPUT_DIR = ROOT / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)


def calculate_reynolds_number(rho, velocity, diameter, mu):
    """Re = rho * v * D / mu"""
    return rho * velocity * diameter / mu


def calculate_minor_loss_coefficient(head_loss_m, velocity, gravity=9.81):
    """K = h_L / (v^2 / 2g)"""
    if velocity <= 0:
        raise ValueError("Velocity must be positive.")
    return head_loss_m / ((velocity ** 2) / (2 * gravity))


def estimate_friction_factor_blasius(reynolds_number):
    """
    Blasius correlation for smooth turbulent pipe flow (Re 4000 to ~100000):
        f = 0.3164 / Re^0.25

    Below Re=2300 (laminar) use f = 64/Re.
    The transition zone between 2300 and 4000 is a bit murky — for this
    dataset we don't have any points in that range so I haven't handled it.
    """
    if reynolds_number <= 0:
        raise ValueError("Reynolds number must be positive.")
    if reynolds_number < 2300:
        return 64 / reynolds_number
    return 0.3164 / (reynolds_number ** 0.25)


def analyse_head_loss(df):
    df = df.copy()

    # Calculate cross-sectional area for each pipe diameter
    area = np.pi * (df["pipe_diameter_m"] ** 2) / 4

    df["flow_rate_m3_s"] = df["flow_rate_lps"] / 1000
    df["velocity_m_s"] = df["flow_rate_m3_s"] / area

    df["reynolds_number"] = [
        calculate_reynolds_number(rho, v, d, mu)
        for rho, v, d, mu in zip(
            df["water_density_kg_m3"],
            df["velocity_m_s"],
            df["pipe_diameter_m"],
            df["dynamic_viscosity_pa_s"],
        )
    ]

    df["estimated_friction_factor"] = df["reynolds_number"].apply(estimate_friction_factor_blasius)

    df["minor_loss_coefficient_k"] = [
        calculate_minor_loss_coefficient(h, v)
        for h, v in zip(df["measured_head_loss_m"], df["velocity_m_s"])
    ]

    return df


def create_plot(result):
    plt.figure(figsize=(8, 5))
    plt.scatter(result["reynolds_number"], result["minor_loss_coefficient_k"], zorder=3)
    plt.plot(result["reynolds_number"], result["minor_loss_coefficient_k"], alpha=0.6)
    plt.xlabel("Reynolds number")
    plt.ylabel("Minor loss coefficient K")
    plt.title("Fitting Loss Coefficient vs Reynolds Number")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "fluid_k_vs_reynolds.png", dpi=180)
    plt.close()


def main():
    raw = pd.read_csv(DATA_PATH)
    result = analyse_head_loss(raw)
    result.to_csv(OUTPUT_DIR / "fluid_head_loss_results.csv", index=False)
    create_plot(result)

    cols = ["flow_rate_lps", "velocity_m_s", "reynolds_number", "minor_loss_coefficient_k"]
    print(result[cols].round(4).to_string(index=False))
    print("Saved outputs/fluid_k_vs_reynolds.png")


if __name__ == "__main__":
    main()
