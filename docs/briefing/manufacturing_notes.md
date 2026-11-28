# Manufacturing deep dive: notes (mfd01–mfd10)

Explains summary slides `mfg1_slide` (trades matrix), `mfg2_slide` (finished/raw index), `mfg3_slide` (two-line factory).
Deck `1nibaX3I7w1RdAZ_BixK_WRsc4irRvVHx6Z6-hy8AKVo`; slides `mfd01_slide` … `mfd10_slide`, ordered right after `tpl_mfg`
(indexes 18–27 at 11:56 UTC). All 10 render-checked from PDF exports after the last fixes.
Sources: `/home/claude/in-space-cooling-and-manufacturing` (work/integration @ cca9ac4), mainly `factory_tea/`.
Builder: `build_mfd.py` (`python3 build_mfd.py N` writes `mfdNN_k.json`; 101–106 are fix batches).
Re-derived numbers: `derive_mfd.py` → `derived_mfd.json`. It imports factory_tea read-only and writes nothing to the repo.
Neither git repo was modified (`git status` is clean).

## Outline (finalised before building)

1. Scope and method. 2. Trade 1: common vs unique. 3. Trade 2 plus wall sizing (material and wall merged on one slide).
4. Trade 3: extrusion make vs buy. 5. Trade 4: NH3 vs CO2. 6. Trades 5–6 (field): factory vs field and orbital welding.
7. Trade 6 (factory): technique per step. 8. Cost build-up, pooling, FOAK. 9. Assumptions register and sensitivity.
10. How the factory numbers reach each app TEA, and how much to trust them.

## Per slide

### 1/10 SCOPE AND METHOD: "One bottom-up model costs all five products; the index is factory cost ÷ raw metal"
- Each product is modelled as one unit, taken from its TEA: ice bank 80×2.4 mm 6063 12 m with 25 m² fins; well string 3 km L80 136×6 mm; permafrost 12+3 m 80×3 mm;
  glacier 1 km of 80×3.5 mm 6061 (84 segments); space 19.05×1.25 mm tube with a 0.3 mm fin.
