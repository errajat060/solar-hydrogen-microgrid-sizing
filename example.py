"""Run an illustrative one-day islanded microgrid sizing problem."""

from model import Inputs, solve


def example_inputs() -> Inputs:
    return Inputs(
        load_kw=(3, 3, 3, 3, 3, 4, 5, 5, 5, 5, 5, 5,
                 5, 5, 5, 5, 5, 6, 6, 6, 5, 4, 4, 3),
        solar_capacity_factor=(0, 0, 0, 0, 0, 0, .05, .2, .4, .6, .75, .85,
                               .9, .85, .75, .6, .4, .2, .05, 0, 0, 0, 0, 0),
        pv_cost_per_kw=0.25, electrolyzer_cost_per_kw=0.40,
        fuel_cell_cost_per_kw=0.60, tank_cost_per_kg=0.15,
    )


def main() -> None:
    inputs = example_inputs()
    result = solve(inputs)
    unused_kwh = sum(result.pv_kw * s - p for s, p in
                     zip(inputs.solar_capacity_factor, result.pv_used_kw)) * inputs.step_hours
    print("Synthetic 24-hour cycle; all costs are hypothetical.")
    print(f"PV:            {result.pv_kw:8.3f} kW")
    print(f"Electrolyzer:  {result.electrolyzer_kw:8.3f} kW")
    print(f"Fuel cell:     {result.fuel_cell_kw:8.3f} kW")
    print(f"Hydrogen tank: {result.tank_kg:8.3f} kg")
    print(f"Unused solar:  {unused_kwh:8.3f} kWh/cycle")
    print(f"Capacity cost: {result.objective_cost_per_cycle:8.3f} cost units/cycle")
    print("\nHour  load kW  PV kW  electrolyzer kW  fuel cell kW  end H2 kg")
    for t, (load, pv, el, fc, h2) in enumerate(zip(
        inputs.load_kw, result.pv_used_kw, result.electrolyzer_power_kw,
        result.fuel_cell_power_kw, result.hydrogen_end_kg,
    )):
        print(f"{t:4d}  {load:7.2f}  {pv:5.2f}  {el:15.2f}  {fc:12.2f}  {h2:9.3f}")


if __name__ == "__main__":
    main()
