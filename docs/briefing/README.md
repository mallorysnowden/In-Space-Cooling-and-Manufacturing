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
- 35: the headline now reads cost 1.6–2.1×, or 1.9–2.6× with margin, which brackets the 2.5× assumed. Wells are 2.57× at price level.
- 36: aluminum wells fail collapse only with fusion-welded joints; 27 mm was the search cap, and friction-stir joints pass at ~22 mm. The glacier −17% comes from 6061, not from the second line. Capex is quoted on toll extrusion.
