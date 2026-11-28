# In-space deep dive: notes (builder: space-brief)

Deck `1nibaX3I7w1RdAZ_BixK_WRsc4irRvVHx6Z6-hy8AKVo`; slides `isd01_slide` … `isd10_slide` (duplicated from `tpl_space`), now at
pages 5–14 (templates since deleted by the coordinator). They explain the summary slides `spc1_slide` (radiator trade) and `spc2_slide` (design, TEA, validation).
Repo `/home/claude/in-space-cooling-and-manufacturing` @ work/integration `1ebbfe0` (read-only, unchanged; v1/v2 used `cca9ac4`). Builder: `build_isd.py`
(`python3 build_isd.py N` writes the request batches for slide N; `retext(n, oid)` regenerates one box). Every number is read or derived
in `build_isd.py` from the repo files named below; nothing is typed in by hand except labels.

## v3 (21:00Z+): 100 kW / 500 kW / 1 MW relabel, mapping table, plain language

- **Cases are labelled by power everywhere** (headers, labels, headlines): 100 kW (`suncatcher`), 500 kW (`mid500`, generic next-generation
  satellite, replaces the 250 kW Starmind anchor), 1 MW (`stampede`). Company names appear only on the 1/10 mapping table and in footnotes.
- **1/10 is now SCOPE & REFERENCE LOADS** with the mapping table (Reference load | Real program it represents | Announced power per satellite
  (version, date) | Why this load) using the coordinator's facts and sources, then the "Modeled:" line (650/600/600 km dawn-dusk
  sun-synchronous orbit; 4/4/2 optical terminals; 1.5/6.7/22.5 t spun) and the Boundary/Metric band.
- **500 kW numbers (all re-read at 1ebbfe0):** launch sweep high spin 0.77/0.83/0.91/0.96/1.00/1.01 ($100…$3,600/kg); break-even high spin
  ~$600 (100 kW) / ~$2,200 (500 kW) / >$22k/kg (1 MW), low spin ~$300 / ~$330 / ~$470; spin tax without despun optics 100 kW 0.98→0.63,
  500 kW 0.91→0.82, 1 MW 0.86→0.84; tornado 500 kW column (launch 0.77→1.01, structure 0.85→1.05, rim cap 1.04→0.84, pump mass 0.95→0.74,
  impacts 0.96→0.84, solar 0.95→0.80, optics 0.86→1.16, heat-pipe size 0.91→1.04). Best alternative: loop heat pipes at 100 kW, pumped loop
  at 500 kW and 1 MW. 1 MW results unchanged. Headlines of 7/10 and 8/10 still hold.
- **TEA (9/10) high / low spin:** NPV +$41.6M / −$53.9M; IRR 15% / −3%; chance NPV > 0 57% / 27%; peak cash $117.9M / $184.6M; first sales
  2032 ($580/kg) / 2037 ($260/kg); 2041 revenue $392.2M / $327.9M; NOAK reached 2035 / 2039. NPV = 0 at an 18.1% price discount, 54 MW
  deployed in 2030, or $1,150/kg launch in 2030. Swings: discount +$178M to −$148M; pumped-loop pump-power cost −$30M to +$285M. Vehicle mix
  25% 1 MW / 45% 500 kW. Headline: "High spin earns +$42M NPV with 57% odds; low spin waits until 2037 and loses $54M".
- **NOAK/FOAK restored (Mallory: "Don't remove NOAK, FOAK"):** 1/10 Metric "(NOAK hardware + kg × launch $/kg)"; 2/10 shared band
  "NOAK factory costs"; 9/10 results row "NOAK reached" (2035 / 2039) and footnote "factory_tea v1 FOAK $1,640/tube"; 10/10 kill labels
  "1 MW NOAK cost ÷ incumbent price ≤ 0.85" and "NOAK product cost ÷ pumped loop ≤ 0.70". Pages 5, 6, 13, 14 render-checked.
  Pre-restore builder: `build_isd_v3_prenoak.py`.
