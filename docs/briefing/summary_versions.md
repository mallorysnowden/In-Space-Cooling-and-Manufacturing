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

## Revision, 28 Nov 2026 evening (comparison deck only)
Builders: `build/levels/rounding.py` (50 deck-wide rounding swaps), `build/levels/build_v2i1.py` (new version-2 in-space
slide 1 and slide 2 edits) and `build/levels/fix1.py` (layout fix). Tools and TEA were not changed; slide numbers are now
rounded while the models keep full precision.

Rounding rules applied to every slide: tube counts to ~500–1,000 per MW; dollars and lengths to at most 2 significant figures
ending in 0 or 5; rpm to 1 significant figure; ratios to 2 decimals. Percent changes are still computed from unrounded values.
Side effects to review: 11.9 m segments now read ~10 m (the 40-ft container fit depends on the real 11.9 m); 13.9 m and 16.9 m
rims both read ~15 m.

Version 2 in-space slide 1 was rebuilt on a copy of backup slide 27, so it keeps the animated data-center GIF. It adds a table
comparing the spun thermosiphon with a pumped ammonia loop (ISS-style) and loop heat pipes, plus a band on dual use (tubes as
spokes) and quiet failure (sealed tubes, no valves). Slide 2 gained a 100 kW → 1 MW ratio row and a mass verdict.

Spacing: V3 bullets had "collapse list spacing" on, which hid space above; now NEVER_COLLAPSE with 12 pt above and 115% lines.
V2 cards 112% with 4 pt above; V1 copies 108–110% where they fit (slide 4 right column kept at 100%, it is full).

### Does the thermosiphon weigh more?
Only at 100 kW. At 1 MW it is a wash: 6.7 kg/kW (high spin) vs 6.8 pumped loop vs 6.6 loop heat pipes. At 100 kW it is
~13% heavier than the pumped loop and ~27% heavier than loop heat pipes, from despun laser terminals (0.6 kg/kW) and coolant
lines out to the rim. Low spin (8.0 kg/kW) is heavier at every size.

### Is structural dual use already counted?
Partly. space_tea gives spun panels lighter structure (0.6 vs 0.9 kg/m²) and a smaller deploy fraction (0.20 vs 0.25),
worth ~0.75 kg/kW (~10% of mass, ~0.1 on the cost ratio at $500/kg). That credit is an assumption, not a design. Not
credited: the tubes replacing a separate spoke truss. That upside is probably small because rim loads at 0.35–0.5 g are low
and the tubes have large tensile margin; bracing is still needed for spin-up torque, launch loads and bending. Pressure and
structural stress combine in the same wall, and a punctured tube is also a damaged structural member.

### Are thermosiphons more likely than a pumped loop to carry structure?
Yes. The tubes already run hub to rim in tension, as many parallel load paths. Pumped-loop and loop-heat-pipe radiators are
hinged, deployed wings whose flex hoses are deliberately kept out of the load path.

### Passive failure
Spun thermosiphon: ~500–1,000 sealed tubes per MW, one hit vents one tube (~0.1%), <1% lost over 5 years at P90, nothing to
close. Pumped loop (2 loops × 4 valve-isolated zones): a hit means detecting the leak and valving off a zone (~12%), ~20% at
P90 over 5 years. Loop heat pipes are also passive: ~0.3% per hit, ~2% over 5 years.

### Flag: GIF vs model
The GIF labels a radiator hub with thermosiphon spokes; the modeled design radiates from radial tube panels (spoke tubes are
the radiator). The caption on slide 11 avoids claiming either.

## Manufacturing flow deep dive (briefing page 28)
Two lanes of eight steps with schematic icons drawn from Slides shapes (editable):
- Factory-sealed (cold storage, permafrost, in-space): extrude, cut/clean, fins, friction-welded caps, helium leak test,
  charge and seal (+ hot-bath check), ship in a 40-ft container, install. Steps follow factory_tea products.py / trade6_techniques.csv.
- Field-welded (wells, glacier): tube or bought L80 pipe, cut/prep ends, clean and temporary caps, ship open segments, drill,
  orbital weld while lowering (249 per well, 83 per glacier unit), test the string, charge and seal on site.
Context: an 11.9 m sealed unit fits a 40-ft container (12.03 m inside). Example design, icons not to scale.
Briefing deck is now 30 pages: 28 flows, 29 Kelvin-wave context, 30 review.

## Revision, 28 Nov 2026 night: new spun-thermosiphon layout (both decks)
Model change (space_tea): racks on the rim, chips are the evaporators, every option cools the chips directly, only the spokes
radiate (hub radiator off, a bounding optimistic case), vanes set by spin stability, ray-traced view factors. See
`space_tea/RESULTS.md` top note.

