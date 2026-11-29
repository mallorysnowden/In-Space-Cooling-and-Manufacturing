# space_tea results

All numbers come from `PYTHONPATH=src python -m space_tea.run` at the committed inputs (`src/space_tea/cases.py`). Most cost and mass inputs are **assumptions**. Read `MODEL_LIMITATIONS.md` before quoting anything.

**Base case:**
- IT coolant at 70 °C return / 60 °C supply, with a 4 K interface heat-exchanger approach.
- Dawn-dusk SSO environment.
- Launch at $500/kg.
- 5-year life.
- P90 margin for MMOD losses.
- NOAK factory costs on the factory_tea v1 basis.

Each architecture is re-optimized for every case and launch price: tube pitch, fin thickness and, for the thermosiphon, tube diameter.


> **Update 2026-11-28 (night): the hub radius now floats (Mallory: best foot forward per power level). Supersedes the evening note.**
> The inboard end of the tubes (hub radius) is chosen per case and launch price from 1–20 m (`ts.hub_radius_float`, grid in
> `architectures.HUB_GRID`). A bigger hub lets the racks sit farther out, so taller vanes stay spin-stable and see more of space, but it
> costs an open standoff frame (`spin.standoff_kg_m2` = 0.15 kg/m² over the gap, new) and more spin-up propellant.
>
> | Spun ÷ best alternative, high / low spin | 100 kW | 500 kW | 1 MW |
> |---|---|---|---|
> | $100/kg | 0.79 / 0.83 | 0.71 / 0.78 | 0.68 / 0.76 |
> | $500/kg | 0.94 / 1.05 | 0.84 / 1.00 | 0.85 / 0.99 |
> | $3,600/kg | 1.17 / 1.41 | 0.98 / 1.21 | 0.96 / 1.16 |
>
> Hub radius chosen (high / low spin, $500/kg): 100 kW 1 / 3 m, 500 kW 2 / 3 m, 1 MW 9 / 11 m.
> 1 MW high spin: 9 m hub, 20.9 m rim, 3 vanes × 36.6 m, view 0.88, 3.8 rpm, 911 tubes (1.1 kW each), 5.68 kg/kW (pumped loop 5.81),
> $727/kW hardware, $3,566/kW installed (pumped loop $4,215). High spin now beats low spin at every load.
> Business TEA: high spin NPV +$79.7M (70%, IRR 19%), low spin −$34.5M (37%); best design per class = high spin everywhere.
> Kill metrics (high spin): MW-class cost ÷ incumbent price 0.80 (pass), product ÷ pumped loop 0.62 (pass).
> Fixed-hub grid (`spin_rate_trade.csv`): best cell 0.82 at a 10 m hub and ≤ 1 g, so racks rated above 0.5 g are the remaining lever.
> factory_tea: space element now 1.3 m² of fin (0.12 m pitch), 911 tubes/MW, $345 per flight tube.

> **Update 2026-11-28 (evening): new base layout (fixed 2 m / 5 m hubs; superseded above). Supersedes everything below where they differ; `outputs/` is authoritative.**
> Compute racks sit on the rim and the chips' cold plates are the tube evaporators (no interface heat exchanger), for every option:
> the pumped loop and loop heat pipes now also cool the chips directly. Only the spokes radiate (hub radiator off: Mallory, a bounding
> optimistic case). Vane count (3/4/6/8) and height are set by spin stability (inertia ratio >= 1.2, racks lining the vane tips) and
> vane view factors come from ray tracing (`viewfactor.py`) instead of an assumed 0.90.
>
> | Spun ÷ best alternative, high / low spin | 100 kW | 500 kW | 1 MW |
> |---|---|---|---|
> | $100/kg | 0.79 / 0.83 | 0.70 / 0.78 | 0.90 / 0.77 |
> | $500/kg | 0.94 / 1.06 | 0.84 / 1.00 | 1.14 / 1.01 |
> | $3,600/kg | 1.17 / 1.41 | 0.98 / 1.21 | 1.30 / 1.19 |
>
> 1 MW high spin: 6 vanes × 24.2 m, view 0.62, 3.7 rpm, 1,448 tubes, 7.68 kg/kW, $959/kW hardware, $4,801/kW installed.
> 1 MW low spin: 4 vanes × 29.8 m, view 0.82, 2.3 rpm, 795 tubes, 7.06 kg/kW, $743/kW, $4,274/kW (beats high spin at 1 MW).
> 500 kW high spin: 3 vanes × 19.3 m, view 0.92, 5.6 rpm, 386 tubes, 5.32 kg/kW, $969/kW, $3,629/kW (pumped loop $4,337, LHP $5,832).
> Business TEA: high spin NPV +$4.5M (50%), low spin −$38.0M (36%), better design per class +$33.5M (57%). A radiating hub, if
> switched on (`ts.hub_radiator`), adds ~$240/kW. A bigger, faster wheel (10 m inboard end, ≤ 1 g) reaches 0.80 at 1 MW.