- **Kill metrics (10/10) high / low:** 0.82 pass / 0.96 fail; 0.62 / 0.64 pass; 0.29 pass; 2041 revenue ÷ $1B 0.39 / 0.33 fail; chance
  NPV > 0 57% pass / 27% fail. Row-1 note (cost ÷ cost 0.86 / 1.01) unchanged.
- **Plain language** per PLAIN_LANGUAGE.md: NOAK and FOAK are KEPT (Mallory, 28 Nov; restored after a first pass had replaced them); LHP → loop heat pipe(s); MMOD → micrometeoroid / impacts;
  SSO → dawn-dusk sun-synchronous orbit; HX → heat exchanger; P(NPV > 0) → "Chance NPV > 0"; TEA → "Business case"; IT coolant → server
  coolant; QA → quality checks; sat. → "boils at"; MMOD margin → "Impact margin" (defined in the 3/10 footnote); Psat → vapor pressure;
  "Spin-averaged" → "Rotating". All body text ≥ 10 pt (the 10/10 note and ladder went from 9 to 10 pt); footnotes 9 pt.
- **Render fixes after the first v3 render:** 1/10 last mapping row trimmed to two lines ("…Filed May 2026; launch by end 2028.");
  4/10 rim and wall lines reworded so units don't split; 6/10 saving band made full width, one line; 7/10 spin-tax card restructured into
  one line per case (card 210–352 pt); 10/10 "r ≈" → "… m radius". Google Slides ignores U+00A0 when wrapping, so units are kept together by
  rewording, checked with a wrap simulator (`/tmp/wrapsim.py`, Arial metrics) that matched the renders.
- **Method:** templates are gone, so each slide was rebuilt in place: body objects deleted and recreated under the same ids, kicker/title/
  num/foot kept and retexted (`rebuild_v3.py` → `rbNN_k.json`). Writes unguarded, own `isd*` objects only. All ten pages (5–14)
  render-checked after the fixes. Pre-v3 builder: `build_isd_v2_pre500.py`; pre-v3 notes: `in_space_notes_v2.md`.
- The per-slide notes below are from v2 (250 kW Starmind, old TEA numbers); where they differ, this section wins.

## Outline (final)

1. SCOPE & BOUNDARY · 2. ARCHITECTURES · 3. ENVIRONMENT & RADIATOR SIZING · 4. SPUN-TUBE PHYSICS · 5. TWO SPIN DESIGNS ·
6. MASS & COST AT 1 MW · 7. LAUNCH PRICE & SPIN TAX · 8. ASSUMPTIONS & SENSITIVITY · 9. BUSINESS TEA · 10. HOW MUCH TO TRUST IT

## Per slide

### 1/10 · SCOPE & BOUNDARY — "We price heat rejection per installed kW in orbit, launch included, for three anchor loads"
- Three anchors, not the companies' designs: Suncatcher-class 100 kW (SSO 650 km, 4 optical terminals, 1.5 t spun), Starmind AI1 250 kW peak / 175 avg (SSO 600 km, 4 terminals, 3.3 t), Stampede 1 MW (SSO 600 km, 2 terminals, 22.5 t).
- Boundary: IT-coolant loop to space, incl. solar for pump power, spin propellant/control, despun optics and launch of all of it. Out: compute, bus, IT loop, vehicle redesign for spin beyond the 0.5 g cap and 0.5% control allowance, docking/servicing, SG&A and margin.
- Metric: installed $/kW = (NOAK hardware + kg × launch $/kg) ÷ design kW; ratio = spun ÷ cheaper of the other two. Base $500/kg, 5-yr life, P90 MMOD margin; each option re-optimized per case and launch price.
- Sources: `space_tea/src/space_tea/cases.py`, `architectures.py`, `space_tea/README.md`, `MODEL_LIMITATIONS.md`.

