"""Linear capacity sizing for a synthetic, islanded solar-hydrogen microgrid."""

from dataclasses import dataclass

import numpy as np
from scipy.optimize import linprog


@dataclass(frozen=True)
class Inputs:
    load_kw: tuple[float, ...]
    solar_capacity_factor: tuple[float, ...]
    # Capital recovery and fixed costs expressed per modeled cycle.
    pv_cost_per_kw: float
    electrolyzer_cost_per_kw: float
    fuel_cell_cost_per_kw: float
    tank_cost_per_kg: float
    step_hours: float = 1.0
    electrolyzer_kwh_per_kg: float = 50.0
    fuel_cell_kwh_per_kg: float = 18.0


@dataclass(frozen=True)
class Solution:
    pv_kw: float
    electrolyzer_kw: float
    fuel_cell_kw: float
    tank_kg: float
    pv_used_kw: np.ndarray
    electrolyzer_power_kw: np.ndarray
    fuel_cell_power_kw: np.ndarray
    hydrogen_end_kg: np.ndarray
    objective_cost_per_cycle: float


def _build_problem(inputs: Inputs):
    load = np.asarray(inputs.load_kw, dtype=float)
    sun = np.asarray(inputs.solar_capacity_factor, dtype=float)
    if load.ndim != 1 or len(load) == 0 or sun.shape != load.shape:
        raise ValueError("load and solar capacity factor must be nonempty equal-length vectors")
    if not np.all(np.isfinite(load)) or np.any(load < 0):
        raise ValueError("load must be finite and nonnegative")
    if not np.all(np.isfinite(sun)) or np.any((sun < 0) | (sun > 1)):
        raise ValueError("solar capacity factors must be finite and between 0 and 1")
    costs = np.asarray([
        inputs.pv_cost_per_kw, inputs.electrolyzer_cost_per_kw,
        inputs.fuel_cell_cost_per_kw, inputs.tank_cost_per_kg,
    ], dtype=float)
    if not np.all(np.isfinite(costs)) or np.any(costs <= 0):
        raise ValueError("capacity costs must be finite and positive")
    physical = np.asarray([
        inputs.step_hours, inputs.electrolyzer_kwh_per_kg,
        inputs.fuel_cell_kwh_per_kg,
    ], dtype=float)
    if not np.all(np.isfinite(physical)) or np.any(physical <= 0):
        raise ValueError("step length and conversion coefficients must be finite and positive")
    if inputs.fuel_cell_kwh_per_kg >= inputs.electrolyzer_kwh_per_kg:
        raise ValueError("hydrogen round-trip efficiency must be below 100%")

    n = len(load)
    # Four capacities, then n values for PV use, electrolysis, fuel-cell output,
    # and end-of-interval storage.
    pv, el, fc, tank = 0, 1, 2, 3
    pv_use, el_use, fc_use, inventory = 4, 4 + n, 4 + 2 * n, 4 + 3 * n
    size = 4 + 4 * n
    objective = np.zeros(size)
    objective[:4] = costs
    eq = np.zeros((2 * n, size))
    rhs = np.zeros(2 * n)
    ub = np.zeros((4 * n, size))
    for t in range(n):
        eq[t, pv_use + t] = 1
        eq[t, fc_use + t] = 1
        eq[t, el_use + t] = -1
        rhs[t] = load[t]
        eq[n + t, inventory + t] += 1
        eq[n + t, inventory + (t - 1) % n] -= 1
        eq[n + t, el_use + t] = -inputs.step_hours / inputs.electrolyzer_kwh_per_kg
        eq[n + t, fc_use + t] = inputs.step_hours / inputs.fuel_cell_kwh_per_kg
        ub[t, pv_use + t], ub[t, pv] = 1, -sun[t]
        ub[n + t, el_use + t], ub[n + t, el] = 1, -1
        ub[2 * n + t, fc_use + t], ub[2 * n + t, fc] = 1, -1
        ub[3 * n + t, inventory + t], ub[3 * n + t, tank] = 1, -1

    return objective, ub, eq, rhs


def solve(inputs: Inputs) -> Solution:
    """Minimize per-cycle capacity cost while meeting every load interval."""
    objective, ub, eq, rhs = _build_problem(inputs)
    n = len(inputs.load_kw)
    pv, el, fc, tank = 0, 1, 2, 3
    pv_use, el_use, fc_use, inventory = 4, 4 + n, 4 + 2 * n, 4 + 3 * n
    result = linprog(objective, A_ub=ub, b_ub=np.zeros(4 * n),
                     A_eq=eq, b_eq=rhs, bounds=(0, None), method="highs")
    if not result.success:
        raise RuntimeError(f"Optimization failed (status {result.status}): {result.message}")
    x = result.x
    return Solution(
        pv_kw=x[pv], electrolyzer_kw=x[el], fuel_cell_kw=x[fc], tank_kg=x[tank],
        pv_used_kw=x[pv_use:el_use], electrolyzer_power_kw=x[el_use:fc_use],
        fuel_cell_power_kw=x[fc_use:inventory], hydrogen_end_kg=x[inventory:],
        objective_cost_per_cycle=result.fun,
    )
