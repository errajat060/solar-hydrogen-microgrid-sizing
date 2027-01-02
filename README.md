# How big must a solar and hydrogen island grid be?

**Rajat Kumar**, M.Sc. student in Power Engineering, BTU Cottbus-Senftenberg

**Portfolio and contact:** [Energy modelling projects](https://github.com/errajat060/energy-modelling-projects) · [Website](https://errajat060.github.io/energy-modelling-projects/) · [LinkedIn](https://www.linkedin.com/in/rajat-k-914028201/) · [ResearchGate](https://www.researchgate.net/profile/Rajat-Kumar-88) · [ORCID](https://orcid.org/0009-0009-8115-8099)

<a href="https://errajat060.github.io/energy-modelling-projects/#watch-solar-hydrogen-microgrid-sizing"><img src="https://errajat060.github.io/energy-modelling-projects/scenes/solar-hydrogen-microgrid-sizing.svg" width="560" alt="Moving drawing. The sun powers the house. Around noon there is too much power, so the electrolyzer fills the tank. At night a fuel cell turns the hydrogen back into power. Only 36 % of the electricity returns."></a>

**[Watch how it works in three steps](https://errajat060.github.io/energy-modelling-projects/#watch-solar-hydrogen-microgrid-sizing)** · [Interactive hub with all projects and case studies](https://errajat060.github.io/energy-modelling-projects/hub/)

**Read this study on one page:** [English](https://errajat060.github.io/solar-hydrogen-microgrid-sizing/) · [Deutsch](https://errajat060.github.io/solar-hydrogen-microgrid-sizing/de/) · [Italiano](https://errajat060.github.io/solar-hydrogen-microgrid-sizing/it/). The page can also read itself aloud.

**A new small model on this topic:** [How large should the hydrogen buffer of a methanol plant be?](https://errajat060.github.io/energy-modelling-projects/hub/#study-methanol) A first estimate with sliders, code and limits.

**A real project on this topic:** [the planned Puglia Green Hydrogen Valley](https://errajat060.github.io/energy-modelling-projects/hub/#case-puglia). It belongs to other companies. My case study has the published facts, sources and one calculation.

**Solver check:** on 31 December 2026 I solved the GAMS model again with CPLEX, HiGHS, CBC, SoPlex, CONOPT and IPOPT. The optimum was the same each time. [Check report](https://github.com/errajat060/energy-modelling-projects/blob/main/CHECKS.md)

[![Tests](https://github.com/errajat060/solar-hydrogen-microgrid-sizing/actions/workflows/tests.yml/badge.svg)](https://github.com/errajat060/solar-hydrogen-microgrid-sizing/actions/workflows/tests.yml)
[![Animated page](https://img.shields.io/badge/open-animated%20page-d9730d)](https://errajat060.github.io/solar-hydrogen-microgrid-sizing/)
[![Paper: PDF](https://img.shields.io/badge/paper-PDF-b31b1b)](paper/paper.pdf)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-green)](LICENSE)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0009--8115--8099-A6CE39?logo=orcid&logoColor=white)](https://orcid.org/0009-0009-8115-8099)
[![Portfolio](https://errajat060.github.io/energy-modelling-projects/badge.svg)](https://errajat060.github.io/energy-modelling-projects/)

[![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)](model.py)
[![NumPy](https://img.shields.io/badge/NumPy-013243?logo=numpy&logoColor=white)](requirements.txt)
[![SciPy](https://img.shields.io/badge/SciPy-8CAAE6?logo=scipy&logoColor=white)](requirements.txt)
[![Solver: HiGHS](https://img.shields.io/badge/solver-HiGHS-2e7d32)](https://highs.dev)
[![GAMS](https://img.shields.io/badge/GAMS-1f4e79)](gams)
[![Solver: CPLEX](https://img.shields.io/badge/solver-CPLEX-052FAD)](gams)

How much solar, electrolyzer, fuel-cell and hydrogen storage capacity can supply an islanded load over a repeating day? This independent educational model uses linear programming and **synthetic data** to explore that question.

**Not validated against a real system.** The inputs, cost coefficients and outputs are illustrative, not measurements, forecasts, or results from the source below. Do not use this model alone for design, safety, investment, or operational decisions.

![Animated chart: solar power, electrolyzer, fuel cell and hydrogen tank over one day](figures/animation.gif)

*`python animate.py` draws this figure from the model. It needs Matplotlib.*

**Skills shown here:** sizing of solar, electrolyzer, fuel cell and storage with linear programming, the same model in Python (HiGHS) and GAMS (CPLEX), automated tests.

## New to the topic? Start here

An island grid with only solar power has no electricity at night. Hydrogen can carry energy from day to night: an electrolyzer makes it, a tank stores it and a fuel cell turns it back into electricity. This model finds the cheapest sizes of all four parts.

**Guess first:** The fuel cell only has to cover a few kilowatts at night. Is about the same solar power enough?

<details>
<summary>Show the answer</summary>

No. The example needs 31 kW of solar for a 6 kW fuel cell. The sun must cover the day, fill the tank for the night and make up for the losses of the hydrogen path.

</details>

## Results

| Part | Best size in the example |
|---|---:|
| Solar | 31.2 kW |
| Electrolyzer | 18.4 kW |
| Fuel cell | 6.0 kW |
| Hydrogen tank | 2.7 kg |

Python with HiGHS and GAMS with CPLEX find the same sizes and the same cost.

These numbers come from the example in this repository, not from a real plant.

The [short paper](paper/paper.pdf) (PDF, two pages and code) explains the method, the results and the limits. It is not peer reviewed.

## Run it

Python 3.10+ and SciPy's bundled HiGHS solver are required. From this folder:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python example.py
python -m pytest -q
```

`example.py` prints optimal capacities and the hourly schedule. Modify its synthetic inputs to explore other cases. `model.solve` also accepts an `Inputs` object directly. Failures and infeasible problems raise exceptions instead of returning a fabricated result.

## GAMS comparison

The separately written [GAMS model](gams/solar_hydrogen.gms) uses the same fixed 24-hour synthetic profiles, coefficients, and cyclic storage condition as `example.py`. Run from the project root:

```sh
/Library/Frameworks/GAMS.framework/Versions/55/Resources/gams gams/solar_hydrogen.gms lo=2 o=gams_result.lst --out=gams_result.csv
python compare_gams.py gams_result.csv
```

The model requests one solver thread and writes a CSV only after a normal, optimal solve. GAMS 55.1.0 used CPLEX 22.2.0.1 for the recorded run. **That CPLEX run reported a demo license and no commercial use**; check your own GAMS and solver license before use. GAMS and CPLEX are separately installed proprietary software, not included or licensed by this project.

The Python comparison checks the GAMS dispatch against the Python formulation's balances, capacity limits, nonnegativity and objective, then compares the two optimal objectives. It also independently minimizes and maximizes each capacity with the objective within 1e-7 cost units of the Python optimum; it reports numerical uniqueness if the resulting range is narrower than 1e-4. This is a tolerance-based check, not a mathematical proof of uniqueness. In the verified synthetic run, all four capacities passed that check and agreed between solvers. Agreement checks the implementation, not real-world performance.

## Model and units

The LP chooses PV, electrolyzer and fuel-cell capacities in kW, tank capacity in kg, and each interval's dispatch and end-of-interval hydrogen inventory. It minimizes capacity cost per modeled cycle: power-capacity coefficients have units of currency/(kW·cycle), and the tank coefficient has units of currency/(kg·cycle). For a daily cycle, these should be daily-equivalent capacity costs in a consistent currency; the example values are arbitrary and not market estimates. Any capital recovery or fixed costs must already be included in the coefficients: the model does not calculate financing, discounting, replacements or operating costs. No external power or hydrogen is available.

For interval `t`, duration `dt` in hours:

```text
PV_used[t] + fuel_cell[t] = load[t] + electrolyzer[t]       (kW)
H2_end[t] = H2_end[t-1] + dt * (electrolyzer[t]/50
                                  - fuel_cell[t]/18)        (kg)
PV_used[t] <= PV_capacity * solar_factor[t]                 (kW)
electrolyzer[t] <= electrolyzer_capacity                   (kW)
fuel_cell[t] <= fuel_cell_capacity                         (kW)
H2_end[t] <= tank_capacity                                 (kg)
```

The example assumes 50 kWh electricity per kg of hydrogen produced and 18 kWh electricity per kg consumed; both are adjustable constant conversion coefficients, not sourced equipment specifications. Dispatch is constant within each interval. All variables are nonnegative. The inventory immediately before the first interval equals the inventory at the end of the last, preventing free net hydrogen imports. Unused available PV may be curtailed. The same day repeats indefinitely; initial inventory is chosen by the optimizer and its one-time procurement is not costed.

This simplified continuous model has perfect foresight, no grid, battery, demand shortfall, hydrogen demand, leakage, compression, startup effects, ramping, degradation, temperature effects or integer unit sizes. It allows simultaneous electrolysis and fuel-cell operation; no discrete operating-mode constraint is imposed. The cyclic condition does not establish feasibility over other days or seasonal weather. Feasibility and cost are sensitive to assumed profiles and coefficients. The implementation uses dense matrices and is intended for small teaching examples, not full-year simulations.

## Where the question comes from

Topic source: Dylan Jones, University of North Florida, 2026, [*Multi-objective optimization strategy for component sizing in solar-hydrogen microgrids using an advanced hybrid genetic algorithm*](https://digitalcommons.unf.edu/etd/1402/). Thank you to the author for the research inspiration. The university record identifies the work as in copyright. This project does not reproduce its text, data, figures, code, methodology, or results: it independently formulates a single-objective LP rather than that work's hybrid genetic algorithm.

Project attribution: [Rajat Kumar (ORCID)](https://orcid.org/0009-0009-8115-8099).

| Material | Origin and reuse |
|---|---|
| Topic source | Linked for topic and bibliographic attribution only; copyright remains with its rights holder. |
| Model, example and tests | Independently written for this project; all example numbers are synthetic assumptions. |
| Python, NumPy, SciPy, pytest and HiGHS | External software under their respective licenses; installed separately, not included here. See their distribution metadata for license details. |
| GAMS and CPLEX | Separately installed proprietary modeling and solver software; their own license terms apply. |

### Software contributions

<details>
<summary>Show the software and versions</summary>

Python 3.14.6, NumPy 2.4.6 and SciPy 1.18.0 were used for the Python implementation and HiGHS LP solves; pytest 9.0.3 ran the tests. GAMS 55.1.0 expressed the alternative model and CPLEX 22.2.0.1 solved it. GitHub Copilot assisted with code and documentation development. These acknowledgments describe software use, not third-party authorship of the project or a transfer of third-party rights.

</details>

## Limits

- All data and costs are made up, and one day repeats forever.
- No battery, cloudy weeks, seasons or ageing.
- The model knows the whole day in advance, which a real plant does not.

## The other small models in this series

- [Why does a hydrogen vessel get hot when it is filled?](https://github.com/errajat060/compressed-hydrogen-bunkering)
- [Can an offshore wind plant make hydrogen and its own water?](https://github.com/errajat060/offshore-wind-hydrogen-water)
- [How much electricity does iron from hydrogen need?](https://github.com/errajat060/hydrogen-dri-steel-balance)
- [Can the waste heat of an electrolyzer warm homes?](https://github.com/errajat060/electrolyzer-waste-heat-district-energy)

<!-- related -->
## Related projects

- [Hydrogen by pipeline or made on site?](https://github.com/errajat060/hydrogen-pipeline-vs-onsite-germany)
- [All my projects](https://github.com/errajat060/energy-modelling-projects)
<!-- /related -->

## Questions and thanks

- **A question or a mistake?** [Open an issue](https://github.com/errajat060/solar-hydrogen-microgrid-sizing/issues/new) or [write to me from my website](https://errajat060.github.io/energy-modelling-projects/#write).
- **Was it useful?** A star helps other people find it. If you use a number, a figure or code, please cite it: GitHub shows "Cite this repository" on the right.

## Licence

The original project code and documentation are licensed under the [MIT License](LICENSE), copyright 2026 Rajat Kumar. The linked source and separately installed third-party software retain their own rights and licenses.