### 2/10 · ARCHITECTURES — "All three share panels and the coolant boundary; they differ in what moves the ammonia"
- Pumped loop: pumps at 250 kPa, single phase, 60.5 °C mean radiator with a 10 K glide, 8 valve zones in 2 loops, 24 kW pump power at 1 MW (2.4%).
- LHP: 1.2 µm sintered wick, two-phase, 51 °C (sat. 52 °C), 341 LHPs of 3 kW at 1 MW, no pump power.
- Spun thermosiphon: g = ω²r, two-phase, 53.5 °C (sat. 54.5 °C), 878 sealed 11.9 m tubes, 4 kW (0.4%) to pump IT coolant out to the rim.
- Weakest modelling points: pumped loop has no flow-distribution analysis; LHP at 3 kW each is optimistic (flight ≤ 1–2 kW), which favors the LHP; spun tube has no rotating-frame flooding data.
- Shared: AZ-93 (ε 0.90, α 0.20), 6061 fins, 70/60 °C IT coolant via a 4 K HX; two-phase evaporators are pinched at the 60 °C supply.
- Sources: `architectures.py`, `cases.py`, `outputs/trade_summary.csv`, `MODEL_LIMITATIONS.md`.

### 3/10 · ENVIRONMENT & RADIATOR SIZING — "At 70/60 °C coolant every option needs 1.2–1.4 m² of two-sided panel per kW"
- Environment: Earth IR 237 W/m², albedo factor 0.10 (dawn-dusk SSO). Fixed panel edge-on: view factor 0.25 → 55 W/m² absorbed, 181 K effective sink; spun panel rotation-averaged: 0.33 → 72 W/m², 194 K. Blockage 0.95 fixed / 0.90 spun.
- 1 MW results: planform 1,320 / 1,171 / 1,409 m² (loop / LHP / spun); net 757 / 854 / 710 W/m²; panels 3.32 / 3.07 / 3.61 kg/m², 4.38 / 3.59 / 5.08 kg/kW.
- MMOD margin is a real area driver for the pumped loop (+23% at 1 MW; a hit vents a zone) vs +2% LHP, +0.4% spun.
- Calibration: SpaceX's 110 m² for Starmind AI1 at 120 kW average implies ~81 °C radiators; our pumped loop needs 135 m² at 70/60 °C, so the boundary is conservative for all three.
- Derived on the slide (not stored in the repo): view factor F = q_abs ÷ (ε·237 + α·0.3·1361·f_alb) and sink T = (q_abs/εσ)^¼, from `environment.py` constants and `trade_summary.csv` q_abs.
- Sources: `environment.py`, `radiator.py`, `cases.py`, `outputs/trade_summary.csv`, `trade_results.json` (starmind_calibration).

### 4/10 · SPUN-TUBE PHYSICS — "Flooding, not pumping head, caps a spun tube at ~1.1 kW and sets the 4.9 rpm spin"
- Envelope table: usable kW per tube at 60% of the Kutateladze/Wallis limit vs axial g for 10.7/16.6/22.9 mm bores, plus Bond number for 16.6 mm. Design point 1.15 kW at 0.35 g, 16.6 mm.
- Flooding sets spin: 1.14 kW/tube needs 0.35 g at r = 12.9 m → 4.9 rpm. Bond ≥ 4 at the inboard end is close behind (0.054 g at 2 m → Bo 5.9). Rim 0.38 g (cap 0.5 g).
- Head never binds: 14 kPa centrifugal vs 22 kPa LHP wick, 0.1 kPa grooved wick. Coriolis on the vapor = 9% of the local field, reported not modeled.
- 11.9 m sealed tubes fit New Glenn (~22 m) and Starship (~17 m): no on-orbit joints. Wall: NH3 at 85 °C (4.64 MPa) needs ~1.0 mm on a 43 MPa allowable; 1.25 mm is the handling floor (space_tea: 1.0 mm minimum rounded up in 0.25 mm steps). factory_tea uses 80 °C, 4.2 MPa for the same tube.
- Sources: `spin.py`, `envelope.py`, `outputs/envelope_flooding.csv`, `envelope_pumping_heads.csv`, `trade_summary.csv`, `siphon-shared/space_product_spec.json`.

