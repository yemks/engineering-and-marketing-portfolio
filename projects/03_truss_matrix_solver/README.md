# 03 Truss Matrix Solver

Solves a 2D pin-jointed truss using the direct stiffness (matrix) method.

Reads node coordinates, connectivity, material properties, loads, and boundary conditions from two CSVs and returns nodal displacements, support reactions, and member forces.

## How it works

1. Build a 4×4 element stiffness matrix for each member using direction cosines
2. Assemble into the global stiffness matrix K (size 2n × 2n for n nodes)
3. Apply boundary conditions by identifying restrained DOFs
4. Partition and solve: `K_ff * u_f = F_f`
5. Recover reactions: `R = K*u - F`
6. Back-calculate member extension, strain, stress, and axial force

The hardest part to get right was the DOF indexing during assembly — each node has two DOFs (x and y), so node i maps to global positions 2i and 2i+1. It's straightforward once you see it but easy to get off-by-one on.

## Input files

- `data/truss/nodes.csv` — node ID, coordinates, loads, boundary conditions
- `data/truss/members.csv` — member ID, start/end nodes, area, Young's modulus

## Outputs

- `truss_nodal_displacements.csv`
- `truss_support_reactions.csv`
- `truss_member_results.csv` — includes tension/compression classification
- `truss_deflected_shape.png` — original (dashed) vs deflected shape (scaled ×200)
