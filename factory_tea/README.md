# factory_tea: thermosiphon manufacturing across the five Project Siphon applications

Process trade studies and a bottom-up factory cost model for the one-factory, common-platform claim in Project Siphon. They cover seasonal cold storage (`icebank_tea`), geothermal heating from idle wells (`geowell_tea`), permafrost stabilization (`permafrost_tea`), glacier stabilization (deck slides 23–25) and in-space cooling (`space_tea`, from the IN-SPACE worker's `space_product_spec.json` v1.0). The cost model derives the NOAK finished-to-raw cost index that every thermosyphon-moonshot TEA assumes (2.5×, range 2–3.5×; FOAK 3.5×).

```bash
cd factory_tea
python -m pytest                              # 31 tests, each module checks a number by hand
PYTHONPATH=src python -m factory_tea.run      # writes outputs/*.csv, *.json, *.png and RESULTS.md
PYTHONPATH=src python -m factory_tea.app_bridges   # one line vs two lines, carried into each app TEA (~2 min)
```

`app_bridges` imports `icebank_tea`, `geowell_tea` and `permafrost_tea` read-only (from `MOONSHOT_DIR`, the merged
repo root, or the default checkout) and writes only to `factory_tea/outputs/scenario_*` and RESULTS.md section C.

Python 3.11+, numpy and scipy; matplotlib is optional (charts). Start with **`RESULTS.md`**, then read **`MODEL_LIMITATIONS.md`**.

## Headline results

| | Ice bank | Wells | Permafrost | Glacier | In-space |
|---|---|---|---|---|---|
| NOAK index, factory cost (pooled "one factory") | **1.8×** | **2.1×** | **2.1×** (3.0× alone) | **1.6×** | $370/tube (raw is only $19) |
| Price-level index (+25% SG&A and margin) | 2.2× | 2.6× | 2.6× | 2.0× | $462/tube |
| FOAK index incl. tooling/qualification NRE | 4.1× | 4.7× | 19× at 100 units/yr | 6.6× | ~$3,200/tube |
| Tube material | 6061-T6 | **L80 steel** | 6061-T6 | 6061-T6 | 6061-T6 |
| Fluid | NH3 (CO2 fallback) | NH3 only | NH3 (CO2 option) | NH3 (CO2 option) | NH3 only |
| Field joints per unit | 0 | 249 | 0–2 | **83** | 0 |

1. **The repo's 2.5× is conservative for aluminum products and about right for steel.** Bottom-up NOAK factory cost is 1.6–2.1× raw for the aluminum lines (pooled, all 6061-T6) and 2.1× for the steel well string. Adding 25% SG&A and margin gives 2.0–2.6× at price level. `permafrost_tea` applies 2.5×, adds $12/m of bought-in coating, then adds a 25% margin, about 1.6× this model's price-level hardware cost. That's conservative: it understates the platform's advantage over the incumbent. `icebank_tea` applies 2.5× with no margin, which is slightly conservative as a price (2.2× here).
2. **The index is not invariant to metal price.** Most conversion cost is fixed dollars, so the same ice-bank unit reads 2.4× at the world aluminum price ($2.85/kg) and 1.8× at the US tariff price. TEAs should carry conversion as $/kg or $/unit, not only as a multiplier.
3. **Wells stay steel, and deck slide 31 should change.** In a 3 km water-filled annulus, collapse sets the wall. L80 needs 6 mm (reproducing geowell). 6061-T6 aluminum needs 11 mm with no weld softening, and 22–27 mm at welded joints. That costs 3× more per meter, shrinks the bore, and makes the string anodic to the steel casing in brine.
4. **The common platform is the 80 mm aluminum family plus a shared NH3 charging, test and orbital-weld kit.** Ice bank, permafrost and glacier share one alloy (6061-T6), one die set and most stations; the space tube uses the same alloy (6061-T6 since 2026-11-28; 6063-T6 is the fallback). Wells share only charging know-how and the orbital weld station concept. In-space shares the alloy and extrusion supply, but needs its own cleanroom cell.
5. **Pooling matters for the small lines, not the ice bank.** Permafrost alone costs 3.0× (5.4× at near-term volumes). Pooled with ice-bank stations it costs 2.1× (2.7×), and a glacier pilot drops from 2.2× to 1.8×. The ice bank has scale by itself.
6. **Buy extrusion first.** Toll extrusion costs $2.48/kg above metal (CRU conversion $0.90–0.95/lb plus the 2026 billet upcharge). One in-house 7–8 inch line breaks even at ~4,200 t/yr of tube. The base mix (3 ice-bank sites a year, a glacier program, 50k space tubes) is ~3,400 t/yr. Own the dies and profiles, dual-source, and revisit above ~5 kt/yr.
7. **Glacier units need ~83 field joints each, not one** (slide 31). The full Thwaites program is ~1.6M orbital-FSW joints and ~210 station-seasons, i.e. ~22 field weld stations for 10 seasons. Field joining, not the factory, is the glacier bottleneck.
8. **Two lines (aluminium + steel) beat one all-aluminium line, because of the wells** (RESULTS.md section C).
   Both set-ups use 6061-T6 for every aluminium product (decision 2026-11-28), so they differ only in the well string
   and the second line's crew. An all-Al string fails collapse in geowell Case B with fusion-welded joints, and a
   threaded Al string is ~18% dearer at NOAK ($129.6 vs $110.1/MWh). The steel line costs only its ~$0.9M/yr crew
   (capex is ~$38M either way). Against the repo's 2.5x with today's 6063 walls, 6061-T6 cuts glacier installed cost
   26% ($60.5k vs $81.6k per 1 km unit; Thwaites $1.15B vs $1.55B ex-drilling), ice-bank cooling 6% ($159 vs
   $170/MWh) and permafrost 3%; space moves +0.1%. The steel line should buy plain-end OCTG and, until ~200 wells/yr,
   its finishing too. Geowell Case B rises 3% ($110 vs $107/MWh at NOAK): a bought OCTG string alone is 2.0x HRC, so
   2.5x is not conservative for steel.

## Ready-to-paste section for the thermosyphon-moonshot README

> ## factory_tea: one thermosiphon factory for five applications
>
> A self-contained application in [`factory_tea/`](factory_tea/) (own `pyproject.toml` and tests). It holds six process trade studies across the five Project Siphon applications: common vs unique, alloy selection, extrusion make vs buy, NH3 vs CO2, factory vs field, and the technique for each step, with field welding limited to orbital TIG, orbital friction stir and orbital laser. It also holds a bottom-up factory cost model that derives the NOAK finished/raw index the other TEAs assume. Start with [`factory_tea/RESULTS.md`](factory_tea/RESULTS.md).
>
> ```bash
> cd factory_tea && pip install -e .[test] && python -m pytest
> python -m factory_tea.run
> ```

## Method

- **Units and volumes** are taken from the moonshot TEAs where they exist (see `products.py`): the ice-bank unit and 21,518 units per 100 MW site from `icebank_tea`; the Case B string (L80 136 × 6 mm × 3 km, 57.7 t, ~770 kg NH3) from `geowell_tea`; the thermopile unit from `permafrost_tea`, with ~930 units/yr from the platform toml; glacier units from deck slides 23–25; the space element from `space_product_spec.json` v1.0.
- **Fluids:** Peng–Robinson EOS (within 1.5% of NIST saturation pressures for NH3 and CO2). Design pressure is either "code" (saturation at the hottest exposure) or "charge-limited" (sealed-tube pressure at the minimum fill).
- **Walls:** internal pressure uses a B31.3-style welded allowable. External collapse uses geowell_tea's formula, generalized to any alloy's E, ν and yield, with weld/HAZ yield at field-welded joints. Flight tubes use burst ≥ 2.5 × MDP at the welded cap zone.
- **Factory:** each line is a list of steps with machine minutes, operators, consumables, energy and yield. Stations are discrete (capex at a 10%/12-year capital charge, 4% maintenance, floor space), and each step can be outsourced to a job shop (60% utilization, 25% markup, $25k/yr set-up per step) if that is cheaper. Semi-finished conversion uses market adders: toll extrusion, fin strip, and OCTG over HRC. FOAK multiplies cycle by 3, operators by 3 and scrap, cuts capex to 40% (manual fixtures), and adds NRE.

## Sources

- thermosyphon-moonshot `b7a3baa`: `icebank_tea/costs.py`, `permafrost_tea/model.py`, `geowell_tea/configs/assumptions.yaml` and `outputs/case_b_nd`, `inputs/thermosyphon_platform.toml`, `inputs/conventions.toml`.
- Extrusion conversion fees "held flat at $0.90-0.95/lb": [CRU, NA extrusions (2025)](https://www.crugroup.com/globalassets/campaigns/north-america-aluminum/na-extrusions-mach-2025-1.pdf). Billet upcharge ~$0.20/lb for 2026: [CRU Aluminum Market Update](https://www.aluminummarketupdate.crugroup.com/final-thoughts/mating-season-is-upon-u-s-and-negotiations-could-be-difficult/). Midwest premium $1.097/lb (10 Sep 2026): [S&P Global](https://www.spglobal.com/energy/en/news-research/latest-news/metals/091126-us-tariff-cut-on-canadian-aluminum-wont-lower-midwest-premium-by-much-alcoa).
- Press-line capex: [Hydro Cressona, $53.5M, 5,900 t (2026)](https://www.alcircle.com/news/hydro-invests-53-5m-in-5-900mt-aluminum-extrusion-press-in-pennsylvania-121737); [Taber, $60–70M](https://www.alcircle.com/news/taber-extrusions-launches-north-americas-largest-aluminum-press-in-70m-expansion-121203); [Vimetco, ~€10M 7-inch line](https://www.alcircle.com/news/vimetco-extrusion-to-expand-aluminium-profiles-extrusion-line-with-eur-10-million-investments-63714); [Sichuan Zhongde, CNY 20M 4,500 t press, +20,000 t/yr](https://news.metal.com/en/newscontent/104024037-sichuan-zhongde-and-guangya-holdings-expand-aluminum-production-with-new-extrusion-presses). US all-in extruded price $2.50–6.00/lb and die costs: [DFW Machine (2026)](https://dfwmachine.com/2026/03/aluminum-extrusion-guide/).
- Orbital FSW on steel pipe (2 mm/s, 45–50 kN, pcBN tool, exit hole unresolved): [Sci. Rep. 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10314897/). FSW of 6061-T6: [Materials 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8538613/). Laser-hybrid girth welds (9 mm, one pass, 1.8 m/min): [TWI 2005](https://www.twi-global.com/technical-knowledge/published-papers/yb-fibre-laser-mag-hybrid-processing-for-welding-of-pipelines-july-2005). In-space laser welding: [AWS Welding Journal, Apr 2025](https://www.aws.org/magazines-and-media/welding-journal/wj-apr-25-feature-01-sowards-nasa/).
- Coil leak-test methods: [Cincinnati Test Systems](https://www.cincinnati-test.com/blog/five-ways-to-leak-test-refrigeration-condenser-coils). Saturation data: [NIST WebBook](https://webbook.nist.gov/chemistry/fluid/). Ammonia thresholds: [OSHA PSM 1910.119 App. A](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.119AppA) and [EPA RMP 40 CFR 68.130](https://www.ecfr.gov/current/title-40/chapter-I/subchapter-C/part-68/subpart-F/section-68.130) (10,000 lb anhydrous ammonia).
- Welded aluminum strengths: Aluminum Association, *Aluminum Design Manual* (welded Ftu/Fty minimums).
- Everything else (station capex, cycle times, crew sizes, yields, coating $/m²) is an **assumption**, flagged in `products.py`, `factory.py` and `MODEL_LIMITATIONS.md`.