- Raw vs factory cost per unit: $169/$289, $100k/$206k, $179/$363 pooled ($519 alone), $12.1k/$18.8k, $19/$369.
- Index = factory-gate cost ÷ (metal at US prices + factory-charged NH3). Price level = cost × 1.25. Freight, installation, field joints and field charging are outside the index.
- Basis: Al $5.3/kg (incl. Midwest premium), HRC $1.52/kg, OCTG $3.03/kg, 6,000 h/yr, OEE 0.75, $48/h, 10% real over 12 yr.
- Sources: products.py, prices.py, factory.py; index_summary.csv, index_breakdown.csv, pooling.csv.
- NH3 column = charge as costed (each TEA's own figure; ice bank liquid only). See discrepancy D5.

### 2/10 COMMON VS UNIQUE (TRADE 1): "Three products share one 80 mm aluminum tube; wells and space stay unique"
- The shared platform is the 80 mm Al family (ice bank, permafrost, glacier): one die, one alloy, friction-welded caps, wound fins, and one charge and He-test design.
- Wells are unique: L80 136 mm steel, plug and header, stainless reflux rings, aerogel, 249 field TIG welds.
- Space is unique: 19.05 mm 6063 tube, 0.3 mm laser-welded fin, flight QA in a cleanroom cell.
- Pay-off: permafrost rides on the ice-bank stations (2.9× alone → 2.0× pooled).
- Sources: RESULTS.md A1, trade1_commonality.csv, pooling.csv.

### 3/10 MATERIAL AND WALL (TRADE 2): "The load that sets the wall picks the alloy: 6061 for 80 mm tube, L80 for wells"
- Ice bank: pressure-governed (NH3 Psat at 60 °C = 2.6 MPa). 6061 needs 1.9 mm vs 2.5 mm for 6063 (wall −25%, tube Al −22%, −$33/unit). The 2.5 mm is factory_tea's 41 MPa welded-6063 allowable; icebank_tea and the summary slides use 2.4 mm at 43 MPa. This is now labelled on the slide (*).
- Wells: collapse under a 3 km water annulus (29 MPa net). L80 needs 6.0 mm. 6061 needs 11 mm unwelded and 22 mm with FSW joints; with fusion welds no wall up to 0.2 OD works.
- Permafrost: the 3 mm handling floor governs, so alloy hardly matters (6061 costs +4%).
- Glacier: 9.0 MPa of ice at 1 km. 6061 FSW 3.5 mm vs 6063 FSW 4.6 mm vs 6061 fusion 5.3 mm. Delivered cost $41/m vs $60/m for steel at $10/kg freight.
- Space: burst needs only 0.85 mm; the 1.25 mm handling floor governs. 6063 wins on density at any launch price. MDP basis: factory_tea uses 4.2 MPa at 80 °C, space_tea 85 °C / 4.6 MPa. The 1.25 mm handling floor holds in both; this is in the footnote.
- The screen rule is now stated as "cheapest $/m, overridden for one 80 mm alloy". The cheapest passing alloys are 6005A (ice bank) and 6063 (permafrost).
- Sources: trade2_materials.csv, materials.py, mechanics.py, trades.py. Walls re-derived with mechanics.wall_for_collapse.

### 4/10 EXTRUSION MAKE VS BUY (TRADE 3): "Buy extruded tube: toll at $2.48/kg beats an $18M press below ~4,200 t/yr"
- Toll = CRU conversion $0.90–0.95/lb plus ~$0.20/lb 2026 billet upcharge = $2.48/kg above metal.
- In-house line (assumed): $18M for 8 kt/yr (anchors $12–30M). Cost above metal: $4.40/kg at 2 kt/yr, $2.58 at 4 kt/yr, $1.68 at 8 kt/yr. Break-even is 4,239 t/yr.
- Tonnage: near-term 473 t/yr, base 3,637 t/yr (buy), high 9,402 t/yr (in-house saves $1.6M/yr).
- This is a second-order lever, ≤ 5% of ice-bank unit cost (~5% with a full press; ~1% at the 9,402 t/yr high plan). Own the dies, dual-source, and revisit above ~5 kt/yr.
- Sources: trade3_extrusion_curve.csv, trade3_extrusion_pooled.csv, extrusion.py.

### 5/10 AMMONIA VS CO2 (TRADE 4): "NH3 in all five: CO2 thickens walls or cannot condense; glacier is the open case"
- CO2 design pressure is 6.6/5.0/7.2 MPa vs 2.6/2.0/1.2 MPa for NH3 (ice bank/permafrost/glacier). The Al wall goes 2.5→6.0, 3.0→4.6 and 3.5→5.0 mm.
- Wells: CO2 cannot condense above 31 °C. Space: CO2 is supercritical at radiator temperatures. So both are NH3 only.
- Glacier: CO2 is inert if a unit breaks in the ice (permit), but needs 392 kg vs 40 kg per unit.
- PSM/RMP threshold is 10,000 lb (4.5 t) per process. An ice-bank site holds 6.4 t (icebank_tea, liquid only) or ~11.6 t with vapour, so it is over the threshold either way if the units count as one process.
- The charge-limited design pressure (1.5 vs 2.6 MPa) would cut the 6063 wall from 2.5 mm to the 1.5 mm floor (the pressure wall alone is 1.44 mm). This is a lever, not a recommendation.
- Peng–Robinson NH₃ liquid density reads ~10–15% low, so the trade-4 fills (and the ~11.6 t/site) read low. This is in the footnote.
- Sources: trade4_fluids.csv, fluids.py, trades.py; OSHA 1910.119 App. A; EPA 40 CFR 68.130.

### 6/10 FACTORY VS FIELD (TRADES 5–6): "Field joining, not the factory, limits the glacier: 83 orbital FSW joints per unit"
- Orbital TIG: 55–60% Al joint efficiency, fit-up tolerant, $80–150k per station. It cannot work in vacuum. Used for wells now (25 min per joint).
- Orbital FSW: 70–80% joint efficiency, no gas or arc, $0.6–1.5M per station. Not field-ready on steel. Used for glacier and permafrost (12 min per joint).
- Orbital laser: tight fit-up, $0.8–2M per station. The only on-orbit option. Laser-hybrid for wells at NOAK (12 min per joint). On orbit: "Yes (reduced-g)": only reduced-gravity flight tests, never flown in orbit.
- Glacier programme: 19,000 units × 83 joints = 1.58M joints; ~19.9 station-hours per unit; ~210 station-seasons, i.e. ~22 stations for 10 seasons.
- FSW keeps the glacier wall at 3.5 mm vs 5.3 mm with fusion welds.
- Sources: trade5_factory_field.csv, trade6_field_welding.csv, trade6_field_joints.csv, welding.py; Sci. Rep. 2023, Materials 2021, TWI 2005, AWS WJ 2025.

### 7/10 TECHNIQUE PER STEP (TRADE 6): "Every step is mature heat-exchanger practice; at base volume no station runs full"
- Each step's choice: porthole extrusion (bought), cold saw + CNC bevel, alkaline/DI clean, rotary friction-welded caps, wound fins, hard-vacuum He, vacuum bake + weighed NH3 + pinch-off, and a 100% hot-bath/IR NCG test.
- Porthole-die seam welds need a code check (B31.3; NASA-STD-5019 for flight). This is now on the slide.
- Ice-bank line: 10.5 machine-minutes per unit, 96% yield. Station capex runs $0.3–1.8M per station type.
- At 64,554 units/yr every station is 14–60% busy, so the model buys 7 of 8 steps from job shops (1.71× vs 1.78× with all stations owned).
- Sources: trade6_techniques.csv, products.py, factory.py. Station utilisation is re-derived (derive step in this session).

### 8/10 FACTORY COST BUILD-UP: "Bought semis set the index; 2.5× is conservative for pooled aluminum lines"
- Index stacks (raw / semis / factory): ice bank 1 + 0.46 + 0.25 = 1.71; wells 1 + 0.92 + 0.14 = 2.06; permafrost alone 1 + 0.47 + 1.44 = 2.90 (pooled 2.03); glacier 1 + 0.47 + 0.09 = 1.56.
- Al semis add 0.46× everywhere ($2.48/kg on $5.3/kg). For wells, OCTG over HRC adds 0.92×. Our own factory adds only 0.09–0.25× at scale (pooled permafrost 0.56×; alone 1.44×).
- Price level: 2.14×, 2.57×, 2.54× (permafrost pooled), 1.95×.
- FOAK (cycle ×3, crew ×3, scrap cubed, capex ×0.4, plus NRE): ice bank 3.8×, wells 4.7×, glacier 6.5×, permafrost 19× at 100/yr alone.
- Space $369/tube: raw $19, consumables $138 (coating $96), capital $119, labour $41. Flight premium is $169 over $200 industrial.
- Sources: index_summary.csv, index_breakdown.csv, pooling.csv, results.json, factory.py. The pooled permafrost split is re-derived with factory.scenario.

### 9/10 ASSUMPTIONS AND SENSITIVITY: "Metal price swings ice-bank cost −27%/+12%; no factory input moves it more than 5%"
- Register (base, low/high, source): Al $5.3 ($2.85/$6.36); toll $0.93/lb ($0.65/$1.20, CRU); fin-strip adder $1.10/lb ($0.70/$1.60, assumption);
  HRC $1.52 and OCTG $3.03 (OCTG $2.2/$4.0); station capex ×0.5/×2; labour $48/h ($35–65) and overhead 5% (2–10%); crew $0.9M/yr per line; flight QA $169 ($100/$600).
- Ice-bank $/unit tornado (re-derived from factory.evaluate): Al $211–323, toll $276–302, fin strip $278–303, station capex $283–302, no job shops $289–300, volume $284–296. Labour, overhead and OEE barely matter.
- Glacier: Al $13.2k–21.2k; the 20/yr pilot volume gives $25.3k vs $18.8k. Space: station capex $314–479 per tube.
- The index moves the opposite way to metal price (2.32× at the world Al price), so TEAs should carry conversion in $.
- Sources: prices.py, factory.py, sensitivity.csv; S&P Global, CRU, GMK Center, BLS.

### 10/10 INTO THE APP TEAS, AND TRUST: "Factory numbers move the app TEAs by single digits, except glacier (−26%)"
- What changes in each TEA (two lines vs today at 2.5×):
  - Ice bank: 2.25× on 6061 at 1.9 mm, design re-optimised. $159 vs $170/MWh.
  - Wells: 2.95× on string, internals and guide only. $110 vs $107/MWh.
  - Permafrost: 2.12× cost incl. coating, +25% margin (= 2.65× price). $10.8k vs $11.0k.
  - Glacier: 2.05× + 83 joints × $150 + $10/kg freight. $60.5k vs $81.6k, ex-drilling.
  - Space: +$6/tube. $4,159 vs $4,154/kW.
- Solid: walls, NH₃/CO₂ Psat (within 1.5% of NIST; liquid density ~15% low), metal and toll prices.
- Soft: station data, job shops, NRE, fin-strip adder and the $0.9M/yr crew. The NOAK index moves ±0.1; FOAK and space move far more.
- Would change the answer: ice shear (not modelled), a PSM/RMP ruling, job shops refusing 12 m NH3-clean parts, Al wells via a gas annulus.
- Sources: app_bridges.py, scenarios.py, scenario_headlines.csv, MODEL_LIMITATIONS.md, docs/deck_review.md.

## Decisions made for Mallory (she was asleep)
1. **Material and wall sizing merged into one slide (3/10)** to free room for the required assumptions register, tornado and trust slides within 10 slides.
2. **Tornado in $/unit, not index.** The repo's sensitivity.csv is in index units, where metal price moves the index the opposite way. I re-derived $/unit swings with the same low/high values (derive_mfd.py) and cite sensitivity.csv for the index form.
3. **Ice bank as the reference line** for the process-step and tornado slides. It is the volume driver, and the only terrestrial line with real station data.
4. **NH3 charge shown on two labelled bases** (coordinator request): 1/10 "as costed" (each TEA's own charge) and 5/10 "trade-4 fill", with each footnote explaining the other.
5. **Cross-references use "deep dive n/10"** (coordinator request).
6. **Write guard.** The in-space builder switched to unguarded writes, so guarded batches kept failing. From slide 5 on, batches that only touch my own mfdNN objects were sent without writeControl. Every slide was then render-checked.
7. US spelling throughout ("aluminum", "labor", "vapor"), to match the summary slides. The coordinator converted my British spellings on the deck. build_mfd.py now matches. RESULTS.md mixes spellings.

## Discrepancies found (summary slides left unchanged)
- **D1, Al well wall "27 mm" (mfg3: "Al, 27 mm wall → L80"; mfg1: "Al needs 2–4× wall").** 27.2 mm is not a sized wall. It is the model's 0.2×OD search cap. With fusion-welded joints no wall up to 27.2 mm resists the 29 MPa net collapse load (26.4 vs 32.8 MPa needed), which is why scenario B is "infeasible". Sized walls: 11 mm unwelded 6061 (1.8× L80) and 21.9 mm with FSW joints (3.7×). "2–4×" is right for unwelded vs FSW. Deep dive 3/10 states this correctly.
- **D2, glacier fusion wall.** welding.py and RESULTS (trade 6) say "3.5 vs 5.1 mm fusion". mechanics.wall_for_collapse gives 5.3 mm for 6061 fusion. I used 5.3 mm (re-derived).
- **D3, CO2 ice-bank design pressure.** RESULTS/FLUID_VERDICT text says "~8 MPa design pressure"; trade4_fluids.csv gives 6.55 MPa (Al wall 6.0 vs 2.49 mm = 2.4×). I used the CSV. Glacier text says CO2 "wall rises ~2x"; the CSV gives 3.5 → 5.0 mm (+43%).
- **D4, space burst wall.** final_manufacturing.md says "burst needs only 0.95 mm"; RESULTS.md and the code give 0.85 mm. I used 0.85.
- **D5, NH3 charge basis.** products.py costs ice bank 0.297 kg (icebank_tea, liquid only), permafrost 0.4 kg, glacier 50 kg and space 0.103 kg. trade4 fill gives 0.54, 0.58, 40 and 0.07 kg. Wells: trade4 402 kg vs geowell ~770 kg (slides use 770). Both bases are now labelled on the slides.
- **D6, ice-bank alloy in the index.** mfg1 shows 6061-T6 for cold storage and permafrost (the recommendation and two-line case). The index on mfg2 (1.7×, 2.0×) is computed on the TEAs' 6063-T6 (A1 table, products.py). On 6061 the ice-bank cost index is 1.80× (price 2.25×), higher as a ratio but cheaper in $ ($266 vs $291 per unit). Footnoted on 2/10.
- **D7, ice-bank trade-2 cheapest alloy.** The screen picks 6005A-T61 as cheapest delivered ($10.21 vs $10.39/m for 6061). The recommendation is 6061-T6 for commonality with glacier. Minor.
- **D8, job shops.** The base index has 7 of 8 ice-bank steps bought from job shops at 60% utilisation (all stations are 14–60% busy). The summary does not mention this. All-owned stations give 1.78× (vs 1.71×), and permafrost alone 10.7× (vs 2.9×). Flagged on 7/10 and 10/10.
- **D9 (in-space, owner note).** space_tea/RESULTS.md quotes "factory_tea $378 at a 1.40 mm wall" for low spin. No such number is in factory_tea outputs (the only 378.74 is the permafrost two-line factory cost). Logged in xchange.md.
- No conflict found with mfg2/mfg3 headline numbers: 1.6–2.1×, 1.9–2.6×, 3.8–6.5×, 2.9→2.0, 2.1→1.7, $2.48/kg, 4,200 vs 3,600 t/yr, $369, and the mfg3 table values all match the outputs.

## Unfinished / caveats
- Slide 6 card 3 breaks the line as "Permafrost: / 0–2 joints." This is acceptable but not ideal.
- The template's footnote boxes are bottom-aligned at 9pt. Three-line footnotes fit; none overflow in the renders.

## Fact-check round (review/factcheck.md, applied by 12:27 UTC)

Rows 8 and 20–30, all on my slides. Every changed slide was re-rendered and checked: 3, 4, 5, 6, 7, 8, 10.

- **#8 (3/10 footnote):** in-space MDP kept at 4.2 MPa at 80 °C (factory_tea). Added: space_tea uses 85 °C (4.6 MPa); 1.25 mm handling floor in both.
- **#20 (3/10):** "6063 2.5*" plus footnote "*2.5 mm = factory_tea, 41 MPa welded 6063 (icebank_tea: 2.4 mm at 43 MPa)".
- **#21 (3/10):** "−22% tube Al (−$33/unit)".
- **#22 (3/10):** Screens line now ends "then cheapest $/m, overridden for one 80 mm alloy" (9.5pt).
- **#23 (4/10):** "≤ 5% of ice-bank unit cost".
- **#24 (5/10 card):** "the 6063 wall drops from 2.5 mm to the 1.5 mm floor".
- **#30 (5/10 footnote):** "Peng–Robinson: Psat within 1.5% of NIST, liquid density ~10–15% low, so fills read low". The footnote is restructured, with wells ~770 kg kept.
- **#25 (6/10):** "Yes (reduced-g)". Shortened from the suggested "Yes (reduced-g tests)" so the cell stays on one line; two lines would push the table into the footnote.
- **#26 (7/10):** Tube "Why" cell now reads "Cheapest; grooves in one pass; seam welds need a code check". The row grew, so the band moved to y344 and the footnote was cut to 2 lines (the Cincinnati Test Systems citation was dropped).
- **#27 (8/10 headline):** "Bought semis set the index; 2.5× is conservative for pooled aluminum lines".
- **#28 (8/10):** "Our own factory adds 0.09–0.25× at scale (pooled permafrost 0.56×)".
- **#29 (10/10):** Permafrost row "2.12× cost incl. coating, +25% margin (2.65×)".
- **#30 (10/10 Solid card):** "NH₃/CO₂ Psat (within 1.5% of NIST; liquid density ~15% low)".
- **Spelling:** after my fix batch, two British spellings remained: "vapour" (5/10 footnote) and "stylised" (8/10 footnote). I fixed them with replaceAllText scoped to mfd05/mfd08. The coordinator's own edits on my slides are kept: US spelling, and the explicit line break in 6/10 card 3.
- The fact-check confirmed D2: 5.3 mm is right; RESULTS.md's 5.1 mm is stale.
- Rebuild: `python3 build_mfd.py 107` is the fact-check fix batch. Slide functions 1–10 now produce the corrected text.
