"""
Basic unit tests for the core calculation functions.

Not comprehensive — mainly checking that the key functions return sensible
values rather than testing every edge case. I'd add more if this were
going into a production codebase.

Run with: pytest tests/
"""

import importlib.util
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]


def load_module(relative_path, name):
    """Helper to import a script as a module by file path."""
    spec = importlib.util.spec_from_file_location(name, ROOT / relative_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_minor_loss_coefficient_is_positive():
    """K should always be positive for a positive head loss and velocity."""
    m = load_module(
        "projects/02_fluid_mechanics_head_loss/head_loss_analysis.py",
        "head_loss_analysis",
    )
    k = m.calculate_minor_loss_coefficient(head_loss_m=0.5, velocity=1.2)
    assert k > 0


def test_reynolds_number_calculation():
    """
    For water at ~20°C (rho=998, mu=0.001002) through a 20mm pipe at 1 m/s:
    Re = 998 * 1.0 * 0.02 / 0.001002 ≈ 19920
    """
    m = load_module(
        "projects/02_fluid_mechanics_head_loss/head_loss_analysis.py",
        "head_loss_analysis",
    )
    re = m.calculate_reynolds_number(rho=998, velocity=1.0, diameter=0.02, mu=0.001002)
    assert 19000 < re < 21000, f"Expected ~19920, got {re:.0f}"


def test_digital_asset_kpi_keys_present():
    """Check that the KPI dict has at least the fields I'm relying on elsewhere."""
    from src.digital_asset_utils import calculate_kpis, clean_fault_log

    raw = pd.read_csv(ROOT / "data" / "digital_assets" / "maintenance_fault_log.csv")
    df  = clean_fault_log(raw)
    kpis = calculate_kpis(df)

    assert "total_work_orders" in kpis
    assert "sla_pass_rate_percent" in kpis
    assert kpis["total_work_orders"] == len(df)
