# Summary slides at three levels of detail; manufacturing flow slide (28 Nov 2026)

## Comparison deck
"Project Siphon - Summary Slides, 3 Levels of Detail (comparison)", Google Slides
1euu_7L78JSZx67Mz3gFGPUlwMrcpPQAlO1oLHaneZHE. It is a copy of the backup deck, trimmed to 17 slides, so the real presentation is untouched.

| Version | In-space | Manufacturing |
|---|---|---|
| 1 · Full detail (current) | backup 27 intro, 28 radiator trade, 29 design/business/validation | backup 34 intro (Mallory's), 35 trades, 36 cost index, 37 two lines |
| 2 · Intermediate | concept + radiator trade (merges 27–28); design, business case, validation (29) | one factory, two alloys (34–35); cost and impact (36–37) |
| 3 · Executive | one slide: −18–29% installed cost at $100/kg, +$42M NPV, 2032 first sales | one slide: 1.6–2.1× raw material, ~$38M capex, −26% glacier |

Every number in versions 2 and 3 is copied from version 1 slides or the deep dives; no new analysis.
Decision taken while Mallory was away: version 1 in-space is kept at 3 slides (no split of slide 29).
Builders: `build/build_versions.py` (content) and `build/compact.py` (compact table emitter).

Flag: backup slide 34 (Mallory's original manufacturing intro) still says "6000-series", "cost target 2.5× (2–3.5×)" and
"glacier units >12 m get one field joint"; the current model has 6061-T6, 1.6–2.1× (2.0–2.6× with margin) and 83 friction-stir
field joints per 1 km glacier unit. Left unchanged because it is her slide.

## Manufacturing flow deep dive (briefing page 28)
Two lanes of eight steps with schematic icons drawn from Slides shapes (editable):
- Factory-sealed (cold storage, permafrost, in-space): extrude, cut/clean, fins, friction-welded caps, helium leak test,
  charge and seal (+ hot-bath check), ship in a 40-ft container, install. Steps follow factory_tea products.py / trade6_techniques.csv.
- Field-welded (wells, glacier): tube or bought L80 pipe, cut/prep ends, clean and temporary caps, ship open segments, drill,
  orbital weld while lowering (249 per well, 83 per glacier unit), test the string, charge and seal on site.
Context: an 11.9 m sealed unit fits a 40-ft container (12.03 m inside). Example design, icons not to scale.
Briefing deck is now 30 pages: 28 flows, 29 Kelvin-wave context, 30 review.
