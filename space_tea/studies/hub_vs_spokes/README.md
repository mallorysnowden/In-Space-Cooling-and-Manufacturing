# Radiator hub vs radiating spokes (28 Nov 2026)

> **Adopted (evening, 28 Nov):** the base model now uses compute on the rim with the chips as evaporators, vane count set by spin
> stability and ray-traced view factors. Per Mallory, only the spokes radiate in the base case (a bounding optimistic case);
> a heat-pipe hub radiator is available behind `ts.hub_radiator` and adds ~$240/kW. See `space_tea/RESULTS.md` (top note).
>
> **Later (night, 28 Nov):** the hub radius now floats per load (1–20 m, `ts.hub_radius_float`), with a standoff frame
> costed at `spin.standoff_kg_m2`. At 1 MW the optimum is a 9 m hub with 3 vanes of 36.6 m: 0.85 × best alternative at
> $500/kg (was 1.14 with the fixed 2 m hub).

Question (Mallory): the model makes the thermosiphon spokes the radiator; the deck GIF shows compute on the rim, thermosiphon
spokes carrying heat inward, and a radiator hub. Which is better, by how much, and is there a useful hybrid?

Run: `python3 study.py` (uses space_tea/src; Monte Carlo view factors in `vf.py`). 1 MW case, base inputs. No model inputs changed.

## Key finding first: the model's vane view factor is optimistic
The model packs ~880 radial tubes into 8 vanes that contain the spin axis (11 m radial x ~16 m axial) and assumes each vane face
sees 90% of space (`env.view_eff_spun` 0.90). Monte Carlo on that geometry gives ~0.50-0.55 (0.43 if a solar array caps the
sun end). With the geometric value the published design loses: 1.14x the best alternative at $100/kg and 1.40x at $500/kg
(published 0.71x / 0.86x). Four taller vanes see ~0.78 and restore most of the result.

## Results, installed $/kW incl. launch, ratio to best alternative

| Option | kg/kW | Hardware $/kW | Ratio $100/kg | Ratio $500/kg | Notes |
|---|---|---|---|---|---|
| A0 model as published (compute at hub, 8 vanes, view 0.90) | 6.7 | 816 | 0.71 | 0.86 | view assumed |
| A  same, view from geometry | 10.9 | 1,287 | 1.14 | 1.40 | 30 m tall drum, prolate (inertia ratio 0.68) |
| A4 compute at hub, 4 vanes | 7.5 | 908 | 0.80 | 0.97 | 38 m drum, prolate (0.49): minor-axis spin |
| A' compute on rim (chips are evaporators), 8 vanes | 8.1 | 988 | 0.95 | 1.19 | |
| A'4 compute on rim, 4 vanes | 5.3 | 680 | 0.64 | 0.79 | stable (1.49) |
| B  GIF: compute on rim, radiator hub (heat pipes) | 10.3 | 3,059 | 2.16 | 1.94 | 98 m hub mast, inertia ratio 0.30 |

Rim-compute options are compared with alternatives that also cool the cold plates directly (no interface heat exchanger).

## Why the radiator hub loses
- Area is set by temperature (~1,400-2,800 m2 at 1 MW), not layout. Inside r <= 4 m it needs a ~100 m mast along the spin
  axis, which makes the vehicle spin about its minimum-inertia axis (unstable with any energy dissipation).
- Near the axis there is too little spin g to drain a thermosiphon (0.02 g at 0.5 m), so the hub needs capillary heat pipes
  (~5,200 units, ~$2,200/kW) or a pumped loop, which brings back wicks or pumps and valves.
- The second heat-transfer stage costs ~4.5 K, and the deep vane array sees less space (0.42).
- The exposed area (the hub radiator) is no longer the sealed thermosiphon tubes, so the debris advantage moves to whatever
  the hub uses.

## What the GIF gets right
Putting compute on the rim lets the chips boil ammonia directly: no rim heat exchanger or IT coolant run to the rim
(-1.3 kg/kW), ~14 K hotter radiator, and the heavy racks at the rim make the vehicle oblate and spin-stable, which allows
fewer, taller vanes with a much better view. Not costed: racks rated for 0.5 g, power from the arrays to the rim, two-phase
ammonia at ~30 bar on the cold plates, coupling ~500-1,000 tube evaporators to the boards, and servicing.

## Hybrid (hub radiator + radiating spokes)
Extending the 4 vanes into the hub (r 0.5-2 m) with heat pipes adds ~190 m2 at view ~0.62 and rejects ~100 kW (~10%), at
~$780/m2 vs ~$500/m2 for spoke radiator, so ~$1,400 per kW rejected vs ~$680. Not worth it for the main load. It is worth a
small hub radiator for loads the spokes cannot serve: heat rejection while not spinning (commissioning, safe mode, spin-down),
and lower-temperature equipment (avionics, batteries, optics) that cannot run at the ~55-70 C spoke temperature.

## Caveats
Screening estimates. Heat-pipe capacity 500 W.m, $25/m + $150 + $170 QA per pipe are assumptions. Vane view factors ignore
reflections and the bus; inertia ratios use simple shapes. Compute-on-rim spin propellant scaled x4. The flat-wheel layout
(tubes in the disk plane, spin axis across the Sun line) would see ~all of space but needs ~21 m tubes at 1 MW; not studied.
