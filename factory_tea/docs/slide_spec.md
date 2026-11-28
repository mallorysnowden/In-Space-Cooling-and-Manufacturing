# Slide spec: manufacturing (insert after deck slide 31, "APPENDIX · MANUFACTURING & SCALE-UP")

Author: MANUFACTURING worker (factory_tea, branch work/manufacturing @ latest). Numbers come from `factory_tea/outputs/results.json` and `index_summary.csv`; re-check them there if the branch has moved.

## Deck style (read from slide 31, page 720 x 405 pt)

- **Kicker:** text box x=36 y=16 w=648 h=22; 11 pt bold, theme ACCENT1, uppercase "APPENDIX · ...".
- **Headline:** x=36 y=35 w=648 h=68; Arial 26 pt bold, DARK1; one sentence, up to 2 lines.
- **Dark process boxes:** ROUND_RECTANGLE fill DARK2, no outline; text Arial 12 pt LIGHT1.
- **Cards:** ROUND_RECTANGLE fill ACCENT6, no outline; title Arial 14 pt bold ACCENT1; body Arial 12 pt DARK1.
- **Arrows/lines:** rgb(95,107,120), 1.75 pt.
- **Emphasis line:** Arial 13 pt DARK1, with the lead-in in bold (like "Cost target: ...").
- **Footnote:** x=36 y=~362-371 w=626; Arial 9 pt ACCENT3.
- **Slide-number box:** x=670 y=382 w=29 h=16, 9 pt ACCENT3 (copy it from slide 31).

---

## Slide M1: insert directly after slide 31 (the core slide; use this one if only one fits)

- **Kicker:** `APPENDIX · MANUFACTURING TRADES`
- **Headline:** `Four of five products share one aluminum tube; wells stay steel`

**Matrix** (native shapes; table or rectangles). The label column is x=36 w=96. App columns are at x = 136 + i × 110.4 (i = 0..4), w=106. The header row is y=104 h=20, and data rows are at y = 126 + j × 36 (j = 0..5), h=33. Header text is Arial 11 pt bold ACCENT1. Row labels are 10.5 pt bold DARK1. Cells are 10 pt DARK1, centered vertically. Cells marked **[S]** (shared across lines) get fill ACCENT6; other cells have no fill. Every cell gets a 0.5 pt outline in rgb(200,205,210) or similar light grey.

| (label) | Cold storage | Wells | Permafrost | Glacier | In-space |
|---|---|---|---|---|---|
| Common / unique | 80 mm Al family [S] | Unique: steel, aerogel, reflux | 80 mm Al family [S] | 80 mm Al family [S] | 19 mm tube, cleanroom cell |
| Material | 6061-T6 Al [S] | L80 steel (Al needs 2–4x wall) | 6061-T6 Al [S] | 6061-T6 Al [S] | 6063-T6 + 0.3 mm fin |
| Extrusion | Toll* [S] | Buy L80 OCTG | Toll* [S] | Toll* [S] | Toll* [S] |
| Fluid | NH3 [S] (CO2 fallback) | NH3 only [S] | NH3 [S] (CO2 option) | NH3 [S] (CO2 option) | NH3 only [S] |
| Factory vs field | Sealed in factory | 249 field welds / well | Sealed; 0–2 field joints | 83 field welds / 1 km unit | Sealed; no welds on orbit |
| Key technique | Wound fins, friction-welded caps [S] | Orbital TIG, then laser-hybrid | Wound fins, coated buried section [S] | Orbital friction-stir welds | Laser seam-welded fin, flight QA |

- **Emphasis line** (x=36 y=342 w=648 h=18, 13 pt): **Shared kit:** `NH3, 12 m segments, friction-welded caps, helium leak and charge stations, one orbital weld station design`
- **Footnote** (x=36 y=362 w=626 h=30, 9 pt ACCENT3): `Own TEA (factory_tea): walls set by pressure or collapse per application (wells: geowell_tea Case B, 3 km, 136 mm OD; glacier: ~9 MPa ice overburden at 1 km). Field welding limited to orbital TIG, friction-stir and laser. *One in-house extrusion line pays above ~4,200 t/yr of tube pooled across lines. github.com/mallorysnowden/In-Space-Cooling-and-Manufacturing`

**Speaker note:** "One aluminum platform covers cold storage, permafrost, glacier and space. The well string must be steel, because in a 3 km water-filled annulus collapse sets the wall: aluminum needs 11–27 mm versus 6 mm of L80. The real manufacturing constraint is field joining: each 1 km glacier unit needs 83 orbital welds."

