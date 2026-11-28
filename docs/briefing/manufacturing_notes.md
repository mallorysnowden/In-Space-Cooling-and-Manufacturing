# Manufacturing deep dive: notes (mfd01–mfd10)

Explains summary slides `mfg1_slide` (trades matrix), `mfg2_slide` (finished/raw index), `mfg3_slide` (two-line factory).
Deck `1nibaX3I7w1RdAZ_BixK_WRsc4irRvVHx6Z6-hy8AKVo`; slides `mfd01_slide` … `mfd10_slide`, ordered right after `tpl_mfg`
(indexes 17–26 at the two-alloy update; the template slides tpl_space/tpl_mfg were no longer in the deck then, removed by someone else).
All 10 render-checked from PDF exports after the last fixes.
Sources: `/home/claude/in-space-cooling-and-manufacturing` (work/integration @ 8ea460d, "6061-T6 + L80 factory baseline"), mainly `factory_tea/`.
Builder: `build_mfd.py` (`python3 build_mfd.py N` writes `mfdNN_k.json`; 101–112 are fix batches; 108 = two-alloy update, 109 = its render-check fixes; 110 = plain-language pass, 111 = its render-check fixes, 112 = NOAK/FOAK restored).
Re-derived numbers: `derive_mfd.py` → `derived_mfd.json`. It imports factory_tea read-only and writes nothing to the repo.
Neither git repo was modified (`git status` is clean).

## Outline (finalised before building)

1. Scope and method. 2. Trade 1: common vs unique. 3. Trade 2 plus wall sizing (material and wall merged on one slide).
4. Trade 3: extrusion make vs buy. 5. Trade 4: NH3 vs CO2. 6. Trades 5–6 (field): factory vs field and orbital welding.
7. Trade 6 (factory): technique per step. 8. Cost build-up, pooling, FOAK. 9. Assumptions register and sensitivity.
10. How the factory numbers reach each app TEA, and how much to trust them.

## Per slide

### 1/10 SCOPE AND METHOD: "One bottom-up model costs all five products; the index is factory cost ÷ raw metal"
- Each product is modelled as one unit, taken from its TEA: ice bank 80×1.9 mm 6061-T6 12 m with 25 m² fins; well string 3 km L80 136×6 mm; permafrost 12+3 m 80×3 mm 6061-T6;
  glacier 1 km of 80×3.5 mm 6061-T6 (84 segments); space 19.05×1.25 mm 6061-T6 tube with a 0.3 mm fin.