### 5/10 · TWO SPIN DESIGNS — "Low spin (≤ 0.1 g) costs the same to build but needs fatter tubes and weighs 20% more"
- High spin (base optimum, rim ≤ 0.5 g): 2.0/13.9 m, 4.9 rpm, 0.35/0.05/0.38 g, 19.05 × 1.25 mm, 1.14 kW/tube, 878/MW, $365/tube, 6.68 kg/kW, $816/kW.
- Low spin (whole spoke ≤ 0.1 g): 5.0/16.9 m, 2.1–2.2 rpm, 0.08/0.03/0.09 g, 25.4 × 1.5 mm, 1.18 kW/tube, 852/MW, $376/tube, 8.03 kg/kW, $843/kW.
- Why heavier: 3.62 vs 2.25 kg per 11.9 m tube is most of the +1.35 kg/kW.
- Spin-rate trade at 1 MW ($500/kg): 2 m hub at 0.1 g cap fails (inboard 0.014 g, Bo < 4); 5 m/0.1 g = 1.01; 2 m/0.5 g = 0.86; a 1 g cap only reaches 0.85 (12.7 mm tubes, 1,776 of them).
- Sources: `outputs/two_designs.csv` ($500/kg rows), `spin_rate_trade.csv`, `run.py` (DESIGNS), `RESULTS.md` §4, §4b.

### 6/10 · MASS & COST AT 1 MW — "The spun tube's $580/kW saving at 1 MW is pumps and their solar power, not panels"
- Table by component (kg/kW and hardware $/kW, loop / LHP / spun): panels incl. QA 4.38/3.59/5.08 kg, $563/436/575; lines+valves+NH3 0.64/1.04/0.57, $69/8/1; pumps or LHP units 0.82/1.13/–, $340/3,069/–; HX 0.80 each, $60 each; pump solar 0.20/–/0.03, $363/–/60; spin systems –/–/0.19, $121. Totals 6.84/6.55/6.68 kg/kW; $1,395/3,573/816.
- Saving vs pumped loop: pumps $340 + pump solar $303 + lines $68 − spin $121 − panels $11 ≈ $578/kW (headline rounds to $580).
- LHP hardware is dominated by 341 units at $9k each.
- Spin extras: $181/kW at 1 MW (2 terminals) vs $2,075/kW at 100 kW (4 terminals).
- Flight tube $365 = $99 tube+fin + $170 flight QA + $96 coating (factory_tea: $369).
- Sources: `outputs/mass_breakdown.csv`, `cost_breakdown.csv`, `two_designs_tea_inputs.json`, `architectures.py`; factory_tea cross-check `siphon-shared/finished_raw_index.json`, `factory_tea/RESULTS.md`.

### 7/10 · LAUNCH PRICE & SPIN TAX — "High spin wins every case below ~$600/kg; at Falcon 9 prices only 1 MW still wins"
- Full sweep (high spin): Suncatcher 0.82 → 1.19, Starmind 0.76 → 1.06, Stampede 0.71 → 0.95 from $100 to $3,600/kg.
- Best alternative never switches: LHPs for Suncatcher, pumped loop for Starmind and Stampede, at every price.
- Break-even launch price (hardware gap ÷ mass gap at the $500/kg designs, against each alternative, lowest crossing): high spin ~$600 (Suncatcher), ~$1,200 (Starmind), >$22k/kg for Stampede (lighter than the pumped loop; only the slightly lighter LHPs cross, far outside the sweep); low spin ~$300 / ~$360 / ~$470.
- Spin tax: $50k and 15 kg per despun terminal (assumption). Without despun optics at $500/kg: Suncatcher 0.98 → 0.63, Starmind 0.92 → 0.75, Stampede 0.86 → 0.84.
- Sources: `outputs/launch_sweep.csv`, `two_designs.csv`, `scenarios.csv`, `trade_summary.csv`, `cases.py`.

