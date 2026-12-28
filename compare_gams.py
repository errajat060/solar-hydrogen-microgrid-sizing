"""Verify a GAMS CSV against the Python example and check capacity uniqueness."""

import argparse
import csv

import numpy as np
from scipy.optimize import linprog

from example import example_inputs
from model import _build_problem, solve


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gams_csv", help="CSV written by gams/solar_hydrogen.gms")
    args = parser.parse_args()
    with open(args.gams_csv, newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    inputs = example_inputs()
    if len(rows) != len(inputs.load_kw) or [int(row["hour"]) for row in rows] != list(range(len(rows))):
        raise ValueError("GAMS CSV must contain one ordered row per example hour")

    def column(name):
        values = np.array([float(row[name]) for row in rows])
        if not np.all(np.isfinite(values)):
            raise ValueError(f"Nonfinite values in {name}")
        return values

    capacity_names = ("pv_kw", "electrolyzer_kw", "fuel_cell_kw", "tank_kg")
    capacities = np.array([column(name)[0] for name in capacity_names])
    reported_cost = column("cost")[0]
    for name in (*capacity_names, "cost"):
        if not np.allclose(column(name), column(name)[0], rtol=0, atol=1e-9):
            raise ValueError(f"Inconsistent {name} across rows")
    vector = np.concatenate((capacities, column("pv_used_kw"), column("el_used_kw"),
                             column("fc_used_kw"), column("h2_end_kg")))
    objective, ub, eq, rhs = _build_problem(inputs)
    equality_error = np.max(np.abs(eq @ vector - rhs))
    inequality_error = max(0.0, float(np.max(ub @ vector)), float(-np.min(vector)))
    python_result = solve(inputs)
    cost_error = abs(objective @ vector - reported_cost)
    if max(equality_error, inequality_error, cost_error,
           abs(reported_cost - python_result.objective_cost_per_cycle)) > 1e-6:
        raise ValueError("GAMS solution failed feasibility, cost or optimal-objective comparison")
    print(f"Maximum equality residual: {equality_error:.3g}")
    print(f"Maximum bound/inequality violation: {inequality_error:.3g}")
    print(f"Python objective: {python_result.objective_cost_per_cycle:.10f}; GAMS: {reported_cost:.10f}")

    # Bound objective near optimum, then minimize/maximize each capacity.
    # This establishes numerical uniqueness to the stated tolerance, not a proof.
    tolerance = 1e-7
    upper = np.vstack((ub, objective))
    limits = np.r_[np.zeros(len(ub)), python_result.objective_cost_per_cycle + tolerance]
    py_caps = (python_result.pv_kw, python_result.electrolyzer_kw,
               python_result.fuel_cell_kw, python_result.tank_kg)
    for i, name in enumerate(capacity_names):
        direction = np.zeros(len(objective))
        direction[i] = 1
        extremes = []
        for sign in (1, -1):
            result = linprog(sign * direction, A_ub=upper, b_ub=limits,
                             A_eq=eq, b_eq=rhs, bounds=(0, None), method="highs")
            if not result.success:
                raise RuntimeError(f"Capacity range solve failed for {name}: {result.message}")
            extremes.append(result.x[i])
        width = extremes[1] - extremes[0]
        unique = width < 1e-4
        print(f"{name}: Python {py_caps[i]:.8f}; GAMS {capacities[i]:.8f}; "
              f"near-optimal range width {width:.3g}; numerically unique: {unique}")
        if unique and abs(py_caps[i] - capacities[i]) > 1e-4:
            raise ValueError(f"Unique capacity mismatch: {name}")


if __name__ == "__main__":
    main()