- Raw vs factory cost per unit: $148/$262, $100k/$206k, $179/$373 pooled ($529 alone), $12.1k/$19.5k, $19/$370.
- Index = factory-gate cost ÷ (metal at US prices + factory-charged NH3). Price level = cost × 1.25. Freight, installation, field joints and field charging are outside the index.
- Basis: Al $5.3/kg (incl. Midwest premium), HRC $1.52/kg, OCTG $3.03/kg, 6,000 h/yr, OEE 0.75, $48/h, 10% real over 12 yr.
- Sources: products.py, prices.py, factory.py; index_summary.csv, index_breakdown.csv, pooling.csv.
- NH3 column = charge as costed (each TEA's own figure; ice bank liquid only). See discrepancy D5.

### 2/10 COMMON VS UNIQUE (TRADE 1): "Three products share one 80 mm aluminum tube; wells and space stay unique"
- The shared platform is the 80 mm Al family (ice bank, permafrost, glacier): one die, one alloy, friction-welded caps, wound fins, and one charge and He-test design.
- Wells are unique: L80 136 mm steel, plug and header, stainless reflux rings, aerogel, 249 field TIG welds.
- Space is unique: 19.05 mm die (same 6061-T6 alloy), 0.3 mm laser-welded fin, flight QA in a cleanroom cell.
- Alloy row: "6061-T6 for 4 of 5; one 80 mm die for 3". Footnote: two factory alloys, 6061-T6 for every aluminum product, L80 for wells.
- Pay-off: permafrost rides on the ice-bank stations (3.0× alone → 2.1× pooled).
- Sources: RESULTS.md A1, trade1_commonality.csv, pooling.csv.

### 3/10 MATERIAL: 6061 VS L80 (TRADE 2): "6061 wins four of five on weight, toughness and cost; L80 wins wells on collapse"
- Rebuilt at the two-alloy update as a 4-column table (Application | Pick | Why it wins | 6061 vs L80), 10pt, Pick column shaded and bold. Quantitative cells always read 6061 first.
- Cold storage 6061: $10.4 vs $12.8/m delivered (−19%); 1.24 vs 3.85 kg/m; 167 vs 45 W/m·K. L80 figures are trade-2's notional L80 rows at 80/19 mm (2.0, 3.0, 2.4, 0.5 mm walls); L80 passes the ice-bank screens but loses on cost and mass, and fails low-T toughness (permafrost, glacier) and mass (space).
- Wells L80: collapse under the 29 MPa annulus. L80 6.0 mm, $62/m, 19.2 kg/m; 6061 fusion hits the 27.2 mm (0.2×OD) cap, fails the >15% OD screen, $208/m, 25.1 kg/m.
- Permafrost 6061: $19.8 vs $28.7/m (−31%); 1.96 vs 5.7 kg/m; freight $3.9 vs $11.4/m.
- Glacier 6061: $41 vs $60/m delivered (−31%); at the gate 6061 is dearer ($18 vs $14/m) but freight at $10/kg is $23 vs $46/m (2.3 vs 4.6 kg/m).
- In-space 6061: $190 vs $229/m at $1,000/kg; 0.19 vs 0.23 kg/m even with a 0.5 mm steel wall.
- Footnote: trade2 source and basis, plus the coordinator's text naming the other screened alloys (A333 Gr 6 +23–46%, 304L >2×, J55 +22%, duplex 2205 ~3×) and that 80/19 mm L80 is notional.
- Sources: trade2_materials.csv, materials.py, mechanics.py, trades.py.

### 4/10 EXTRUSION MAKE VS BUY (TRADE 3): "Buy extruded tube: toll at $2.48/kg beats an $18M press below ~4,200 t/yr"
- Toll = CRU conversion $0.90–0.95/lb plus ~$0.20/lb 2026 billet upcharge = $2.48/kg above metal.
- In-house line (assumed): $18M for 8 kt/yr (anchors $12–30M). Cost above metal: $4.40/kg at 2 kt/yr, $2.58 at 4 kt/yr, $1.68 at 8 kt/yr. Break-even is 4,239 t/yr.
- 6061 carries a +$0.30/kg extrusion premium (AL_EXT_PREMIUM, slower press speed) on both the toll and in-house curves, so make-vs-buy is unchanged.
- Tonnage: near-term 389 t/yr, base 3,383 t/yr (buy), high 8,558 t/yr (in-house $2.46 vs $2.48/kg, saves only $0.14M/yr).
- This is a second-order lever, ≤ 5% of ice-bank unit cost. Own the dies, dual-source, and revisit above ~5 kt/yr.
- Sources: trade3_extrusion_curve.csv, trade3_extrusion_pooled.csv, extrusion.py.

### 5/10 AMMONIA VS CO2 (TRADE 4): "NH3 in all five: CO2 thickens walls or cannot condense; glacier is the open case"
- CO2 design pressure is 6.6/5.0/7.2 MPa vs 2.6/2.0/1.2 MPa for NH3 (ice bank/permafrost/glacier). The 6061 wall goes 1.9→4.55, 3.0→3.5 and 3.5→5.0 mm.
- Wells: CO2 cannot condense above 31 °C. Space: CO2 is supercritical at radiator temperatures. So both are NH3 only.
- Glacier: CO2 is inert if a unit breaks in the ice (permit), but needs 392 kg vs 40 kg per unit.
- PSM/RMP threshold is 10,000 lb (4.5 t) per process. An ice-bank site holds 6.4 t (icebank_tea, liquid only) or ~12.1 t with vapor (0.56 kg × 21,518 units), so it is over the threshold either way if the units count as one process.
- The charge-limited design pressure (1.5 vs 2.6 MPa) would cut the 6061 wall from 1.9 mm to the 1.5 mm floor. This is a lever, not a recommendation.
- Peng–Robinson NH₃ liquid density reads ~10–15% low, so the trade-4 fills (and the ~12.1 t/site) read low. This is in the footnote.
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
- At 64,554 units/yr every station is 14–60% busy, so the model buys 7 of 8 steps from job shops (1.77× vs 1.85× with all stations owned). Unchanged by the alloy switch: 10.5 min, 96% yield, 14–60% busy..
- Sources: trade6_techniques.csv, products.py, factory.py. Station utilisation is re-derived (derive step in this session).

### 8/10 FACTORY COST BUILD-UP: "Bought semis set the index; 2.5× is conservative for pooled aluminum lines"
- Index stacks (raw / semis / factory): ice bank 1 + 0.49 + 0.28 = 1.77; wells 1 + 0.92 + 0.14 = 2.06; permafrost alone 1 + 0.52 + 1.44 = 2.96 (pooled 2.08); glacier 1 + 0.52 + 0.09 = 1.62.
- Al semis add 0.49–0.52× ($2.78/kg toll incl. the +$0.30 6061 premium, on $5.3/kg). For wells, OCTG over HRC adds 0.92×. Our own factory adds 0.09–0.28× at scale (pooled permafrost 0.57×; alone 1.44×).
- Price level: 2.22×, 2.57×, 2.60× (permafrost pooled), 2.02×.
- FOAK (cycle ×3, crew ×3, scrap cubed, capex ×0.4, plus NRE): ice bank 4.1×, wells 4.7×, glacier 6.6×, permafrost 19× at 100/yr alone.
- Space $370/tube: raw $19, consumables $138 (coating $96), capital $119, labor $41. Flight premium is $169 over $201 industrial.
- Sources: index_summary.csv, index_breakdown.csv, pooling.csv, results.json, factory.py. The pooled permafrost split is re-derived with factory.scenario.

### 9/10 ASSUMPTIONS AND SENSITIVITY: "Metal price swings ice-bank cost −26%/+11%; no other input moves it more than 6%"
- Register (base, low/high, source): Al $5.3 ($2.85/$6.36); toll $0.93/lb ($0.65/$1.20, CRU); fin-strip adder $1.10/lb ($0.70/$1.60, assumption);
  HRC $1.52 and OCTG $3.03 (OCTG $2.2/$4.0); station capex ×0.5/×2; labour $48/h ($35–65) and overhead 5% (2–10%); crew $0.9M/yr per line; flight QA $169 ($100/$600).
- Ice-bank $/unit tornado (re-derived from factory.evaluate): base $262: Al $194–292, fin strip $251–277, toll $252–273, station capex $256–275, no job shops $262–274, volume $258–269. Labor $261–265, overhead $259–268, OEE none.
- Headline wording changed from "no factory input moves it more than 5%" to "no other input moves it more than 6%": fin strip is now +5.4% and is a bought input.
- The +$0.30/kg 6061 extrusion premium is fixed, not swept (footnote).
- Glacier: Al $14.0k–22.0k vs $19.5k; the 20/yr pilot volume gives $26.0k. Space: station capex $315–480 per tube.
- The index moves the opposite way to metal price (2.43× at the world Al price), so TEAs should carry conversion in $.
- Sources: prices.py, factory.py, sensitivity.csv; S&P Global, CRU, GMK Center, BLS.

### 10/10 INTO THE APP TEAS, AND TRUST: "Factory numbers move the app TEAs by single digits, except glacier (−26%)"
- What changes in each TEA (two lines vs today at 2.5×):
  - Ice bank: 2.25× on 6061 at 1.9 mm, design re-optimised. $159 vs $170/MWh.
  - Wells: 2.95× on string, internals and guide only. $110 vs $107/MWh. Caveat: one Al line (scenario B) needs a threaded string, $130/MWh.
- One vs two lines now differs only in wells: an all-6061 line gives the same aluminum-product costs (±0.5%). Footnote names 6063 once, as the wall basis of today's TEAs at 2.5×.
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
- **D2, glacier fusion wall.** welding.py and RESULTS (trade 6) say "3.5 vs 5.1 mm fusion". mechanics.wall_for_collapse gives 5.3 mm for 6061 fusion. I used 5.3 mm (re-derived). Still true at 8ea460d (re-checked: fsw 3.5 mm, fusion 5.3 mm at 9.0 MPa).
- **D3, CO2 ice-bank design pressure.** RESULTS/FLUID_VERDICT text says "~8 MPa design pressure"; trade4_fluids.csv gives 6.55 MPa (6061 wall 4.55 vs 1.87 mm = 2.4× at 8ea460d). I used the CSV. Glacier text says CO2 "wall rises ~2x"; the CSV gives 3.5 → 5.0 mm (+43%).
- **D4, space burst wall.** final_manufacturing.md says "burst needs only 0.95 mm"; RESULTS.md and the code give 0.85 mm. I used 0.85.
- **D5, NH3 charge basis.** products.py costs ice bank 0.297 kg (icebank_tea, liquid only), permafrost 0.4 kg, glacier 50 kg and space 0.103 kg. trade4 fill gives 0.54, 0.58, 40 and 0.07 kg. Wells: trade4 402 kg vs geowell ~770 kg (slides use 770). Both bases are now labelled on the slides. At 8ea460d the trade-4 ice-bank fill is 0.56 kg (6061 wall), so the site total is ~12.1 t.
- **D6 (resolved at 8ea460d), ice-bank alloy in the index.** The model now costs every Al product on 6061-T6; caveat removed from the slides. Was: mfg1 shows 6061-T6 for cold storage and permafrost (the recommendation and two-line case). The index on mfg2 (1.7×, 2.0×) is computed on the TEAs' 6063-T6 (A1 table, products.py). On 6061 the ice-bank cost index is 1.80× (price 2.25×), higher as a ratio but cheaper in $ ($266 vs $291 per unit). Footnoted on 2/10.
- **D7 (moot at 8ea460d), ice-bank trade-2 cheapest alloy.** Two factory alloys by decision; slide 3 no longer shows the screen rule. Was: The screen picks 6005A-T61 as cheapest delivered ($10.21 vs $10.39/m for 6061). The recommendation is 6061-T6 for commonality with glacier. Minor.
- **D8, job shops.** The base index has 7 of 8 ice-bank steps bought from job shops at 60% utilisation (all stations are 14–60% busy). The summary does not mention this. All-owned stations give 1.85× (vs 1.77×), and permafrost alone 10.8× (vs 2.96×) (re-derived at 8ea460d). Flagged on 7/10 and 10/10.
- **D9 (in-space, owner note).** space_tea/RESULTS.md quotes "factory_tea $378 at a 1.40 mm wall" for low spin. No such number is in factory_tea outputs (the only 378.74 is the permafrost two-line factory cost). Logged in xchange.md.
- (Pre-8ea460d check) No conflict found with mfg2/mfg3 headline numbers: 1.6–2.1×, 1.9–2.6×, 3.8–6.5×, 2.9→2.0, 2.1→1.7, $2.48/kg, 4,200 vs 3,600 t/yr, $369, and the mfg3 table values all match the outputs.

## Unfinished / caveats
- Slide 6 card 3 breaks the line as "Permafrost: / 0–2 joints." This is acceptable but not ideal.
- The template's footnote boxes are bottom-aligned at 9pt. Three-line footnotes fit; none overflow in the renders.

## Fact-check round (review/factcheck.md, applied by 12:27 UTC)

(Historical: the 6063 items below were superseded by the two-alloy update at the end of this file.)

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

## Two-alloy update (factory_tea @ 8ea460d; coordinator request on Mallory's behalf)

Request: two factory alloys, 6061-T6 for every aluminum product (now including in-space) and L80 for wells. Every number re-checked against 8ea460d outputs; derive_mfd.py re-run.

- **1/10:** tubes 80×1.9 / 80×3 / 80×3.5 / 19.05×1.25 mm 6061-T6; raw/factory $148/$262, $179/$373* (*pooled; $529 alone), glacier $19.5k, space $370.
- **2/10:** alloy row "6061-T6 for 4 of 5; one 80 mm die for 3"; band 3.0× → 2.1× pooled; footnote states the two-alloy rule.
- **3/10:** rebuilt as the 6061-vs-L80 table (kicker, headline, columns, styling and footnote as specified). Wells cell reordered so 6061 comes first, matching the column header.
- **4/10:** base marker 3,383 t/yr; tonnage 389 / 3,383 / 8,558; "6061 adds $0.30/kg either way"; in-house at high volume $2.46 vs $2.48/kg (saves $0.14M/yr). Break-even 4,239 t/yr and the curve are unchanged.
- **5/10:** ice-bank NH₃ 2.6 MPa · 1.9 mm · 0.56 kg; CO₂ 6.6 MPa · 4.55 mm · 6.9 kg; permafrost CO₂ 3.5 mm · 6.7 kg; PSM card ~12.1 t; lever card on the 6061 wall; footnote "(6061 walls)".
- **6/10:** "6061 joint" row label. **7/10:** "Tension-wound Al fin strip" (no alloy named).
- **8/10:** bars 1.77 / 2.06 / 2.96 / 2.08 / 1.62; take box ($2.78/kg toll incl. 6061 premium); price 2.22/2.57/2.60/2.02; FOAK 4.1/4.7/6.6/19; space $370 (premium $169 over $201). Headline unchanged.
- **9/10:** headline "−26%/+11% … more than 6%"; tornado re-derived (base $262); footnote notes the fixed 6061 premium.
- **10/10:** wells caveat "One Al line: threaded string, $130/MWh"; footnote: one all-6061 line gives the same Al-product costs (±0.5%), so one vs two lines differs only in wells; 6063 named once as today's TEA wall basis.
- **Removed from slide bodies:** 6063, 6005A, A333, J55, 304L, duplex. PDF text scan of pages 18–27 finds them only in the two allowed places (3/10 footnote; 10/10 footnote "6063").
- **Decision:** the 6/10 glacier fusion wall stays at 5.3 mm (D2, still the model's value) even though trade6_field_joints.csv says 5.1 mm. I briefly set it to 5.1 during the render check, then restored 5.3.
- **Decision:** the 5/10 wells fill stays at geowell's ~770 kg (D5 labeling), not trade-4's 402 kg.
- **Not mine:** tpl_space and tpl_mfg were no longer in the deck at this update. My batches never delete slides.

## Plain-language pass (PLAIN_LANGUAGE.md, 28 Nov; factory_tea @ 1ebbfe0)

Request (coordinator, for Mallory): fewer abbreviations and less jargon on every slide body, table, chart label and footnote; company load names become power levels. The 1ebbfe0 bridge re-run changes only the 500 kW (ex-Starmind) row of scenario_headlines.csv; the 1 MW numbers ($4,154 / $4,159 per kW) are unchanged and no 500 kW figure appears on my slides.

Headline changes (others unchanged):
- 4/10: "Buy extruded tube: contract extrusion at $2.48/kg beats an $18M press below ~4,200 t/yr".
- 6/10: "Field joining, not the factory, limits the glacier: 83 orbital friction-stir welds per unit".
- 8/10: "Bought tube and strip set the index; 2.5× is conservative for pooled aluminum lines".
- 10/10: "Factory numbers move each app's cost by single digits, except glacier (−26%)"; kicker "INTO THE APP COST MODELS, AND TRUST".

Term mapping used on mfd01–mfd10:
- semis → bought tube and strip (8/10 headline, legend, text under chart; 1/10 card).
- NRE → one-time engineering; SG&A → overhead. (NOAK/FOAK were briefly replaced, then restored on Mallory's instruction "Don't remove NOAK, FOAK"; see below.)
- TEA → app model / cost model (file names such as icebank_tea, space_tea kept in footnotes as source paths).
- OCTG → oil-well pipe (1/10) then well pipe; HRC → steel coil / hot-rolled coil.
- toll → contract (toll) extrusion on first use (4/10 note), then contract extrusion / extrusion fee.
- FSW → friction stir / friction-stir welds; HAZ → heat-affected zone; UTS → "% of tube" (joint strength as a share of tube strength); fit-up → joint gap.
- Psat → vapor pressure; NCG → trapped gas (7/10); OEE → uptime; OD → diameter; QA → quality checks / flight checks; B31.3-style → ASME piping code; PSM/RMP → OSHA/EPA ammonia rules (1910.119, 40 CFR 68); ex-drilling → excludes drilling.
- He, DI, IR, SS spelled out (helium, deionized, infrared, stainless). "TIG" kept (Mallory's term), spelled out once in the 6/10 footnote. "design P" → pressure. "capex" → cost / capital.
- "Stampede 1 MW" → "1 MW" (10/10 footnote). No Suncatcher/Starmind/Stampede left on my slides.

Kept on purpose: CNC, LME (a source name in the 9/10 source column, no room to spell out), NIST, ASME/OSHA/EPA, file and code names in footnotes (incl. FOAK_MODS/FOAK_NRE identifiers in the 8/10 footnote).
Layout: no font was shrunk. Cards and tables that were already 9–9.5 pt before (7/10 and 9/10 tables, 10/10 cards, 8/10 text under the chart, chart labels) stay at those sizes. Words were trimmed where text overflowed: the 8/10 text under the chart ("well pipe adds 0.92×") and the 5/10 and 6/10 footnotes. 8/10 legend spacing was widened for "Bought tube and strip". NBSPs were added to stop bad breaks in the 5/10 footnote and card and in 10/10 card 3.
Render check: all 10 pages (18–27) after batch 110; pages 22 and 25 again after the 111 fixes. Every table still fits above its footnote. A PDF scan of pages 18–27 finds none of the listed abbreviations except the code identifiers in the 8/10 footnote and the allowed "contract (toll)" first use.

## NOAK/FOAK restored (Mallory: "Don't remove NOAK, FOAK"; PLAIN_LANGUAGE.md now says keep them)

Batch 112 (`fix_k`) puts back every NOAK/FOAK that batch 110 replaced; the rest of the plain-language pass stays:
- 1/10 card 3 title: "Price and plant basis (NOAK)".
- 6/10 table header: "Laser (wells NOAK)".
- 8/10 chart title: "NOAK factory cost in multiples of raw material"; footnote "FOAK is a stylized pilot line, not a learning-curve fit."
- 9/10 table header: "Input (all NOAK)".
- 10/10 card 2: "… NOAK index moves ±0.1; FOAK and space far more." (its other plain-language edits kept).
Kept as normal English because it was worded that way before the pass: 8/10 card title "First of a kind (pilot line)" and "at scale" in the 8/10 text under the chart.
Render-checked pages 18, 23, 25, 26, 27; no overflow. The PDF text of pages 18–27 has 8 NOAK/FOAK hits (the 6 restored spots, the 2 in 10/10 card 2 counted separately, plus the FOAK_MODS/FOAK_NRE code names).
