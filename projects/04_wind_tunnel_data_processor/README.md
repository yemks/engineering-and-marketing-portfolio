# 04 Wind Tunnel Data Processor

Converts wind tunnel force and pressure measurements into aerodynamic coefficients.

## What it calculates

- Dynamic pressure: `q = 0.5 * ρ * V²`
- Lift coefficient: `Cl = L / (q * S)`
- Drag coefficient: `Cd = D / (q * S)`
- Efficiency ratio: `Cl/Cd`

The best operating angle is identified from the peak Cl/Cd value.

## Sample data

`aerofoil_force_sample.csv` has lift and drag force measurements across a range of angles of attack for a simple aerofoil section. It's synthetic data but follows the same format you'd get from a force balance in a low-speed tunnel.

For a real flat-plate geometry you'd expect Cl to increase roughly linearly up to stall, with Cl/Cd peaking around 5–8 degrees before drag starts to dominate. The sample data follows that pattern.

## Outputs

- `wind_tunnel_results.csv` — full coefficient table
- `wind_tunnel_coefficients.png` — Cl and Cd vs angle
- `wind_tunnel_cl_cd_ratio.png` — efficiency plot