Briefing deck (unrounded): in-space deep dives rebuilt as `jsd01`–`jsd10` by `build/build_isd.py` (old `isd*` pages deleted);
summary pages `spc1`/`spc2` by `build/levels/build_space_summary.py`; manufacturing in-space values updated
($330 per tube, raw $17, 1.1 m² fin, installed $4,806 / $4,809 / $4,801 per kW, +0.2%); review page items updated.

Comparison deck (rounded): `spc1`, `spc2`, `v2n`, `v2i2`, `v3i` from `build/levels/build_space_summary.py` and their speaker notes;
in-space values on `mfg2`, `mfg3`, `v2m2`. Mallory's slides (`_437`, `_492`) untouched.

Flags: the v2n title still says "thermosiphons & hub are radiators", but the numbers count spokes only; the concept GIF labels
are still to be changed (GIF file not reachable from here). The executive headline now reads "20–30%" without a minus sign
because "−20–30%" wrapped at 30 pt.

## Revision, 28 Nov 2026 late night: hub radius floats per load (both decks)
Model change (space_tea): the hub radius (inboard end of the tubes) is now optimized per load and launch price over 1–20 m,
with a light frame from hub to vane roots (`spin.standoff_kg_m2` 0.15 kg/m², tested 0.05–0.4) counted in mass, cost and
spin stability. Hub chosen at $500/kg (high / low spin): 100 kW 1 / 3 m, 500 kW 2 / 3 m, 1 MW 9 / 11 m.

Effect: 1 MW high spin goes from 1.14 to 0.85 × the best alternative at $500/kg (3 vanes × 36.6 m on a 9 m hub, 20.9 m rim,
3.8 rpm, 911 tubes, 5.68 kg/kW, $727/kW hardware, $3,566/kW installed). High spin now beats low spin at every load, so
best-per-class = high spin: NPV +$79.7M, 70% chance > 0, IRR 19%; low spin −$34.5M. factory_tea: in-space tube $345
(1.28 m² fin), 1 MW installed $3,566/kW.

Both decks: `spc1`, `spc2` (titles, tables, footers, notes). Briefing: `jsd04`–`jsd10`, `mfg2`, `mfg3`, `mfd01`, `mfd08`–`mfd10`,
review page. Comparison: `v2n` (tube count, notes), `v2i2`, `v3i`, `mfg2`, `mfg3`, `v2m2`. Mallory's slides untouched.
Remaining 1 MW lever: racks rated above 0.5 g (best fixed-hub cell 0.82 at 10 m and ≤ 1 g). Flags unchanged: v2n title
still says the hub radiates; GIF labels pending.

## Added 28 Nov 2026 late night: briefing page "5b/10 · 1 MW LAYOUT" (`jsd05b_slide`)
End view, one-vane side view and a 3D sketch of the 1 MW high-spin design, inserted after deep dive 5. Drawings and their
scripts: `docs/briefing/figures/vane_1mw/`. Briefing deck is now 31 pages.

## Added 28 Nov 2026 late night: briefing page "10b/10 · WHOLE-TUBE RADIATOR RISKS" (`jsd10b_slide`)
Risk table for using the whole tube as the radiator (part load, outages and cold restarts, trapped gas, ammonia charge,
uneven radiating), from side calculations only; no model change. Placed after deep dive 10. Briefing deck is now 32 pages.
Page 5b updated: five panels (end view, side view, tube cross-section, 3D, 3D with an approximate solar array) and a note
on the tube: a winged tube, with the 0.3 mm fin sheet laser-welded to lands on the extruded tube (not extruded in one piece).

## Added 28 Nov 2026 late night: briefing page "5c/10 · STOWING FOR LAUNCH" (`jsd05c_slide`)
Concept for folding the 1 MW vehicle (accordion vanes, 13.9 m stowed stack) and its fit in Falcon 9 (standard: no;
extended: yes), Terran R (depends on unpublished usable height), New Glenn (yes) and Starship (yes).
Drawings and assumptions: `docs/briefing/figures/stow_1mw/`. Briefing deck is now 33 pages.

## Added 28 Nov 2026 late night: briefing page "5d/10 · DEPLOYMENT AND SPIN" (`jsd05d_slide`)
How the 1 MW vehicle spins up (rim thrusters: hydrazine ~23 min / ~55 kg, or electric on its own power ~7 h / ~8 kg),
what keeps the axis on the Sun (~0.5 N·m continuous; not in the model), what spin does and doesn't do for deployment and
stiffness, and the deployment sequence. Own estimates; models unchanged. Briefing deck is now 34 pages.

## Changed 29 Nov 2026: comparison deck V2 in-space slides tightened (`v2n_slide`, `v2i2_slide`)
- "Concept and the alternatives": dropped the "Structural role" row (the band already covers it), shortened the band
  and footnote, and tagged the incumbents in the header as PL (pumped ammonia loop) and HP (loop heat pipes).