### 8/10 · ASSUMPTIONS & SENSITIVITY — "At 1 MW no single input makes the spun tube lose; the 100 and 250 kW cases can flip"
- Register (base, range, basis, 1 MW ratio low → high, small cases): launch $/kg 500 (100–3,600) 0.71 → 0.95; spun structure 0.6 kg/m² (0.3–1.2) 0.79 → 1.00; rim cap 0.5 g (0.2–1.5) 0.99 → 0.79; pump mass 0.5 kg/kW (0.25–2) 0.90 → 0.70; MMOD flux 0.003 (0.001–0.01) 0.92 → 0.77; solar $15/W (5–50) 0.90 → 0.76; despun optics $50k (20–200k) 0.85 → 0.93 but 0.80 → 1.89 for Suncatcher; LHP size 3 kW (1.5–10) 0.86 → 0.95 but 0.87 → 1.49 for Suncatcher.
- Worst single input at 1 MW is spun panel structure at 1.2 kg/m², which reaches parity (1.00), not a loss.
- Small cases flip on launch price, spun structure, rim cap, optics cost and LHP size (orange on the slide).
- Next at 1 MW: fixed-panel structure, spun deployment share, inboard Bond limit. Flooding margin, Al price and tube $/m move it ≤ 0.02.
- Sources: `cases.py` (PARAMS), `outputs/tornado_ts_ratio.csv`.

### 9/10 · BUSINESS TEA — "High spin earns +$64M NPV with 60% odds; low spin waits until 2037 and loses $54M"
- Inputs: 80 MW in 2030 +40%/yr (cap 3 GW/yr); mix 25% 1 MW / 45% 250 kW / 30% rack; spin-compatible 60/25/10%; launch $800/kg in 2030, −15%/yr, $100 floor; price 15% below customer's best installed alternative; 3 yr × $12M R&D + $8M NRE, then $8M/yr; learning 20%/doubling to NOAK at 100 MW; capture ramp 5/15/30/40%.
- High vs low spin: NPV +$64.5M / −$54.1M; IRR 18% / −1%; P(NPV>0) 60% / 31%; peak cash $116.5M / $225.1M; first sales 2032 (launch ~$580/kg) / 2037 (~$260/kg); 2041 revenue $419.2M / $354.1M; NOAK 2035 / 2038.
- NPV = 0 (high spin) at a 19.5% discount, 46 MW deployed in 2030, or $1,301/kg launch in 2030.
- Biggest NPV swings: our discount (5–30%: +$213M to −$202M) and the pumped loop's pump-power cost ($120–1,200/kW: −$10M to +$309M). The case rests on how expensive the incumbent's pump power is.
- Sources: `inputs/space_radiators.toml`, `inputs/space_radiators_lowspin.toml`, `inputs/conventions.toml`, `tea/space_radiators.py`, `results/space_radiators{,_lowspin}/summary.md`.

### 10/10 · HOW MUCH TO TRUST IT — "Tube cost and fin physics are well grounded; flooding under spin has never been measured"
- Kill metrics high / low spin: 1 MW NOAK cost ÷ incumbent price ≤ 0.85: 0.82 pass / 0.96 fail (the TEA prices the incumbent at cost ÷ 0.8, a 25% margin; cost ÷ cost it is 0.86 / 1.01 and both fail, so the pass rests on that margin); NOAK product ÷ pumped loop ≤ 0.70: 0.62 / 0.64 pass; spin-compatible share ≥ 0.25: 0.29 pass; 2041 revenue ÷ $1B line: 0.42 / 0.35 fail; P(NPV>0) ≥ 50%: 60% pass / 31% fail.
- Validation ladder: tilted rig (1–30° tilt gives 0.02–0.5 g axial) → turntable (Coriolis, start-up) → parabolic flight → rideshare demo in the R&D years.
- Well grounded: tube cost (within 1% of factory_tea), exact fin solution, NH3 Psat (within 1% of NIST; latent heat ~4% high), launch arithmetic. Structure/deployment mass (a top driver) and optics cost are assumptions. Assumed: structure/deployment mass, pump/LHP/optics costs, MMOD flux, market and spin shares. Untested: rotating-frame flooding and Bond limits, Coriolis, start-up, vehicle redesign for 0.38 g, servicing. Not compared: pumped two-phase loops, integrated vapor-chamber panels.
- Backup deck slide 26 fixes: 0.02–0.1 g holds only at r ≈ 4.5–5.6 m (rim 0.16–0.63 g); ~270× is vs a grooved wick (137–549×) but 0.7–2.6× an LHP wick; a ground turntable puts 1 g across the tube.
- Sources: `results/space_radiators{,_lowspin}/summary.md`, `MODEL_LIMITATIONS.md`, `RESULTS.md` §5–6, `trade_results.json` (slide26_checks), `envelope.py`, `docs/deck_review.md`.

