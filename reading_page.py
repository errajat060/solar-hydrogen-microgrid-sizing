"""Reading page of this model. Run: python reading_page.py"""
from dataclasses import replace
from example import example_inputs
from model import solve
from page import build, line


def study():
    base = example_inputs(); r = solve(base); h = list(range(24)); end = list(range(1, 25))
    el, fc = list(range(42, 61, 2)), list(range(12, 25)); run = lambda a, b: solve(replace(base, electrolyzer_kwh_per_kg=a, fuel_cell_kwh_per_kg=b))
    g = [[run(a, b) for b in fc] for a in el]
    lo, hi = run(50, 14), run(50, 22); low, top = min(r.hydrogen_end_kg), max(r.hydrogen_end_kg)
    return dict(repo='solar-hydrogen-microgrid-sizing', thanks='Thank you to the author. I took only the topic from this thesis. The model, the numbers and the text here are my own.',
      refs=[('Dylan Jones', 'Multi-objective optimization strategy for component sizing in solar-hydrogen microgrids using an advanced hybrid genetic algorithm', 'Thesis, University of North Florida, 2026', 'https://digitalcommons.unf.edu/etd/1402/')],
      title='How big must a solar and hydrogen island grid be?',
      lead='With only solar panels, an island grid goes dark at night. One way out is to make hydrogen at noon and use it in a fuel cell after sunset. I let an optimizer look for the cheapest sizes.',
      guess=('the fuel cell only has to cover a few kilowatts at night. Is about the same solar power enough?', f'No. The example needs {r.pv_kw:.0f} kW of solar for a {r.fuel_cell_kw:.0f} kW fuel cell. The panels also have to fill the tank for the night, and a lot of energy is lost on the way through hydrogen.'),
      chapters=[dict(h='The sun works for the day and for the night', t='Around noon there is much more solar power than the grid needs, and the electrolyzer uses the rest. In the evening the fuel cell takes over.', x='Hour of the day', y='kW', xr=[0, 23], yr=[0, 26], traces=[line('Solar power used', h, r.pv_used_kw), line('Fuel cell', h, r.fuel_cell_power_kw), line('Electrolyzer', h, r.electrolyzer_power_kw), line('Demand', h, base.load_kw, 'dash')]),
                dict(h=f'A tank of {r.tank_kg:.1f} kg carries the night', t='The tank fills during the day and empties until the next morning. I assume every day is the same, so the tank has to end where it started.', x='Hour of the day', y='Hydrogen in the tank, kg', xr=[0, 24], yr=[0, 3], traces=[line('Tank', [0]+end, [r.hydrogen_end_kg[-1], *r.hydrogen_end_kg])]),
                dict(h='A better fuel cell saves solar panels', t=f'With 14 kWh from each kilogram of hydrogen the grid needs {lo.pv_kw:.0f} kW of solar. With 22 kWh it needs {hi.pv_kw:.0f} kW.', x='Electricity from the fuel cell, kWh per kg', y='Solar power needed, kW', xr=[11.5, 24.5], yr=[0, 45], traces=[line('Solar power', fc, [run(50, b).pv_kw for b in fc])])],
      tool=dict(t='Change how well the electrolyzer and the fuel cell work. The optimizer finds new sizes for every combination.', x='Electrolyzer, kWh per kg', y='Solar power, kW', yr=[20, 55], xr=[41, 61], s=[dict(name='Electrolyzer needs', unit='kWh/kg', v=el, start=4), dict(name='Fuel cell gives', unit='kWh/kg', v=fc, start=6)],
                val=[[round(float(q.pv_kw), 3) for q in a] for a in g], text=[[f'{q.pv_kw:.0f} kW solar, {q.electrolyzer_kw:.0f} kW electrolyzer, {q.tank_kg:.1f} kg tank' for q in a] for a in g]),
      inputs=[('Demand', '3 to 6 kW over 24 hours', 'own assumption'), ('Sun', 'one clear day, up to 90 % of the solar capacity', 'own assumption'), ('Electrolyzer', '50 kWh per kg of hydrogen', 'own assumption'), ('Fuel cell', '18 kWh per kg of hydrogen', 'own assumption'), ('Costs per day', '0.25 and 0.40 and 0.60 per kW for solar, electrolyzer and fuel cell; 0.15 per kg for the tank', 'own assumption, no real currency')],
      limits='One made-up day repeats forever, and the model knows it in advance. Batteries, cloudy weeks, seasons, ageing and hydrogen compression are missing.')


if __name__ == '__main__':
    build(study())
