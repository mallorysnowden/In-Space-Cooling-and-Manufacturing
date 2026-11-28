## C. One aluminium line vs two lines (aluminium + steel)

**A** = moonshot baseline: each TEA's own materials at its assumed index of 2.5 (a price: what the developer pays). **B** = one all-aluminium line, as slide 31 implies: 6063-T6 everywhere, the well string in aluminium sized for collapse (27.2 mm wall with fusion-welded joints, 75 t per well). **C** = two lines, each application on its most suitable material: aluminium line (6061-T6 for the 80 mm family, 6063-T6 for the 19.05 mm space tube) and steel line (L80 well strings from bought plain-end seamless OCTG, finished in house). B and C come from the same bottom-up factory model, pooled per production line, plus a fixed crew of $0.9M/yr per line; indices are at price level (factory cost x 1.25 SG&A and margin), like the repo's 2.5. Base volumes. Only the factory-made items change in each application TEA (`factory_tea/src/factory_tea/app_bridges.py`, which imports the moonshot TEAs read-only).

| App | Material A / B / C | C line | Index A / B / C | Headline | A | B | C | C vs A | C vs B |
|---|---|---|---|---|---|---|---|---|---|
| Cold storage | 6063-T6, 2.4 mm / 6063-T6, 2.4 mm / 6061-T6, 1.9 mm | Al | 2.50 / 2.16 / 2.25 | 100 MW ND, ice only, $/MWh (chillers 259) | 170 | 163 | 159 | -6% | -2% |
| Wells | L80 steel, 6 mm / 6063/6061-T6, 27.2 mm welded / L80 steel, 6 mm | steel | 2.50 / 1.95 (on Al) / 2.95 | Case B NOAK, $/MWh (propane 76) | 107 | infeasible (threaded 11 mm Al: 129) | 110 | +3% | -14% vs threaded |
| Wells | L80 steel, 6 mm / 6063/6061-T6, 27.2 mm welded / L80 steel, 6 mm | steel | 2.50 / 1.95 (on Al) / 2.95 | Case B all 4 levers, $/MWh (propane 76) | 69 | infeasible (threaded 11 mm Al: 84) | 71 | +3% | -15% vs threaded |
| Permafrost | 6063-T6, 3.0 mm / 6063-T6, 3.0 mm / 6061-T6, 3.0 mm | Al | 2.50 (+$12/m coat, +25%) / 2.56 / 2.65 | case A foundations: installed $/unit (30-yr NPV / BAU) | $11.0k (0.814) | $10.7k (0.794) | $10.8k (0.795) | -3% | +0% |
| Permafrost | 6063-T6, 3.0 mm / 6063-T6, 3.0 mm / 6061-T6, 3.0 mm | Al | 2.50 (+$12/m coat, +25%) / 2.56 / 2.65 | case C inclined (school): installed $/unit (30-yr NPV / BAU) | $13.5k (0.786) | $13.0k (0.774) | $13.0k (0.775) | -3% | +0% |
| Permafrost | 6063-T6, 3.0 mm / 6063-T6, 3.0 mm / 6061-T6, 3.0 mm | Al | 2.50 (+$12/m coat, +25%) / 2.56 / 2.65 | case D road, per unit: installed $/unit (30-yr NPV / BAU) | $16.1k (10.213) | $15.3k (9.724) | $15.3k (9.751) | -5% | +0% |
| Glacier | 6063-T6, 4.6 mm / 6063-T6, 4.6 mm / 6061-T6, 3.5 mm | Al | 2.50 / 1.94 / 2.05 | 1 km unit, ex-drilling | $81.6k | $72.8k | $60.5k | -26% | -17% |
| Glacier | 6063-T6, 4.6 mm / 6063-T6, 4.6 mm / 6061-T6, 3.5 mm | Al | 2.50 / 1.94 / 2.05 | per km2 (60 units) | $4.89M | $4.37M | $3.63M | -26% | -17% |
| Glacier | 6063-T6, 4.6 mm / 6063-T6, 4.6 mm / 6061-T6, 3.5 mm | Al | 2.50 / 1.94 / 2.05 | Thwaites (~19,000 units) | $1.55B | $1.38B | $1.15B | -26% | -17% |
| In-space | 6063-T6 1.25 mm (all) | Al (cleanroom cell) | tube $369 / $372 / $375 | Suncatcher 100 kW, installed $/kW, high spin (low spin) | 6,426 (7,182) | 6,429 (7,185) | 6,431 (7,187) | +0% | +0% |
| In-space | 6063-T6 1.25 mm (all) | Al (cleanroom cell) | tube $369 / $372 / $375 | Starmind 250 kW, installed $/kW, high spin (low spin) | 4,983 (5,709) | 4,986 (5,712) | 4,988 (5,714) | +0% | +0% |
| In-space | 6063-T6 1.25 mm (all) | Al (cleanroom cell) | tube $369 / $372 / $375 | Stampede 1 MW, installed $/kW, high spin (low spin) | 4,154 (4,858) | 4,157 (4,861) | 4,159 (4,863) | +0% | +0% |
| In-space | | | | our scope at 1 MW, $/kW (high spin) | 636 | 639 | 641 | +1% | +0% |

