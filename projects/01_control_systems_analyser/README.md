# 01 Control Systems Analyser

Simulates the step response of a second-order plant and compares it against a lead-lag controlled closed-loop system.

**Plant:** `G(s) = 1 / (s² + 4s + 20)`  
**Controller:** `C(s) = 25*(s + 2) / (s + 8)`

Calculates overshoot, 95% settling time, steady-state output, and steady-state error for both.

## Notes

I originally tried using `scipy.signal.lti` for this but had trouble with the closed-loop configuration, so I ended up writing a Runge-Kutta (RK4) integrator directly. It's a bit more code but it's cleaner and I can see exactly what's happening at each step.

The state-space form I'm using is the controllable canonical form — if that's unfamiliar, the [Wikipedia article on state-space representation](https://en.wikipedia.org/wiki/State-space_representation) covers it clearly.

## Outputs

- `control_system_response.csv` — time series of both responses
- `control_system_metrics.csv` — performance metrics table
- `control_system_step_response.png` — comparison plot
