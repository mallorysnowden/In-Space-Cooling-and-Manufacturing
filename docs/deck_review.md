# Deck review: "Project Siphon - Backup for In-Space & Manufacturing"

Status as of 28 Nov 2026. Five slides were added to the Google Slides deck; the existing slides were not changed.

| New slide | Placed after | Kicker | Numbers from |
|---|---|---|---|
| 27 | 26 (BONUS · IN-SPACE THERMAL MANAGEMENT) | BONUS · IN-SPACE RADIATOR TRADE | `space_tea/outputs/trade_summary.csv`, `two_designs.csv`, `launch_sweep.csv`, `scenarios.csv` |
| 28 | 27 | BONUS · IN-SPACE DESIGN, TEA & VALIDATION | `space_tea/outputs/two_designs.csv`, `results/space_radiators{,_lowspin}/summary.md` |
| 34 | 33 (APPENDIX · MANUFACTURING & SCALE-UP) | APPENDIX · MANUFACTURING TRADES | `factory_tea/outputs/trade*_*.csv` |
| 35 | 34 | APPENDIX · MANUFACTURING COST | `factory_tea/outputs/index_summary.csv`, `pooling.csv`, `trade3_extrusion_*.csv` |
| 36 | 35 | APPENDIX · TWO-LINE FACTORY | `factory_tea/outputs/scenario_headlines.csv`, `scenario_lines.csv` |

Slide numbers above are after insertion. The original slides 26 and 31 are now 26 and 33.

### Decisions taken (28 Nov)

- **Reference loads (28 Nov):** 100 kW, 500 kW and 1 MW, labelled by power. 500 kW replaces Starmind AI1's 250 kW as the next-generation step; see the mapping table in the briefing deck (in-space deep dive 1/10).
- **100 kW anchor:** described as "consistent with early demo orbital data centers such as Suncatcher", not as Suncatcher's published size.
- **Spin design:** slides 27–28 show both a high-spin (4.9 rpm, 0.35 g at the evaporator) and a low-spin (2.1 rpm, ≤ 0.1 g) design to bound the problem. Low spin costs within ~1–4% of high spin in hardware but is ~20% heavier, so it loses at higher launch prices: 1.01–1.09× the best alternative at $500/kg vs 0.86–0.98× for high spin. With the 500 kW middle case, its business case is NPV −$53.9M, 27% chance NPV > 0 (high spin +$41.6M, 57%).
- **Factory alloys (decided 28 Nov):** 6061-T6 for every aluminum product, including the in-space tube (6063-T6 is the fallback if its integral-saddle extrusion or laser seam weld gives trouble), and L80 for wells. The model, slides 34–36 and the briefing deck all use this basis.
- **Two manufacturing lines:** slide 36 compares one all-aluminum 6061-T6 line with two lines (6061-T6 plus L80 steel for wells), each carried into its application TEA. Both use 6061-T6, so they differ only in the wells and the second line's crew:

| Application | One Al line | Two lines | Today's TEA (2.5×, own materials) |
|---|---|---|---|
| Cold storage, $/MWh | 159 | 159 | 170 |
| Wells (Case B NOAK), $/MWh | infeasible fusion-welded; threaded 11 mm Al 130 | 110 | 107 |
| Permafrost (case A), $/unit | 10.8k | 10.8k | 11.0k |
| Glacier, $/1 km unit (ex-drilling) | 60.4k | 60.5k | 81.6k |
| In-space, $/kW at $500/kg | 4,157 | 4,159 | 4,154 |

Factory capex is ~$38M either way; fixed cost is $8.1M/yr for two lines vs $7.2M for one. The key assumption is ~$0.9M/yr of crew per line. Buy plain-end L80 OCTG, and the finishing too, until ~200 wells/yr.
- The deck's $9.7k permafrost figure (heated-slab case B) was not reproduced; slide 36 uses permafrost_tea case A.

### Overnight review (28 Nov)

A 28-page briefing deck explains the assumptions and analyses behind the five new slides (see `docs/briefing/`). An independent fact-check led to wording fixes on new slides 27, 28, 35 and 36 in the backup deck; they are listed in `docs/briefing/README.md`. Open items are on the briefing deck's last page.

## Suggested corrections to existing slides (not applied; Mallory to decide)

### Slide 26 (in-space)