---

## Slide M2: insert after M1 (second slide, if space allows)

- **Kicker:** `APPENDIX · MANUFACTURING COST`
- **Headline:** `Bottom-up factory cost is 1.6–2.1x raw material, below the 2.5x assumed`

**Left: bar chart** built from native shapes, like slide 18.
- Subtitle text: x=36 y=108 w=382 h=22, 12 pt DARK1: `NOAK factory cost ÷ raw material, one pooled factory`
- Rows at y = 138 + 36k (k = 0..4):
  - Label box: x=36 w=144 h=30, 11 pt DARK1.
  - Bar: RECTANGLE at x=187, y=row+6, h=19, width = index × 68 pt. Fill DARK2, or the slide-18 bar colour.
  - Value label: just right of the bar, 12 pt bold DARK1.

| k | Label | Index | Bar width (pt) | Value label |
|---|---|---|---|---|
| 0 | Cold storage | 1.71 | 116 | `1.7x` |
| 1 | Wells (steel) | 2.06 | 140 | `2.1x` |
| 2 | Permafrost | 2.03 | 138 | `2.0x  (2.9x alone)` |
| 3 | Glacier | 1.55 | 105 | `1.55x` |
| 4 | In-space | (n/a) | no bar | text at x=187, 11 pt: `$369 per tube (raw $19, flight QA $169)` |

- Dashed vertical line at x = 187 + 2.5 × 68 = **357**, from y=132 to y=314, rgb(95,107,120), 1 pt, dash. Label above it at x=330 y=118, 9 pt ACCENT3: `2.5x assumed`.

**Right column** (x=432, w=252, like slide 18):

1. Text, y=112 h=58, 12 pt DARK1: `With 25% SG&A and margin: 1.9–2.6x. First-of-a-kind incl. tooling and qualification: 3.8–6.5x`
2. ROUND_RECTANGLE fill ACCENT6, y=176 h=68. Inner text box x=443 w=234, 12 pt DARK1: **Pooling helps the small lines:** `permafrost 2.9x → 2.0x; glacier pilot 2.1x → 1.7x`
3. Text, y=252 h=48, 12 pt DARK1: **Buy extrusion first:** `toll $2.48/kg vs ~$1.7/kg in-house; break-even ~4,200 t/yr of tube`
4. Text, y=302 h=52, 12 pt DARK1: **Glacier bottleneck is field welding:** `83 joints per 1 km unit; ~1.6M for Thwaites, ~22 orbital-FSW stations for 10 seasons`

- **Footnote** (x=36 y=362 w=626 h=30, 9 pt ACCENT3): `Own TEA (factory_tea): factory-gate cost ÷ raw metal at US 2026 prices (Al $5.3/kg incl. Midwest premium, HRC $1.52/kg); excludes SG&A, margin, freight and installation. Index rises to ~2.3x at world Al prices. Toll extrusion: CRU (2025) conversion $0.90–0.95/lb + 2026 billet upcharge. Space element per space_tea spec v1.0.`

**Speaker note:** "The 2.5x in every TEA is conservative for aluminum. A factory build-up lands at 1.6–2.1x, or 1.9–2.6x with overhead and margin. The one-factory claim pays where volumes are small: permafrost and the glacier pilots ride on the ice-bank line. Buy extrusion until volume passes about 4 kt a year."

---

## Not for the new slides: suggested corrections to existing slide 31 (Mallory to decide; the slide is left untouched)

- "Extrude 6000-series aluminum tube" applies to 4 of 5 lines. Wells buy L80 steel OCTG (geowell_tea prices steel; aluminum fails on collapse).
- "Wells: 114 mm tube": geowell Case B is a 136 mm OD string in 7-inch casing (Case A: 134 mm).
- "Glacier units >12 m get one field joint": a ~1 km unit in 12 m segments has ~83 field joints.
- "Space: 10–25 mm grooved tube ... friction-stir-welded radiator panels": the space_tea spec is a 19.05 × 1.25 mm plain-bore 6063-T6 tube, with a 0.3 mm 6061 fin that is laser seam-welded (too thin to friction-stir).
- "Cost target: NOAK ≈ 2.5× raw material": the bottom-up figure is 1.6–2.1× factory cost (1.9–2.6× with SG&A and margin).
