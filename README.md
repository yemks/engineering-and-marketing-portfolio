# Python Portfolio — Yassine Elhajji

A collection of Python projects built around problems from my Mechanical Engineering degree and my time working in rail and customer operations.

I started putting this together because I wanted something I could point to in applications — not just "I know Python" but actual working code that does something useful. All five projects are based on topics I either studied properly or worked with directly, so I could check the outputs made sense rather than just hoping they did.

## Projects

| # | Project | Main idea |
|---|---------|-----------|
| 01 | Control Systems Analyser | Simulates open-loop vs closed-loop step response, calculates overshoot and settling time |
| 02 | Fluid Mechanics Head Loss | Reynolds number, Blasius friction factor, minor loss coefficient K from lab-style data |
| 03 | Truss Matrix Solver | Matrix stiffness method to get nodal displacements, reactions, and member forces |
| 04 | Wind Tunnel Data Processor | Lift/drag coefficients and Cl/Cd efficiency from pressure/force measurements |
| 05 | Digital Asset Maintenance Dashboard | Fault log cleaning, SLA tracking, repeat fault analysis — built around a technician workflow |

The engineering projects (01–04) are probably stronger technically. Project 05 is more operational but it's where a lot of my actual work experience shows.

## Running everything

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_all.py
```

Results go into `outputs/`. Should take under a minute to run the lot.

## Dashboard (optional)

```bash
streamlit run app.py
```

This gives a basic interactive view of the maintenance fault data. Nothing fancy but it works.

## What's used

- `pandas` — data cleaning and manipulation
- `numpy` — the maths
- `scipy` — originally used for control system simulation, then replaced with a manual RK4 (explained in that project's README)
- `matplotlib` — all the plots
- `streamlit` — the dashboard
- `pytest` — basic unit tests

## Tests

```bash
pytest tests/
```

Three tests at the moment. Not comprehensive, but they catch the main calculation functions.