Basis notes: ice bank = icebank_tea case A, re-optimised on one simulation (C also uses the 6061-T6 welded allowable of 55 MPa, so the optimiser sees the 1.9 mm wall). Wells = geowell_tea Case B (Ku <= 4.4 guided return, full coverage); the index scales the string, internals and condensate guide only (surface condenser, safety system and coupling stay at 2.5). B re-runs the design search with aluminium string physics: with welded joints all 44 designs fail ("collapse: no wall <= 0.2*OD resists 286 bar external pressure"); a threaded 6061-T6 string with steel tool joints sizes at 11 mm (35 t, 114 mm bore) and is feasible but dearer. Permafrost = permafrost_tea cases A, C, D (platform NOAK capex / units; deck's $11.0k and $13.5k are cases A and C); B/C replace raw x 2.5 + $12/m coating with the factory cost-level index (coating included), then the same +25% margin. Glacier (no moonshot TEA) = hardware price + 83 orbital-FSW field joints x $150 + $10/kg deep-field freight + field NH3; excludes hot-water drilling, field crew and camp. In-space = space_tea (work/in-space @ d52cf5b, $500/kg launch) plus the scenario change in factory cost per tube x tubes per kW.

### Factory capex and fixed cost: one line vs two

| Volumes | Scenario | Line | Capex | of which press | Fixed cost/yr | of which line crew | Stations | Utilisation | Extrusion |
|---|---|---|---|---|---|---|---|---|---|
| base | B | aluminium | $64.7M | $26.8M | $13.76M | $0.90M | 18 | 53% | inhouse / toll (section beyond in-house press) |
| base | C | aluminium | $32.6M | $0.0M | $6.36M | $0.90M | 13 | 63% | toll |
| base | C | steel | $5.2M | $0.0M | $1.70M | $0.90M | 5 | 8% | n/a |
| base | C_wells_outsourced | aluminium | $32.6M | $0.0M | $6.36M | $0.90M | 13 | 63% | toll |
| base | C_wells_outsourced | steel | $0.0M | $0.0M | $0.25M | $0.25M | 0 | 0% | n/a |
| base | B_toll_extrusion | aluminium | $37.9M | $0.0M | $7.16M | $0.90M | 18 | 53% | toll / toll (section beyond in-house press) |
| near-term | B | aluminium | $12.5M | $0.0M | $2.90M | $0.90M | 11 | 7% | toll / toll (section beyond in-house press) |
| near-term | C | aluminium | $7.3M | $0.0M | $2.10M | $0.90M | 6 | 10% | toll |
| near-term | C | steel | $5.2M | $0.0M | $1.70M | $0.90M | 5 | 2% | n/a |
| near-term | C_wells_outsourced | aluminium | $7.3M | $0.0M | $2.10M | $0.90M | 6 | 10% | toll |
| near-term | C_wells_outsourced | steel | $0.0M | $0.0M | $0.25M | $0.25M | 0 | 0% | n/a |
| near-term | B_toll_extrusion | aluminium | $12.5M | $0.0M | $2.90M | $0.90M | 11 | 7% | toll / toll (section beyond in-house press) |

At base volumes two lines cost $37.9M and $8.06M/yr, against $37.9M and $7.16M/yr for one line on toll extrusion: the five well-cell stations are needed either way, so the second line adds only its crew. B's heavier 6063 walls lift the pooled tube to 4,308 t/yr, just past the ~4,200 t/yr break-even, so the model buys a $26.8M press that saves under 0.5% on product cost.

**Steel line: always buy plain-end OCTG; buy the finishing too until ~200 wells/yr.** Seamless L80 is bought from a mill in every case: 50 wells/yr is ~2.9 kt/yr of pipe, a rounding error for a seamless mill. The finishing stations then run at 8%, so an in-house steel line prices strings at 2.95x against 2.64x bought from an OCTG service yard (Case B NOAK $110 vs $108/MWh); the two meet at ~200 wells/yr. Until then the steel line is a supplier-quality team ($0.25M/yr) buying finished strings; the proprietary insulation and reflux internals could stay in house as a small cell (not costed separately).

**Verdict.** Two lines beat one: the steel line is what keeps the well string feasible (an all-aluminium string fails collapse; threaded aluminium is 17% dearer at NOAK) and it costs only its ~$0.9M/yr crew (capex is ~$38M either way), while moving the 80 mm family to 6061-T6 (which a single line could also do) cuts glacier installed cost 17% and ice-bank cooling 2%, and in-space is unchanged (<0.1%); buy the steel finishing until ~200 wells/yr.

