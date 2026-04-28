"""
Control system step response analyser.

Compares an open-loop plant against a lead-lag controlled closed-loop system.
Calculates overshoot, settling time, and steady-state error.

I originally used scipy.signal for this but ran into issues getting it to
handle the closed-loop configuration cleanly, so I ended up writing the
RK4 integrator manually. Took longer but I understand exactly what it's
doing now.

Plant:      G1(s) = 1 / (s^2 + 4s + 20)
Controller: C(s)  = 25*(s + 2) / (s + 8)   (lead-lag, K=25)
"""

from dataclasses import dataclass
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)


@dataclass
class StepMetrics:
    system_name: str
    max_response: float
    overshoot_percent: float
    settling_time_95_s: float
    steady_state_output: float
    steady_state_error: float


def series_tf(num_a, den_a, num_b, den_b):
    """Multiply two transfer functions in series by convolving their coefficients."""
    return np.polymul(num_a, num_b), np.polymul(den_a, den_b)


def closed_loop_tf(open_loop_num, open_loop_den):
    """
    Unity negative feedback: T(s) = G(s) / (1 + G(s))

    The padding here is to handle cases where num and den are different lengths
    before adding them. Spent a while debugging this.
    """
    num = np.asarray(open_loop_num, dtype=float)
    den = np.asarray(open_loop_den, dtype=float)

    if len(num) < len(den):
        num_padded = np.pad(num, (len(den) - len(num), 0))
        den_padded = den
    else:
        den_padded = np.pad(den, (len(num) - len(den), 0))
        num_padded = num

    return num, den_padded + num_padded


def simulate_step_response(num, den, t):
    """
    Simulate a continuous transfer function using controllable canonical
    state-space form with fourth-order Runge-Kutta integration.

    Coefficients should be in descending powers of s.
    The system needs to be proper (order of num <= order of den).
    """
    num = np.asarray(num, dtype=float)
    den = np.asarray(den, dtype=float)

    if den[0] == 0:
        raise ValueError("Leading denominator coefficient can't be zero.")

    # Normalise by leading coefficient
    num = num / den[0]
    den = den / den[0]

    n = len(den) - 1
    if len(num) > n + 1:
        raise ValueError("Improper transfer function — can't simulate this.")

    if len(num) == n + 1:
        d = num[0]
        numerator_remainder = num[1:]
    else:
        d = 0.0
        numerator_remainder = np.pad(num, (n - len(num), 0))

    # Companion matrix form: s^n + a_{n-1}*s^{n-1} + ... + a_0
    a = den[1:][::-1]  # reorder to [a0, a1, ...]
    A = np.zeros((n, n))
    if n > 1:
        A[:-1, 1:] = np.eye(n - 1)
    A[-1, :] = -a

    B = np.zeros(n)
    B[-1] = 1.0

    C = numerator_remainder[::-1]

    x = np.zeros(n)
    y = np.zeros_like(t, dtype=float)

    def deriv(state):
        return A @ state + B

    for i in range(len(t)):
        y[i] = C @ x + d
        if i == len(t) - 1:
            break
        dt = t[i + 1] - t[i]
        k1 = deriv(x)
        k2 = deriv(x + 0.5 * dt * k1)
        k3 = deriv(x + 0.5 * dt * k2)
        k4 = deriv(x + dt * k3)
        x = x + (dt / 6.0) * (k1 + 2*k2 + 2*k3 + k4)

    return y


def calculate_step_metrics(system_name, t, y, target=1.0):
    # Use the last 50 points as the steady-state estimate
    final_value = float(np.mean(y[-50:]))
    max_response = float(np.max(y))

    if final_value != 0:
        overshoot_percent = max(0.0, ((max_response - final_value) / abs(final_value)) * 100)
    else:
        overshoot_percent = 0.0

    # 5% settling band
    tolerance = 0.05 * abs(final_value)
    settling_time = float(t[-1])  # default: never settled
    for idx in range(len(y)):
        if np.all(np.abs(y[idx:] - final_value) <= tolerance):
            settling_time = float(t[idx])
            break

    return StepMetrics(
        system_name=system_name,
        max_response=max_response,
        overshoot_percent=overshoot_percent,
        settling_time_95_s=settling_time,
        steady_state_output=final_value,
        steady_state_error=float(target - final_value),
    )


def simulate_systems():
    t = np.linspace(0, 8, 1000)

    # Plant
    plant_num = np.array([1.0])
    plant_den = np.array([1.0, 4.0, 20.0])
    y_open = simulate_step_response(plant_num, plant_den, t)

    # Lead-lag controller, K=25
    k = 25.0
    controller_num = np.array([k, 2 * k])
    controller_den = np.array([1.0, 8.0])

    ol_num, ol_den = series_tf(controller_num, controller_den, plant_num, plant_den)
    cl_num, cl_den = closed_loop_tf(ol_num, ol_den)
    y_closed = simulate_step_response(cl_num, cl_den, t)

    # TODO: add a PI controller comparison at some point

    response_df = pd.DataFrame({
        "time_s": t,
        "open_loop_response": y_open,
        "lead_lag_closed_loop_response": y_closed,
    })

    metrics = [
        calculate_step_metrics("Open-loop plant", t, y_open),
        calculate_step_metrics("Lead-lag closed-loop", t, y_closed),
    ]
    metrics_df = pd.DataFrame([m.__dict__ for m in metrics])

    return response_df, metrics_df


def create_plot(response_df):
    plt.figure(figsize=(9, 5))
    plt.plot(response_df["time_s"], response_df["open_loop_response"], label="Open-loop plant")
    plt.plot(response_df["time_s"], response_df["lead_lag_closed_loop_response"], label="Lead-lag closed-loop")
    plt.xlabel("Time (s)")
    plt.ylabel("Step response")
    plt.title("Control System Step Response")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "control_system_step_response.png", dpi=180)
    plt.close()


def main():
    response_df, metrics_df = simulate_systems()

    response_df.to_csv(OUTPUT_DIR / "control_system_response.csv", index=False)
    metrics_df.to_csv(OUTPUT_DIR / "control_system_metrics.csv", index=False)
    create_plot(response_df)

    print(metrics_df.to_string(index=False))
    print("Saved outputs/control_system_step_response.png")


if __name__ == "__main__":
    main()