> **Update 2026-11-28 (afternoon): the middle reference case is now a generic 500 kW satellite, not Starmind AI1 at 250 kW.**
> The three loads are labelled by power: 100 kW (early demo, Suncatcher-class), 500 kW (next-generation satellite: the step after
> Starmind AI1's 250 kW peak, with analysts expecting 350–400 kW next) and 1 MW (upper-stage class, Stampede-like). Starmind AI1 is kept
> only for the radiator-temperature calibration. Tables below that still show "Starmind 250 kW" are superseded by `outputs/`:
>
> | Spun ÷ best alternative, high / low spin | 100 kW | 500 kW | 1 MW |
> |---|---|---|---|
> | $100/kg | 0.82 / 0.85 | 0.77 / 0.84 | 0.71 / 0.79 |
> | $200/kg | 0.87 / 0.94 | 0.83 / 0.93 | 0.78 / 0.89 |
> | $500/kg | 0.98 / 1.09 | 0.91 / 1.06 | 0.86 / 1.01 |
> | $3,600/kg | 1.19 / 1.40 | 1.01 / 1.21 | 0.95 / 1.14 |
>
> 500 kW at $500/kg, high spin: pumped loop $4,921/kW, loop heat pipes $6,663/kW, spun thermosiphon $4,495/kW (6.77 kg/kW).
> Business TEA (the mid class is now 500 kW, 45% of deployed kW): high spin NPV +$41.6M (was +$64.5M), P(NPV > 0) 57%, peak cash
> $117.9M, first sales 2032, 2041 revenue $392M; low spin NPV −$53.9M, P 27%, peak cash $184.6M, first sales 2037, 2041 revenue $328M.
> The NPV falls because a larger satellite's pumped loop costs less per kW ($1,297 vs $1,905/kW), so the saving per kW is smaller.

## 1. Headline: per case and architecture (base, $500/kg)

| Case | Architecture | Radiator planform (m²) | Mean radiator temp (°C) | kg per kW | Hardware $/kW | Installed $/kW (incl. launch) | Pump power | Independent units |
|---|---|---|---|---|---|---|---|---|
| Suncatcher, 100 kW | Pumped NH3 loop | 117 | 60.5 | 6.54 | 4,097 | 7,366 | 2.4 kW | 8 valve zones in 2 loops |
| | Loop heat pipes | 117 | 51.0 | **5.85** | 3,649 | 6,575 | 0 | 35 LHPs |
| | Spun thermosiphon | 141 | 53.5 | 7.42 | **2,714** | **6,426** | 0.4 kW | 88 tubes |
| Starmind AI1, 250 kW peak | Pumped NH3 loop | 310 | 60.5 | 6.32 | 2,268 | 5,430 | 6.1 kW | 8 zones |
| | Loop heat pipes | 294 | 51.0 | **6.05** | 3,597 | 6,623 | 0 | 86 LHPs |
| | Spun thermosiphon | 353 | 53.5 | 6.94 | **1,512** | **4,983** | 1.0 kW | 220 tubes |
| Stampede, 1 MW | Pumped NH3 loop | 1,320 | 60.5 | 6.84 | 1,395 | 4,817 | 24 kW | 8 zones |
| | Loop heat pipes | 1,171 | 51.0 | **6.55** | 3,573 | 6,850 | 0 | 341 LHPs |
| | Spun thermosiphon | 1,409 | 53.5 | 6.68 | **816** | **4,154** | 4.0 kW | 878 tubes |

Spun-thermosiphon installed cost ÷ best non-spun option: **0.98 (Suncatcher), 0.92 (Starmind), 0.86 (Stampede)**.

What the table says:

- **The spun thermosiphon wins on hardware cost, not on mass.**
  - It is the cheapest hardware in every case: 25–40% below the pumped loop, because it has no pump packages, no valves and no loop QA, and its tubes are cheap factory extrusions.
  - Loop heat pipes are the lightest in every case.
  - All three architectures sit at 5.9–7.4 kg/kW.
- **With a common IT-coolant boundary, the pumped loop radiates hottest (60.5 °C mean).** Its counterflow glide follows the IT coolant down. Two-phase evaporators are pinched at the IT supply temperature (53.5 °C thermosiphon, 51 °C LHP).
  - The isothermal-radiator advantage of two-phase systems only shows up when the evaporator sits on the chips (direct-to-chip, §3).
- **Robustness:**
  - The pumped loop has 8 valve-isolated zones, so a P90 MMOD margin costs it 15–23% extra area.
  - The thermosiphon has 88–878 independent sealed tubes and needs under 1%.
- **Pump power:** the pumped loop draws 2.4% of IT power. The thermosiphon's only pumping is carrying IT coolant out to the rim (0.4%).

## 2. Launch price decides the margin

Spun thermosiphon ÷ best non-spun option, installed $/kW (`outputs/launch_sweep.csv`):

| Launch $/kg | Suncatcher | Starmind | Stampede |
|---|---|---|---|
| 100 (Starship target) | 0.82 | 0.76 | **0.71** |
| 200 (Suncatcher threshold) | 0.87 | 0.82 | 0.78 |
| 500 | 0.98 | 0.92 | 0.86 |
| 1,000 | 1.07 | 0.98 | 0.91 |
| 3,600 (Falcon 9, TechCrunch) | 1.19 | 1.06 | 0.95 |

At low launch prices hardware dominates, and hardware is where the thermosiphon wins. At Falcon 9 prices mass dominates, and loop heat pipes win for the smaller vehicles.

## 3. Scenarios (`outputs/scenarios.csv`, ratio at $500/kg)

| Scenario | Suncatcher | Starmind | Stampede |
|---|---|---|---|
| Base | 0.98 | 0.92 | 0.86 |
| Direct-to-chip (no interface HX) | 1.04 | 0.93 | 0.88 |
| Terrestrial-class coolant (55/45 °C) | 1.00 | 0.95 | 0.89 |
| Hot coolant (80/70 °C) | 0.97 | 0.90 | 0.85 |
| Lighter panels | 0.99 | 0.93 | 0.88 |
| 10 kW loop heat pipes | 1.49 | 1.15 | 0.95 |
| 3× MMOD flux | 0.96 | 0.87 | **0.77** |
| Spin cap 1.0 g (instead of 0.5 g) | 0.97 | 0.91 | 0.85 |
| No despun optics needed | **0.63** | **0.75** | 0.84 |

The biggest single lever for the small vehicles is spin integration: despinning four optical terminals costs about $200k per satellite. Stampede-type vehicles have optical downlinks and no crosslinks, so they suit spinning best.

Tornado (`outputs/tornado_ts_ratio.csv`, one input at a time across its range):

- **Stampede:** the ratio stays at or below 1.0 for every input. The largest swings are launch price, spun-panel structure mass, the rim-acceleration cap, pump mass and MMOD flux.
- **Suncatcher and Starmind:** the despun-optics cost and LHP capacity per unit can flip the result.

## 4. Spun-thermosiphon design point (all three cases)

| Item | Value |
|---|---|
| Tube | 6061-T6, 19.05 × 1.25 mm, 11.9 m sealed (plain bore), NH3 ~0.1 kg each |
| Panel | 0.3 mm 6061 fin, 0.15 m pitch, laser seam weld to an integral tube saddle, AZ-93 on both faces; 3.6 kg/m² planform |
| Geometry | 2 m hub + 11.9 m radial tubes → 13.9 m rim; evaporator is the outboard 1 m in the rim IT-coolant manifold |
| Spin | **4.9 rpm**: 0.35 g at the evaporator, 0.38 g at the rim (cap 0.5 g), 0.054 g at the inboard end |
| Capacity | 1.14 kW per tube; flooding-limited at 60% of the Kutateladze/Wallis limit; Bond number at the inboard end is 5.9 (minimum 4), so the Bond constraint is close behind |
| Coriolis on the vapour | 9% of the local centrifugal field: a secondary effect, but it needs testing |
| Cost | ~$365 per flight-grade tube (factory_tea v1: $369) → $324/kW of tubes; $816/kW of hardware in all |

**Spin-rate trade** (`outputs/spin_rate_trade.csv`, 1 MW case, $500/kg):

| Hub radius | Rim cap | Tube OD | rpm | g at evaporator / inboard end | kg/kW | Installed $/kW | vs best alternative |
|---|---|---|---|---|---|---|---|
| 2 m | 0.1 g | n/a | n/a | infeasible: inboard Bond < 4 | n/a | n/a | n/a |
| 5 m | 0.1 g (slide 26's regime) | 25.4 mm | 2.2 | 0.082 / 0.026 | 8.03 | 4,858 | 1.01 |
| 2 m | 0.2 g | 25.4 mm | 3.0 | 0.130 / 0.020 | 7.91 | 4,779 | 0.99 |
| 2 m | 0.5 g (base) | 19.05 mm | 4.9 | 0.351 / 0.054 | 6.68 | 4,154 | 0.86 |

A low-spin design is feasible with fatter tubes and a bigger hub, but it costs ~1.3 kg/kW and brings Stampede to parity with the pumped loop at $500/kg. At $100–200/kg it still wins on hardware (~$840/kW). Spinning faster (~5 rpm) is what buys the mass.

Flooding sets the spin rate, with the inboard Bond number close behind; the pressure head is never limiting. Envelope tables are in `outputs/envelope_*.csv` and `outputs/spun_ts_flooding_envelope.png`.

## 4b. Two spin designs (bounds)

Mallory asked for both designs to bound the problem. Both are re-optimized (tube OD, pitch, fin) for each case and launch price; every other input is the base case. Source: `outputs/two_designs.csv` (`PYTHONPATH=src python -m space_tea.run --two-designs`).

| | High spin (base) | Low spin (slide-26 regime) |
|---|---|---|
| Inboard end / rim radius | 2.0 m / 13.9 m | 5.0 m / 16.9 m |
| Spin rate | 4.9 rpm | 2.1–2.2 rpm |
| g at evaporator (outboard) / inboard end / rim | 0.35 / 0.05 / 0.38 g | 0.08 / 0.03 / 0.09 g |
| Tube (6061-T6, plain bore, 11.9 m) | 19.05 × 1.25 mm (ID 16.6) | 25.4 × 1.5 mm (ID 22.4) |
| kW per tube / tubes per MW | 1.14 / ~880 | 1.17 / ~855 |
| Flight cost per tube | $365 (factory_tea $369) | $376 (factory_tea $378 at a 1.40 mm wall) |
| What sets it | flooding at 0.35 g, rim capped at 0.5 g | rim capped at 0.1 g: a fatter tube is needed to carry ~1.2 kW at 0.08 g without flooding |

Per case at the base launch price ($500/kg):

| Case | Design | rpm | kg/kW | Hardware $/kW | Installed $/kW | ÷ best alternative |
|---|---|---|---|---|---|---|
| Suncatcher, 100 kW | High | 4.9 | 7.42 | 2,714 | 6,426 | 0.98 |
| Suncatcher, 100 kW | Low | 2.1 | 8.87 | 2,746 | 7,182 | 1.09 |
| Starmind AI1, 250 kW peak | High | 4.9 | 6.94 | 1,512 | 4,983 | 0.92 |
| Starmind AI1, 250 kW peak | Low | 2.1 | 8.34 | 1,540 | 5,709 | 1.05 |
| Stampede, 1 MW | High | 4.9 | 6.68 | 816 | 4,154 | 0.86 |
| Stampede, 1 MW | Low | 2.1 | 8.03 | 843 | 4,858 | 1.01 |

Spun thermosiphon ÷ best non-spun option, high / low spin:

| Launch $/kg | Suncatcher | Starmind | Stampede |
|---|---|---|---|
| 100 (Starship target) | 0.82 / 0.85 | 0.76 / 0.82 | 0.71 / 0.79 |
| 200 (Suncatcher threshold) | 0.87 / 0.94 | 0.82 / 0.91 | 0.78 / 0.89 |
| 500 (base) | 0.98 / 1.09 | 0.92 / 1.05 | 0.86 / 1.01 |
| 3,600 (Falcon 9) | 1.19 / 1.40 | 1.06 / 1.26 | 0.95 / 1.14 |

- **Low spin costs the same to build but weighs more.** Hardware $/kW is within 1–4% of high spin; mass is +1.35–1.45 kg/kW (+20%), mostly the heavier tube (25.4 × 1.5 mm is 3.62 kg vs 2.25 kg per 11.9 m tube, ~+1.2 kg/kW), plus a longer spoke. The gap therefore grows with launch price.
- **Both bounds win at Starship-era prices.** At $100/kg the ratio is 0.71–0.82 (high) and 0.79–0.86 (low) in all three cases. At 1 MW and $200/kg: $2,151/kW high, $2,449/kW low, vs $2,764/kW for the pumped loop (−22% / −11%).
- **At $500/kg only high spin wins.** Low spin is at parity for Stampede (1.01) and loses for Starmind (1.05) and Suncatcher (1.09).

Business TEA (`results/space_radiators/` vs `results/space_radiators_lowspin/`, the same inputs except the trade-derived per-kW cost, extras and mass from `outputs/two_designs_tea_inputs.json`):

| Metric | High spin (base) | Low spin |
|---|---|---|
| NPV (10%) | +$64.5M | −$54.1M |
| IRR | 18% | −1% |
| P(NPV > 0) | 60% | 31% |
| Peak cash need | $116.5M | $225.1M |
| First sales | 2032 (launch ≈ $580/kg) | 2037 (launch ≈ $260/kg) |
| Revenue in 2041 | $419M | $354M |
| NOAK reached | year 9 | year 12 |

Low spin is ~20% heavier, so it only beats the pumped loop once launch falls below about $500/kg (Stampede) or $300–400/kg (Starmind, Suncatcher). That delays first sales by five years and turns the NPV negative. The business case rests on the high-spin design (≥ ~0.35 g at the evaporator); the low-spin design bounds what a vehicle that cannot tolerate more than ~0.1 g anywhere would get.

## 5. Checks of deck slide 26

| Claim on slide 26 | Finding | Suggested wording |
|---|---|---|
| "2–4 rpm gives 0.02–0.1 g at the hub for a ~70 m, 1 MW disk" | True only at r ≈ 4.5–5.6 m, the **inboard** (condenser) end of a 30 m tube. At the 35 m rim, where the evaporator must be (outboard = 'down' when spinning), 2–4 rpm gives **0.16–0.63 g**. | "2–4 rpm gives 0.16–0.6 g at the rim of a ~70 m disk (0.02–0.1 g at the inboard end)" |
| "~270× the pumping pressure of a wick, so 30 m tubes work" | Correct against an axially grooved heat-pipe wick: **136–542×** (14.7–58.8 kPa vs ~0.11 kPa). But a loop heat pipe's sintered wick already gives **~23 kPa**, so a spun tube is only **0.7–2.6×** an LHP. Pressure is not the limit; counter-current flooding is. 30 m tubes also fit no fairing (Starship extended ≤ 22 m), so they would need an on-orbit joint. | "~100–500× a grooved heat-pipe wick; flooding, not pressure, sets the spin. 12 m sealed tubes fit the fairing." |
| "First test: finned thermosiphon on a turntable, 0.02–0.2 g" | The g range suits the inboard end (Bond 2–22 for a 16.6 mm bore). But on a ground turntable, Earth's 1 g acts **across** a horizontal tube and dominates the film, so it cannot show flooding at low axial g. The design point also needs ~0.35 g at the evaporator. | "First tests: tilted-tube rig (axial 0.02–0.5 g) for flooding, turntable for Coriolis and start-up, then parabolic flight" |

## 6. Calibration checks

- **Starmind AI1 (early spec, 110 m² of liquid radiators for 120 kW average / 150 kW peak).**
  - Our pumped loop at the base boundary needs 135 m² (120 kW) or 171 m² (150 kW).
  - Matching 110 m² needs a mean radiator temperature of **~81 °C at 120 kW** (IT return ~91 °C), or ~102 °C at the 150 kW peak.
  - So SpaceX likely sizes for average load and runs its radiators hot. Our 70/60 °C boundary is conservative for every architecture alike.
- **ISS heritage.** The six HRS radiators reject 70 kW. Three of them weigh ~7,500 lb ([Lockheed Martin via GlobalSecurity](https://www.globalsecurity.org/space/library/news/2002/space-021009-lockheed-martin01.htm)), i.e. ~1,130 kg per 23 m (75 ft) deployed radiator.
  - Assuming a ~3.4 m panel width (not sourced), that is ~14 kg/m², about 4× our new-space panels (2.9–3.6 kg/m²).
  - The ISS Pump Module is 353 kg ([Space.com](https://www.space.com/8900-faq-international-space-station-cooling-system-pump-failure.html)).
  - Our base assumes mass-produced hardware, not ISS heritage.
- **Vehicle mass.** Starmind's 75 kW/ton means 13.3 kg/kW for the whole satellite. Our thermal subsystems at ~6–7 kg/kW would be ~half of that, so SpaceX's radiators must be hotter and/or lighter than our base. That points to lighter, hotter panels for every architecture, not to a different winner.

## 7. Files

`trade_summary.csv`, `mass_breakdown.csv`, `cost_breakdown.csv`, `launch_sweep.csv`, `scenarios.csv`, `tornado_ts_ratio.csv`, `envelope_g_vs_rpm.csv`, `envelope_flooding.csv`, `envelope_pumping_heads.csv`, `trade_results.json` (everything above plus the slide-26 checks, calibration and product spec), `installed_cost_vs_launch.png`, `mass_per_kw.png`, `spun_ts_flooding_envelope.png`.
