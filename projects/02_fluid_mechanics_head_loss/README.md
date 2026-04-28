# 02 Fluid Mechanics Head Loss

Processes pipe fitting data and calculates Reynolds number, friction factor, and the minor loss coefficient K.

The sample data (`fitting_loss_sample.csv`) represents measurements for a 20mm pipe with water at roughly 20°C — the kind of dataset you'd get from a hydraulics bench lab.

## What it does

1. Reads flow rate, pipe diameter, density, and viscosity from the CSV
2. Calculates flow velocity from Q and cross-sectional area
3. Calculates Reynolds number: `Re = ρvD/μ`
4. Estimates friction factor using the Blasius correlation for turbulent flow: `f = 0.3164 / Re^0.25`
5. Calculates minor loss coefficient K from measured head loss: `K = h_L / (v²/2g)`
6. Plots K vs Reynolds number

## Limitations

The Blasius correlation is only valid for smooth turbulent pipe flow (roughly Re 4000–100,000). The sample data sits in that range, but if you feed in laminar flow data it'll switch to `f = 64/Re` instead. The transition zone isn't handled specially.

## Outputs

- `fluid_head_loss_results.csv` — full results table
- `fluid_k_vs_reynolds.png` — K vs Re plot
