# factory_tea: model limitations

Read before quoting a number. This is a screening model. No vendor quotes were obtained.

## Factory cost model

- **Station data are assumptions.** Capex, cycle times, crewing, yields and floor areas are engineering judgments drawn from analogs (HVAC coil and heat-exchanger lines, OCTG finishing, heat-pipe manufacture), not quotes. The ice-bank index moves only about ±0.1 across the plausible ranges (see the sensitivity table), because semi-finished conversion and metal dominate. Space and the FOAK cases are far more sensitive.
- **Semi-finished prices dominate and come from market adders.** These are the toll extrusion conversion fee (CRU 2025, $0.90–0.95/lb), the 2026 billet upcharge (~$0.20/lb) and a fin-strip adder (~$1.10/lb, an assumption: no public adder for 1100/3003 fin stock was found).
- **The index excludes SG&A, margin, freight, installation, field joints and field charging.** Compare it with a TEA's hardware line only after checking which of these that TEA already adds. `permafrost_tea` adds a 25% margin, `icebank_tea` adds none, and `geowell_tea` prices insulation, test and charge separately.
- **The index is not invariant to metal price.** At world aluminum prices the same unit has a higher index (conversion is fixed dollars). Use the $/unit figures when changing metal prices.
- **Job shops** are modelled as 60% utilization, a 25% markup and a $25k/yr set-up per outsourced step. Real minimum-order charges, qualification and lead times for long (12 m) parts may be worse.
- **FOAK** is a stylized pilot line: cycle ×3, operators ×3, scrap cubed, capex ×0.4, two shifts. NRE (tooling, dies, fixtures, qualification, certification) is a single assumed sum per line, amortized over the first production volume. It is not a learning-curve fit.
- **Pooling** shares stations only within a station family (the 80 mm aluminum lines). It assumes fixtures handle the different lengths and fin sets without significant changeover time.
- **No working capital, inventory, warranty or depreciation of buildings beyond a 30-year capital charge.**

## One line vs two lines (scenarios.py, app_bridges.py)

- **The cost of a second line is one assumed term:** a fixed crew of $0.9M/yr per production line (line manager, quality/NDT lead, process and maintenance engineers, EHS, planner; ~7 FTE), on top of the 5% variable plant overhead, allocated to products by factory cost. A co-located steel bay sharing site services might need half of it. A bought-out line carries $0.25M/yr of supplier quality.
- **Scenario B's aluminium well string** is costed on the station set of the steel string with Al mass; field welds stay at geowell's $150/joint, which is optimistic for a 27 mm Al wall. The threaded variant assumes ~$500 per segment of shrink-fit steel tool joints (aluminium drill-pipe practice) and is a feasibility bound, not a design. The 136 mm heavy-wall Al tube is bought at the toll price because the 7–8 inch press assumed here cannot extrude it.
- **Only factory-made items change** in the app TEAs. In geowell the scenario index scales the string, internals and condensate guide; the surface condenser, safety system and coupling stay at 2.5. icebank_tea applies its index to the small steel rack too.
- **Glacier** has no moonshot hardware TEA: the per-unit figure is hardware + 83 joints × $150 + $10/kg freight + field NH3, ex hot-water drilling, field crew and camp, so it is a floor on installed cost.
- **Permafrost B/C** use the factory cost-level index on each case's raw material, so the single factory unit (12 m + 3 m, 6 m² fins) stands in for the case designs (pad loops, 18 m inclined, sloped road units).
- **In-space** takes space_tea's $/kW (work/in-space @ d52cf5b) and adds only the scenario change in factory cost per tube; it does not rerun space_tea.

## Trade studies

- **Allowables are approximate.** Welded aluminum allowables follow ASME B31.3-style rules with Aluminum Design Manual welded minimums. Steel allowables approximate B31.3 Table A-1. A code review (B31.3, ASME VIII, ISO 5149 / ASHRAE 15 for refrigerant-containing units, NASA-STD-5019/AFSPCMAN for flight pressure hardware) is needed before any design freeze.
- **Collapse** uses geowell_tea's screening formula (0.8 × min of yield and elastic collapse, SF 1.125), with the weld/HAZ yield governing at field-welded joints. A soft ring every 12 m may in reality be partly restrained by the parent tube, so welded-joint walls are conservative.
- **Glacier loads** are the ice overburden at 1 km (~9 MPa, borehole closure). Ice shear, the deck's "monkey", is not modelled and may govern the wall or the joint design.
- **Charge-limited design pressure** (ammonia ice bank: 1.5 vs 2.6 MPa) is a lever, not a recommendation. Codes may not accept it without relief devices or charge controls.
- **Peng–Robinson** liquid densities are ~10–15% low for NH3. They are used only to decide single- versus two-phase in a sealed tube, and to estimate charge mass.
- **Corrosion, toughness and extrudability ratings** are 1–5 judgments, not measurements.
- **Field-weld times and capex** are assumptions anchored to geowell (25 min per steel joint including PAUT), TWI laser-hybrid speeds and the Hereon orbital FSW trials. Orbital FSW of steel pipe is not field-ready. No orbital FSW or laser system has been qualified for Antarctic conditions.
- **Space:** the 0.3 mm fin sheet is costed as laser seam-welded to an extruded tube saddle, because friction stir is impractical below ~0.5–1 mm. Coating is ~$30/m² of radiating area per face, white silicate class, and AZ-93 in small lots costs more. Flight QA ($169/tube, range $100–600) is a bottom-up estimate of proof, He leak, CT, NCG and documentation, without program-specific requirements.
- **Volumes** for the space line are placeholders until space_tea publishes deployment volumes. The index changes little between 15k and 500k tubes per year.