| Current text | Suggested | Why |
|---|---|---|
| "2–4 rpm gives 0.02–0.1 g at the hub for a ~70 m, 1 MW disk" | "gives 0.16–0.6 g at the rim of a ~70 m disk (0.02–0.1 g near the hub)" | ω²r at the 35 m rim is 0.16–0.63 g; 0.02–0.1 g holds only at r ≈ 4.5–5.6 m. The evaporator must sit outboard, where g is highest. |
| "~270× the pumping pressure of a wick, so 30 m tubes work" | "~100–500× a grooved heat-pipe wick; sealed 12 m tubes fit the fairing" | A loop-heat-pipe wick already gives ~23 kPa, so slide 26's disk is only 0.7–2.6× that, and the 12 m design tube (~14 kPa) is ~0.6×. Flooding, not head, sets the spin. 30 m tubes fit no fairing (Starship ≤ ~22 m extended). |
| "First test: finned thermosiphon on a turntable, 0.02–0.2 g. No TEA or market sizing yet." | "First tests: tilted-tube flooding rig, then turntable and parabolic flight. TEA: next slide." | On a ground turntable, Earth's 1 g acts across the tube, so the flooding limit can't be tested at the design point (~0.35 g axial). |

### Slide 31 (manufacturing appendix)

| Current text | Finding |
|---|---|
| "Extrude 6000-series aluminum tube" (all lines) | True for 4 of 5 lines. Wells are priced and sized as **L80 steel** in geowell_tea, and the trade supports steel: in a 3 km water-filled annulus, collapse needs ~6 mm of L80 vs ~11 mm of unwelded Al or ~22 mm with friction-stir joints; with fusion-welded joints no Al wall up to the model's 27 mm search cap passes. Aluminum would work for wells only with a gas-filled or pressure-balanced annulus. |
| "Wells: 114 mm tube" | geowell_tea Case B uses 136 mm OD in 7-inch casing (Case A 134 mm). |
| "glacier units >12 m get one field joint" | A ~1 km unit in 12 m segments has ~83 field joints, about 1.6M for Thwaites. Field welding, not the factory, is the glacier bottleneck. |
| "Space: 10–25 mm grooved tube; electron-beam or friction seals; friction-stir-welded radiator panels" | Design is a plain-bore 19.05 × 1.25 mm 6061-T6 tube (grooves not needed when spun), with a 0.3 mm 6061 fin laser seam-welded to it (too thin to friction-stir). |
| "Cost target: NOAK ≈ 2.5× raw material (range 2–3.5×)" | Bottom-up NOAK factory cost is 1.6–2.1× (2.0–2.6× with 25% SG&A and margin); FOAK with tooling is 4.1–6.6×. |

### Slide 32 (likely questions)

- "Is 9 t of ammonia a problem?": with vapor included, the inventory is ~11.6 t per 100 MW site (icebank_tea counts 6.4 t, liquid only). It is above the 10,000 lb OSHA PSM / EPA RMP threshold either way if the units count as one process.

## Findings for thermosyphon-moonshot (not changed there; read-only from this project)

1. **The index is used inconsistently.** Some TEAs treat it as a cost, some as a price. permafrost_tea stacks 2.5×, a $12/m coating and a 25% margin, about 1.6× this model's price-level hardware. icebank_tea is ~17% conservative.
2. **The index depends on metal price.** The same ice-bank unit is 2.3× at world aluminum prices, so TEAs should carry conversion cost in dollars as well as the ratio.
3. **The ice-bank wall could be thinner.** A sealed unit at minimum fill reaches ~1.5 MPa at 60 °C, vs the 2.6 MPa saturated basis in icebank_tea. Code acceptance is needed before using this.
4. **One alloy family.** 6061-T6 can be the single 80 mm alloy for cold storage, permafrost and glacier. It cuts the ice-bank wall from 2.5 to 1.9 mm.

## Open questions for Mallory

1. Should slides 26 and 31 be corrected as above, or should the new slides stand alone?
2. Should the moonshot TEAs switch to a cost-level index with explicit margin, and should permafrost_tea's margin stacking be removed?
3. Glacier field-weld logistics (~22 orbital friction-stir stations over 10 seasons): should CO₂ replace ammonia for the Antarctic permit?
4. Get a PSM/RMP determination on whether independent sealed ice-bank units count as one process?
5. Suncatcher-type clusters (tight formation, optical crosslinks) fit spinning worst, and Suncatcher is Alphabet's own program. How should this be framed for Google X?

Resolved 28 Nov: the 100 kW anchor wording, which spin design to show (both), and aluminum vs steel for wells (steel, on its own line).
