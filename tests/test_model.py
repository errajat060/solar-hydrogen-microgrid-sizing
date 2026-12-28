from dataclasses import replace

import numpy as np
import pytest

from example import example_inputs
from model import Inputs, solve


def case(**changes):
    base = Inputs(
        load_kw=(0, 1), solar_capacity_factor=(1, 0),
        pv_cost_per_kw=1, electrolyzer_cost_per_kw=1,
        fuel_cell_cost_per_kw=1, tank_cost_per_kg=1,
    )
    return replace(base, **changes)


def test_two_interval_problem_has_known_optimum():
    result = solve(case())
    assert result.pv_kw == pytest.approx(50 / 18)
    assert result.electrolyzer_kw == pytest.approx(50 / 18)
    assert result.fuel_cell_kw == pytest.approx(1)
    assert result.tank_kg == pytest.approx(1 / 18)
    assert result.objective_cost_per_cycle == pytest.approx(2 * 50 / 18 + 1 + 1 / 18)


def test_energy_balances_and_capacity_limits_with_half_hour_intervals():
    inputs = case(load_kw=(1, 2, 1, 2), solar_capacity_factor=(.5, 1, 0, 0),
                  step_hours=.5)
    r = solve(inputs)
    np.testing.assert_allclose(r.pv_used_kw + r.fuel_cell_power_kw,
                               np.array(inputs.load_kw) + r.electrolyzer_power_kw,
                               atol=1e-8)
    delta = inputs.step_hours * (r.electrolyzer_power_kw / inputs.electrolyzer_kwh_per_kg
                                - r.fuel_cell_power_kw / inputs.fuel_cell_kwh_per_kg)
    np.testing.assert_allclose(r.hydrogen_end_kg - np.roll(r.hydrogen_end_kg, 1),
                               delta, atol=1e-8)
    assert np.all(r.pv_used_kw <= r.pv_kw * np.array(inputs.solar_capacity_factor) + 1e-8)
    assert np.max(r.electrolyzer_power_kw) <= r.electrolyzer_kw + 1e-8
    assert np.max(r.fuel_cell_power_kw) <= r.fuel_cell_kw + 1e-8
    assert np.max(r.hydrogen_end_kg) <= r.tank_kg + 1e-8


def test_no_solar_is_infeasible_without_external_energy():
    with pytest.raises(RuntimeError, match="Optimization failed"):
        solve(case(solar_capacity_factor=(0, 0)))


def test_single_interval_cannot_use_free_initial_hydrogen():
    with pytest.raises(RuntimeError, match="Optimization failed"):
        solve(case(load_kw=(1,), solar_capacity_factor=(0,)))


def test_daily_example_balances_and_cost():
    inputs = example_inputs()
    result = solve(inputs)
    np.testing.assert_allclose(
        result.pv_used_kw + result.fuel_cell_power_kw,
        np.array(inputs.load_kw) + result.electrolyzer_power_kw, atol=1e-8,
    )
    np.testing.assert_allclose(
        result.hydrogen_end_kg - np.roll(result.hydrogen_end_kg, 1),
        inputs.step_hours * (
            result.electrolyzer_power_kw / inputs.electrolyzer_kwh_per_kg
            - result.fuel_cell_power_kw / inputs.fuel_cell_kwh_per_kg
        ), atol=1e-8,
    )
    assert np.all(result.pv_used_kw <= result.pv_kw * np.array(inputs.solar_capacity_factor) + 1e-8)
    assert np.max(result.electrolyzer_power_kw) <= result.electrolyzer_kw + 1e-8
    assert np.max(result.fuel_cell_power_kw) <= result.fuel_cell_kw + 1e-8
    assert np.max(result.hydrogen_end_kg) <= result.tank_kg + 1e-8
    expected_cost = (
        result.pv_kw * inputs.pv_cost_per_kw
        + result.electrolyzer_kw * inputs.electrolyzer_cost_per_kw
        + result.fuel_cell_kw * inputs.fuel_cell_cost_per_kw
        + result.tank_kg * inputs.tank_cost_per_kg
    )
    assert result.objective_cost_per_cycle == pytest.approx(expected_cost)


@pytest.mark.parametrize("changes", [
    {"load_kw": ()}, {"load_kw": (-1, 0)},
    {"solar_capacity_factor": (1.1, 0)}, {"step_hours": 0},
    {"tank_cost_per_kg": float("nan")}, {"fuel_cell_kwh_per_kg": 50},
])
def test_invalid_inputs_are_rejected(changes):
    with pytest.raises(ValueError):
        solve(case(**changes))