## Decisions made for Mallory

1. **Reference case.** Deep dives 3–6 and 8 use the 1 MW case at $500/kg, because the summary slides headline it and it is 51% of 2041 revenue at 1ebbfe0 (500 kW class 36%). Small-case behavior is shown where it differs (7, 8).
2. **High spin is the base everywhere; low spin is the bound**, as in the repo and the summary slides.
3. **Break-even launch price (7/10)** is computed in closed form as hardware gap ÷ mass gap using the $500/kg designs (my derivation). Linear interpolation of the launch sweep gives ~$630 (Suncatcher) and ~$1,330 (Starmind) for high spin; both are within the sweep brackets. I picked the closed form because it explains why Stampede has no crossing (spun is lighter too).
4. **Tube cost.** Manufacturing owns it, so the slides show space_tea's $365 fit next to factory_tea's $369. The trade numbers ($816/kW etc.) use $365, as the summary slides do. Logged in `xchange.md`.
5. **Backup deck slide 26 corrections** go on 10/10, labelled "Backup deck slide 26" per the coordinator.
6. **Table style.** Numeric tables put each column's values in one cell (paragraphs) to cut request volume ~3×; "spun cheaper" and "flips" are marked by bold teal / bold orange text, not cell shading. US spelling throughout.
7. **Write guard.** Guarded writes collided with the manufacturing builder 5 times in a row. From slide 3 on I sent build batches without `writeControl`. Every request in them names only my own `isdNN_*` objects, with text ranges that are ALL or computed from my own just-inserted text, so there is no stale-index risk. The final reorder was sent guarded. Each slide was then render-checked.
8. **Reorder.** `updateSlidesPosition` needs ids in current deck order, so a single reversed list was rejected. I used 10 single-slide moves in one guarded batch.

## Discrepancies and observations (summary slides were not changed)

1. **spc1 "~20% extra area" for the pumped loop.** The model gives 15–23% by case and **23% at 1 MW** (capacity lost 18.5% → oversize 1.227). "~20%" is a fair middle, but at 1 MW it is 23%.
2. **spc2 footnote "spun tube 0.7–2.6× a loop-heat-pipe wick".** That range is for backup deck slide 26's 30 m disk at 2–4 rpm (5→35 m). The actual 12 m high-spin design develops **14 kPa = 0.63×** a 22 kPa LHP wick, below the quoted range. The conclusion (head is not the limit) still holds. Deep dive 4/10 shows the design value.
3. **Low-spin tube wall.** space_tea rounds the wall up in 0.25 mm steps: 4.64 MPa × 25.4 mm ÷ (2 × 43 MPa) = 1.37 mm → **1.5 mm**. RESULTS.md quotes factory_tea at **1.40 mm** ($378). My rough estimate (not a model run): at 1.40 mm the low-spin tube is ~6% lighter, about −0.2 kg/kW, so "+20% heavier" would be closer to ~+17%. High spin has the same conservatism (1.03 mm needed, 1.25 mm used). Both designs are conservative on mass; the ranking does not change. The "$378 at 1.40 mm" figure appears only in `space_tea/RESULTS.md` §4b; I did not find it in factory_tea outputs.
4. **Market calibration.** `inputs/space_radiators.toml` says 80 MW in 2030 growing 40%/yr is "calibrated so cumulative deployments reach ~1.5 GW by 2035 (ABI 1.54 GW)". The arithmetic gives **1.31 GW** cumulative for 2030–2035 (1.74 GW through 2036), about 15% below ABI. That is a small conservative bias in the TEA.
5. **Headline rounding.** 6/10 says $580/kW; the exact gap is $578/kW ($1,394.8 − $816.4). Shown exactly in the slide's derivation line.
6. **Spun structure at 1.2 kg/m²** gives exactly 1.00 at 1 MW (parity). The 8/10 headline says "no single input makes the spun tube lose", which is accurate, but it has no margin at that bound.
7. **LHP size.** The 3 kW-per-LHP base is above typical flight units (≤ 1–2 kW, per cases.py), which favors LHPs. At 1.5 kW the Suncatcher ratio improves to 0.87 (LHPs cost $9,861/kW and the pumped loop becomes the best alternative); at 10 kW LHPs win Suncatcher (1.49). So the base understates the spun tube's margin at 100 kW unless multi-kW LHPs fly.

