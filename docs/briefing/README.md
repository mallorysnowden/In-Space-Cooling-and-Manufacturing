# Overnight briefing deck (28 Nov 2026)

**Deck:** [Project Siphon - In-Space & Manufacturing Deep Dive (30-min briefing)](https://docs.google.com/presentation/d/1nibaX3I7w1RdAZ_BixK_WRsc4irRvVHx6Z6-hy8AKVo/edit), a copy of the backup deck's theme. 28 pages:

| Pages | Content |
|---|---|
| 1–2 | Cover; how to read the deck |
| 3–4 | In-space summary slides (copies of backup-deck slides 27–28) |
| 5–14 | In-space deep dives 1–10: scope, architectures, radiator sizing, spun-tube physics, two spin designs, mass and cost at 1 MW, launch price and spin tax, assumptions and sensitivity, business TEA, how much to trust it |
| 15–17 | Manufacturing summary slides (copies of backup-deck slides 34–36) |
| 18–27 | Manufacturing deep dives 1–10: scope and method, trades 1–6, factory cost build-up, assumptions and sensitivity, into the app TEAs and trust |
| 28 | What the overnight review found: summary-slide fixes made and open items |

## Files

- `in_space_notes.md`, `manufacturing_notes.md`: per-slide takeaways, source files, decisions made overnight and discrepancies found.
- `factcheck.md`: independent fact-check of all 25 content slides against this repo (1 high, 9 medium, 20 low; all addressed).
- `BRIEF.md`: the build brief: style, API rules and outlines.
- `build/`: Google Slides request builders (`sb.py` helper; `build_isd.py`, `build_mfd.py`, `build_guide.py`, `build_review.py`, `fix_factcheck.py`; `derive_mfd.py` re-derives the manufacturing numbers from `factory_tea`). They write request JSON for the Slides API and were run from `/home/claude/slides/briefing`; paths are absolute to that workspace.

## Fixes applied to the backup deck (slides 27, 28, 35, 36) and the briefing copy

- 27: the pumped-loop MMOD area penalty is 15–23% (was "~20%"). "No single point of failure" now reads "no shared vapor space", because the rim coolant lines are shared. High spin is 4.9–5.2 rpm.
- 28: the headline says "Modeled" tubes. The pumping head is ~14 kPa, about 0.6× an LHP wick; "0.7–2.6×" applied to slide 26's disk. The kill threshold is below ~1 kW, which is half the predicted 1.9 kW.
- 35: the headline now reads cost 1.6–2.1×, or 2.0–2.6× with margin, which brackets the 2.5× assumed. Wells are 2.57× at price level.
- 36: aluminum wells fail collapse only with fusion-welded joints; 27 mm was the search cap, and friction-stir joints pass at ~22 mm. The glacier −17% comes from 6061, not from the second line. Capex is quoted on toll extrusion.

## 6061 + L80 simplification (28 Nov, afternoon)

Mallory chose two factory alloys: 6061-T6 for every aluminum product (in-space included; 6063-T6 is the fallback) and L80 for wells. `factory_tea` was re-run on that basis (work/manufacturing 321467d): ice bank 6061-T6 at 1.89 mm; a +$0.30/kg 6061 extrusion premium on every aluminum line; one-line scenario all-6061. Changed numbers on the slides:
- NOAK index: ice bank 1.8× (was 1.7×), permafrost pooled 2.1× (3.0× alone), glacier 1.6×, wells 2.1×. Price level 2.0–2.6×; FOAK 4.1–6.6×; space tube $370.
- Base extrusion plan ~3,400 t/yr (was ~3,600).
- Slide 36: one line and two lines differ only in wells; the glacier saving is 26% against today's TEA, not 17% against a 6063 line.
- Briefing deep dive 3/10 is now a 6061-vs-L80 table (qualitative and quantitative reasons per application); the other screened alloys are a footnote.

## Power-level loads and plain language (28 Nov, late afternoon)

- The in-space middle case is now a generic **500 kW** next-generation satellite (was SpaceX Starmind AI1 at 250 kW). Tables and labels use 100 kW, 500 kW and 1 MW; company names appear only in footnotes and on the mapping table (briefing deep dive 1/10), which shows the announced programs each load stands for: Google Suncatcher (early demos), Starmind's growth from ~100 to 250 kW peak with 350–400 kW expected next, and Cowboy Space Stampede (~1 MW upper stage).
- Re-run at work/integration 1ebbfe0: 500 kW spun ÷ best alternative is 0.77 / 0.91 / 1.01 (high spin at $100 / $500 / $3,600 per kg). Business case: high spin NPV +$41.6M (57% chance > 0, 2041 revenue $392M); low spin −$53.9M (27%, $328M). It is lower than before because a 500 kW satellite's pumped loop is cheaper per kW.
- Plain-language pass on every slide in both decks, following `PLAIN_LANGUAGE.md` (e.g. semis → bought tube and strip; OCTG → well pipe; MMOD → micrometeoroid; TEA → cost model). NOAK and FOAK are kept as is, per Mallory (28 Nov); they were restored on every slide where the first pass had replaced them.

## Kelvin-wave preview (28 Nov, afternoon)
- New backup slide 4 and briefing page 28 on the 2026 West Coast Kelvin wave as a preview for glacier stabilization; see `kelvin_wave_notes.md` and `build/build_kelvin.py`.
- Backup slide numbers after slide 3 shift by +1: summaries are now 28–29 and 35–37. Earlier notes in this folder use the old numbers (27–28, 34–36).
- Briefing review page is now 29.

## Summary versions and flow slide (28 Nov, afternoon)
- New comparison deck with the summary slides at three levels of detail; see `summary_versions.md`.
- New manufacturing deep dive: example flows, factory-sealed vs field-welded (briefing page 28; Kelvin-wave page is now 29, review 30). Builder: `build/build_flow.py`.
