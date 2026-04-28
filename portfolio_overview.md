# Portfolio Overview

## Why I built this

I wanted something concrete to show in job applications, especially for engineering, operations, or technical analyst roles. A lot of Python tutorials focus on generic stuff that doesn't really demonstrate domain knowledge. These projects are all based on things I've actually studied or worked with, which means I can talk through the engineering behind them, not just the code.

## Project choices and reasoning

**Control systems** — this came directly from my degree. We did a lot of transfer function analysis and I wanted to show I could implement that from scratch rather than just calling `scipy.signal.step`. The RK4 simulation took longer than expected to get working properly but I think it's a stronger example because of it.

**Fluid mechanics** — again, straight from the lab. Reynolds number, Blasius approximation, minor loss coefficients — standard pipe flow stuff. The goal was to show that I can take a lab data sheet and turn it into a clean, reproducible analysis rather than doing it manually in Excel.

**Truss analysis** — I included this specifically because the matrix stiffness method shows numerical methods and linear algebra in a way that's recognisable to any engineering interviewer. It's probably the most maths-heavy project. I kept the dataset small so the output is easy to verify by hand.

**Wind tunnel processing** — shorter script but shows a different skill: converting raw force/pressure measurements into aerodynamic coefficients and identifying the best operating angle from the Cl/Cd ratio. This kind of data processing is common in aerospace and automotive testing.

**Digital asset maintenance dashboard** — this one is more operations-focused. The dataset is a fake fault log for digital display assets (screens, ticket machines, that kind of thing) across different sites. It's similar to work order data I've dealt with in a rail/operations context. I added SLA tracking and repeat fault analysis because those are the things that actually matter in a technician or operations analyst role.

## How I'd use this in an interview

I'd walk through whichever project is most relevant to the role and explain the engineering or operations problem first, then show how the code solves it. I find it easier to talk about code when I can start from the problem rather than the implementation.

If they want to see something live I'd run `run_all.py` and go through the outputs, or pull up the Streamlit dashboard for the maintenance project.
