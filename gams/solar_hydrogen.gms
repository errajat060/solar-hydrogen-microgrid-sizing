$title Synthetic islanded solar-hydrogen sizing, one repeating day
$if not set out $set out gams_result.csv

Set t hours / h1*h24 /;
Table profile(t,*) synthetic hourly inputs
        load    sun
  h1      3      0
  h2      3      0
  h3      3      0
  h4      3      0
  h5      3      0
  h6      4      0
  h7      5     .05
  h8      5     .20
  h9      5     .40
  h10     5     .60
  h11     5     .75
  h12     5     .85
  h13     5     .90
  h14     5     .85
  h15     5     .75
  h16     5     .60
  h17     5     .40
  h18     6     .20
  h19     6     .05
  h20     6      0
  h21     5      0
  h22     4      0
  h23     4      0
  h24     3      0
;

Positive Variables
    pv capacity in kW, electrolyzer capacity in kW,
    fuelcell capacity in kW, tank capacity in kg,
    pvUse(t) kW, elUse(t) kW, fcUse(t) kW, h2(t) kg;
Variable cost cost units per cycle;
Equations objective, powerBalance(t), hydrogenBalance(t),
    solarLimit(t), elLimit(t), fcLimit(t), tankLimit(t);

objective.. cost =e= .25*pv + .40*electrolyzer + .60*fuelcell + .15*tank;
powerBalance(t).. pvUse(t) + fcUse(t) =e= profile(t,'load') + elUse(t);
hydrogenBalance(t).. h2(t) =e= h2(t--1) + elUse(t)/50 - fcUse(t)/18;
solarLimit(t).. pvUse(t) =l= pv*profile(t,'sun');
elLimit(t).. elUse(t) =l= electrolyzer;
fcLimit(t).. fcUse(t) =l= fuelcell;
tankLimit(t).. h2(t) =l= tank;

Model microgrid / all /;
option threads = 1;
solve microgrid using lp minimizing cost;
abort$(microgrid.solvestat <> 1 or microgrid.modelstat <> 1)
    "Solver did not find a proven optimal solution", microgrid.solvestat, microgrid.modelstat;

File results / '%out%' /;
put results;
put 'hour,pv_kw,electrolyzer_kw,fuel_cell_kw,tank_kg,cost,pv_used_kw,el_used_kw,fc_used_kw,h2_end_kg' /;
loop(t,
    put (ord(t)-1):0:0 ',' pv.l:0:10 ',' electrolyzer.l:0:10 ','
        fuelcell.l:0:10 ',' tank.l:0:10 ',' cost.l:0:10 ','
        pvUse.l(t):0:10 ',' elUse.l(t):0:10 ',' fcUse.l(t):0:10 ','
        h2.l(t):0:10 /;
);
putclose results;
