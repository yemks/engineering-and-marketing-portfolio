"""
Runs all five portfolio analyses in sequence and logs the output.

Usage:
    python run_all.py

Results go into outputs/. Should take well under a minute on any normal machine.
"""

from pathlib import Path
import subprocess
import sys

# Scripts to run, in order
PROJECTS = [
    "projects/01_control_systems_analyser/control_response_analysis.py",
    "projects/02_fluid_mechanics_head_loss/head_loss_analysis.py",
    "projects/03_truss_matrix_solver/truss_solver.py",
    "projects/04_wind_tunnel_data_processor/wind_tunnel_analysis.py",
    "projects/05_digital_asset_maintenance_dashboard/maintenance_kpi_analysis.py",
]


def main():
    root = Path(__file__).resolve().parent
    print("Running portfolio analyses...\n")

    for project in PROJECTS:
        script = root / project
        print(f"--- {project}")
        result = subprocess.run(
            [sys.executable, str(script)],
            cwd=root,
        )
        if result.returncode != 0:
            print(f"  !! {project} failed with exit code {result.returncode}")
        print()

    print("Done. Check the outputs/ folder.")


if __name__ == "__main__":
    main()