- "Design, business case and validation": high spin only. New 7 x 4 table, one column per load (100 kW / 500 kW / 1 MW):
  spin, hub / rim radius, mass, then one "÷ best alternative" row per launch price ($100, $500, ~$3,500/kg Falcon 9),
  each cell tagged with the cheaper incumbent (PL or HP) and shaded teal when the thermosiphon wins (8 of 9 cases;
  the loss is 100 kW at Falcon 9 prices, 1.17). Legend below the table notes that low spin adds 0.04–0.23 to the ratios
  without changing the picture. Business case moved into the band. Kill / validate cards narrowed to fit.
- Builder: `build_space_summary.py` v2n()/v2i2() rewritten to match; structural change applied once by `levels/fix2.py`.
- Follow-up: table header now reads "High spin (4–6 rpm)"; a full-width row above the launch-price rows says what they
  divide: thermosiphon installed $/kW ÷ the cheaper alternative's installed $/kW, both hardware + launch (dimensionless;
  below 1 = thermosiphon cheaper). Rows relabeled "$100/kg launch", "$500/kg launch", "~$3,500/kg launch (Falcon 9)".
  Structural step in `levels/fix3.py`.
- Follow-up: added "Gravity from spin, hub / rim" row below the radii (0.03 / 0.41, 0.07 / 0.48, 0.15 / 0.34 g for
  100 kW / 500 kW / 1 MW). To make room the legend moved to the right column under the cards and the band is one line.
  Structural step in `levels/fix4.py`.

## Added 29 Nov 2026: comparison deck version 2 pages "1 MW layout" (`v2l_slide`) and "Stowing for launch" (`v2s_slide`)
Short versions of deep-dive pages 5b and 5c (deep dive unchanged): same pictures, captions of a few words, three one-line
notes on the layout page, one or two lines per rocket on the stowage page, short speaker notes. Placed after the V2
in-space design page (now pages 13–14); the version-2 divider now says "In-space: 4 slides". Built by
`levels/build_v2_layout_stow.py` (duplicates v2i2_slide for the frame). The 10 pictures were link-shared again so Slides
could fetch them.

## Changed 29 Nov 2026: speaker notes for the four V2 in-space pages (v2n, v2i2, v2l, v2s)
Rewritten to match the main "Project Siphon" deck's voice: spoken first person, "~N min." timing cue, the bonus-application
framing, "the monkey" for the hardest problem (flooding in a spun tube), "validate, cheapest first", plain names for
abbreviations (PL / HP, 90th percentile), and a hand-off to the manufacturing pages. Numbers match the slides as they
stand (rounded). Notes live only in the deck; the main deck was read, not changed.
- 29 Nov: V2 in-space "Validate, cheapest first" card drops the parabolic flight: tilted-tube flooding rig → turntable →
  in-orbit demo on a rideshare or hosted-payload flight (notes explain why: ~20 s of low g adds little once a turntable
  sets the spin g-level). Builder also picks up Mallory's "(Starship Goal)" label on the $100/kg row.

## Added 29 Nov 2026: main "Project Siphon" deck, new version of slide 22 (`s22v2_slide`, now slide 23)
Mallory's request: the pumped loop is now the only alternative. The copy of slide 22 (original left in place) divides the
thermosiphon's installed $/kW by the pumped loop's only: 0.68 / 0.71 / 0.68 at $100/kg, 0.79 / 0.84 / 0.85 at $500/kg,
0.95 / 0.95 / 0.95 at ~$3,500/kg (100 kW / 500 kW / 1 MW), all below 1. HP tags and the PL/HP legend removed.
Mallory's new Pros / Cons / Validate text kept (lightly tidied: capitals, "communications", NH₃), laid out as two cards
beside the table plus full-width Validate and Pays-back strips. Pays back updated from the pumped-loop-only business case
(`space_tea/studies/pumped_loop_only/run.py` → `results/space_radiators_pl_only/`: NPV $108.9M, 75% > 0, revenue
$411.9M in 2041; shown rounded as +$100M, 75%, ~$400M). Speaker notes on the copy updated to match. Requests:
`docs/briefing/build/main_deck/s22_pumped_loop_only.py`.
- 29 Nov: main-deck slide 22 (now titled "Case Studies") gets a "Market takeaway" stack in the right column:
  3 GW/yr of orbital compute by 2041 → × ~29% could spin → × 40% we win → ≈ 12% effective capture (~350 MW/yr,
  ~$400M revenue in 2041), plus a matching speaker-notes paragraph. Requests: `docs/briefing/build/main_deck/s22_market_funnel.py`.