## Unfinished / caveats
- No charts: all ten slides use tables and text. Images cannot be inserted; drawn bar charts were not needed for an expert reading deck.
- Slide-number references between deep-dive slides use "n/10" kickers only; no cross-references to final deck numbers.
## Fact-check changes (review/factcheck.md, applied 12:27Z)

| # | Deep dive | Change |
|---|---|---|
| 5 | 1 | Suncatcher basis "Google research blog" → "Assumed; Google: 'a rack'" (100 kW is our assumption) |
| 6 | 3 | Env table header "Input (all cases)" → "Input (600 km)"; footnote adds "Suncatcher at 650 km absorbs 2–3% less (53 / 71 W/m²)" |
| 7 | 3 | Calibration box: "Starmind AI1's earlier spec (110 m² for 120 kW average)…" |
| 8 | 4 | Wall line: "NH₃ at 85 °C (4.64 MPa) needs ~1.0 mm on a 43 MPa allowable; 1.25 mm is the handling floor (factory_tea uses 80 °C, 4.2 MPa)" |
| 9 | 6 | "Spin extras (spin systems + rim-pump solar): $181/kW…" |
| 10 | 6 | Mass: "(5.08 vs 4.38 kg/kW: thicker wall, and 7% more area at 53.5 °C)" |
| 11 | 7 | Stampede high-spin break-even "none: lighter" → ">$22k/kg" (crossing vs LHPs; the builder now takes the lowest crossing against either alternative). The fact-check's ~$21k used rounded 6.55 kg/kW; the CSV values give $21.7k |
| 12 | 8 | "Next at 1 MW:" → "Also at 1 MW:" |
| 13 | 8 | "MMOD flux, /m²/yr" → "MMOD ≥ 0.3 mm, /m²/yr" (the suggested longer label does not fit the column) |
| 14 | 10 | Kill label → "1 MW NOAK cost ÷ incumbent price ≤ 0.85"; new note under the table: "Row 1 uses the incumbent's price (cost ÷ 0.8, a 25% margin). Cost ÷ cost it is 0.86 / 1.01 and both fail: the pass rests on that margin." Kill table columns 226/64/64; validation ladder moved down 6–8 pt to make room |
| 15 | 10 | Headline → "Tube cost and fin physics are well grounded; flooding under spin has never been measured" ("in a spinning tube" shortened to "under spin" to keep two lines); the "Well grounded" bullet now leads with tube cost and says Psat, not all NH₃ properties; structure mass flagged as a top driver |

All changed slides (1, 3, 4, 6, 7, 8, 10) were render-checked after the change. Rebuild with `build_isd.py` (current); the patch batches came from `fix_factcheck.py`; the pre-fix builder is kept as `build_isd_v1.py`.
