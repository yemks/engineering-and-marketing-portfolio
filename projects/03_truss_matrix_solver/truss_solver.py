"""
2D pin-jointed truss solver using the matrix stiffness method.

Reads node and member data from CSV, assembles the global stiffness matrix,
applies boundary conditions, solves for displacements, then works back to
get support reactions and member forces.

The assembly loop is the fiddly part — getting the DOF indexing right
took a few goes. The key thing is each node has two DOFs (x and y), so
node i occupies positions 2i and 2i+1 in the global vectors.
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
NODE_PATH = ROOT / "data" / "truss" / "nodes.csv"
MEMBER_PATH = ROOT / "data" / "truss" / "members.csv"
OUTPUT_DIR = ROOT / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)


def element_stiffness_matrix(x1, y1, x2, y2, area, youngs_modulus):
    """
    4x4 local stiffness matrix for a 2D bar element.
    c and s are the direction cosines.
    """
    length = float(np.hypot(x2 - x1, y2 - y1))
    c = (x2 - x1) / length
    s = (y2 - y1) / length
    coeff = area * youngs_modulus / length

    return coeff * np.array([
        [ c*c,  c*s, -c*c, -c*s],
        [ c*s,  s*s, -c*s, -s*s],
        [-c*c, -c*s,  c*c,  c*s],
        [-c*s, -s*s,  c*s,  s*s],
    ])


def solve_truss(nodes, members):
    node_ids = list(nodes["node"])
    node_index = {nid: i for i, nid in enumerate(node_ids)}
    n_dof = 2 * len(nodes)

    K = np.zeros((n_dof, n_dof))
    F = np.zeros(n_dof)

    # Apply nodal loads to force vector
    for _, node in nodes.iterrows():
        i = node_index[node["node"]]
        F[2*i]     = node["load_x_n"]
        F[2*i + 1] = node["load_y_n"]

    # Assemble global stiffness matrix
    for _, member in members.iterrows():
        n1 = int(member["start_node"])
        n2 = int(member["end_node"])
        nd1 = nodes[nodes["node"] == n1].iloc[0]
        nd2 = nodes[nodes["node"] == n2].iloc[0]

        k_e = element_stiffness_matrix(
            nd1["x_m"], nd1["y_m"],
            nd2["x_m"], nd2["y_m"],
            member["area_m2"],
            member["youngs_modulus_pa"],
        )

        # Global DOF indices for this element
        dofs = [
            2 * node_index[n1],
            2 * node_index[n1] + 1,
            2 * node_index[n2],
            2 * node_index[n2] + 1,
        ]

        for li, gi in enumerate(dofs):
            for lj, gj in enumerate(dofs):
                K[gi, gj] += k_e[li, lj]

    # Find restrained (fixed) DOFs
    restrained = []
    for _, node in nodes.iterrows():
        i = node_index[node["node"]]
        if int(node["fixed_x"]) == 1:
            restrained.append(2*i)
        if int(node["fixed_y"]) == 1:
            restrained.append(2*i + 1)

    free = [i for i in range(n_dof) if i not in restrained]

    # Solve K_ff * u_f = F_f
    K_ff = K[np.ix_(free, free)]
    F_f  = F[free]

    u = np.zeros(n_dof)
    u[free] = np.linalg.solve(K_ff, F_f)

    # Reactions = K*u - F (non-zero only at supports)
    reactions = K @ u - F

    # Build output dataframes
    displacement_rows = []
    reaction_rows = []
    for _, node in nodes.iterrows():
        idx = node_index[node["node"]]
        displacement_rows.append({
            "node":  int(node["node"]),
            "ux_m":  u[2*idx],
            "uy_m":  u[2*idx + 1],
        })
        reaction_rows.append({
            "node":        int(node["node"]),
            "reaction_x_n": reactions[2*idx],
            "reaction_y_n": reactions[2*idx + 1],
        })

    member_rows = []
    for _, member in members.iterrows():
        n1 = int(member["start_node"])
        n2 = int(member["end_node"])
        nd1 = nodes[nodes["node"] == n1].iloc[0]
        nd2 = nodes[nodes["node"] == n2].iloc[0]

        length = float(np.hypot(nd2["x_m"] - nd1["x_m"], nd2["y_m"] - nd1["y_m"]))
        c = (nd2["x_m"] - nd1["x_m"]) / length
        s = (nd2["y_m"] - nd1["y_m"]) / length

        # Axial extension from nodal displacements
        local_u = np.array([
            u[2 * node_index[n1]],
            u[2 * node_index[n1] + 1],
            u[2 * node_index[n2]],
            u[2 * node_index[n2] + 1],
        ])

        axial_extension = np.array([-c, -s, c, s]) @ local_u
        strain  = axial_extension / length
        stress  = member["youngs_modulus_pa"] * strain
        force   = stress * member["area_m2"]

        member_rows.append({
            "member":     int(member["member"]),
            "start_node": n1,
            "end_node":   n2,
            "length_m":   length,
            "axial_force_n": force,
            "stress_pa":  stress,
            "strain":     strain,
            "force_type": "tension" if force >= 0 else "compression",
        })

    return (
        pd.DataFrame(displacement_rows),
        pd.DataFrame(reaction_rows),
        pd.DataFrame(member_rows),
    )


def plot_truss(nodes, members, displacements, scale=200.0):
    """
    Plot original and deflected truss.
    Deflections are scaled up (scale=200 by default) so they're visible —
    real displacements at this scale would be invisible.
    """
    merged = nodes.merge(displacements, on="node")
    coords = {int(row["node"]): row for _, row in merged.iterrows()}

    fig, ax = plt.subplots(figsize=(8, 5))

    for _, member in members.iterrows():
        n1 = int(member["start_node"])
        n2 = int(member["end_node"])
        p1 = coords[n1]
        p2 = coords[n2]

        # Original (dashed)
        ax.plot([p1["x_m"], p2["x_m"]], [p1["y_m"], p2["y_m"]],
                "k--", alpha=0.35, linewidth=1)
        # Deflected
        ax.plot(
            [p1["x_m"] + scale*p1["ux_m"], p2["x_m"] + scale*p2["ux_m"]],
            [p1["y_m"] + scale*p1["uy_m"], p2["y_m"] + scale*p2["uy_m"]],
            "b-", linewidth=1.5,
        )

    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.set_title(f"Truss: original (dashed) and deflected (scale ×{scale})")
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "truss_deflected_shape.png", dpi=180)
    plt.close()


def main():
    nodes   = pd.read_csv(NODE_PATH)
    members = pd.read_csv(MEMBER_PATH)

    displacements, reactions, member_results = solve_truss(nodes, members)

    displacements.to_csv(OUTPUT_DIR  / "truss_nodal_displacements.csv", index=False)
    reactions.to_csv(OUTPUT_DIR      / "truss_support_reactions.csv",   index=False)
    member_results.to_csv(OUTPUT_DIR / "truss_member_results.csv",      index=False)

    plot_truss(nodes, members, displacements)

    cols = ["member", "axial_force_n", "stress_pa", "strain", "force_type"]
    print(member_results[cols].to_string(index=False))
    print("Saved outputs/truss_deflected_shape.png")


if __name__ == "__main__":
    main()
