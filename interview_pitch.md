# Interview Pitch Notes

Rough notes for talking through the portfolio in an interview. Not a script — just reminders.

---

## The short version (30 seconds)

I built this to show practical Python rather than toy examples. All the projects are based on things I actually studied on my Mechanical Engineering degree or came across in rail/operations work. So I can explain the engineering behind them, not just the code.

---

## If they ask "walk me through one project"

**Control systems** is probably the most technically impressive. The interesting part is that I wrote the step response simulation from scratch using a Runge-Kutta integrator rather than using `scipy.signal`. I did that partly to prove I understand what's happening under the hood, and partly because I had issues getting `scipy.signal` to handle one of the system configurations cleanly. The code compares an open-loop plant against a lead-lag controlled closed-loop system and calculates overshoot, settling time, and steady-state error.

**Maintenance dashboard** is probably most relevant for operations/technician roles. It's based on a fault log for digital display assets — the kind of thing you'd find in a rail station or retail environment. I clean the data, calculate SLA pass rate, identify repeat faults, and break it down by severity and CRM source. I also added a Streamlit dashboard so the outputs aren't just CSVs.

---

## If they ask about testing

There are pytest tests for the core calculation functions — Reynolds number, minor loss coefficient, and the KPI output structure. Not comprehensive but enough to catch the obvious things. I'd add more tests if this were production code.

---

## If they ask what I'd improve

- The control systems project could handle more system types — right now it's hardcoded to one plant and one controller. I'd make those configurable.
- The truss solver assumes small deflections and linear elastic behaviour. That's fine for the examples I've used but it'd need extending for anything non-linear.
- I'd add more validation to the maintenance dashboard — at the moment it'll fall over if the CSV columns are named differently.

---

## Things to not say

- Don't say "data-driven" or "data-led" — sounds like buzzwords
- Don't oversell the testing — three tests is not a test suite
- Don't claim the projects are production-ready
