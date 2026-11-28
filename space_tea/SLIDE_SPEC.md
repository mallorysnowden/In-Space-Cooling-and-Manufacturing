# Slide spec: in-space (2 slides, insert after slide 26 "BONUS · IN-SPACE THERMAL MANAGEMENT")

Source of every number: `space_tea` and `tea/space_radiators.py` on branch `work/in-space` (commit 6fff661 or later). Page is 720 × 405 pt.

Match the deck's content-slide layout (slides 18 and 26):
- kicker label box at (36, 16, 648 × 22);
- one-sentence headline at (36, 35, 648 × 68);
- body from y ≈ 108 to 355;
- footnote at (36, ~360, 626 × 37);
- slide-number box at (670, 382).

Use native shapes only: rectangles for bars, a rounded rectangle for the kill box (as slide 18), and a small table (≤ 4 × 4). Colors: pumped loop and LHP bars in the deck's neutral grey and grey-blue; the spun thermosiphon bar in the deck's accent color.

---

## Slide A — radiator trade

**Kicker:** IN-SPACE · RADIATOR TRADE

**Headline:** At Starship-era launch prices, a spun thermosiphon is the cheapest radiator for all three reference data centers

**Left block (x 36–420): bar chart, slide-18 style**
- Caption at (36, 108, 382 × 22): "Stampede-class (1 MW), installed $ per kW rejected incl. launch at $200/kg"
- Bars start at x = 187. Scale 0.041 pt per $ (the longest bar is 200 pt). Rows 36 pt apart, starting at y ≈ 138:

| Row label (x 36, w 144) | Bar width (pt) | Value label |
|---|---|---|
| Pumped NH3 loop | 113 | $2,760 |
| Loop heat pipes | 200 | $4,880 |
| Spun thermosiphon (accent color) | 88 | $2,150 (−22%) |

- Small table under the bars at (36, ~250, 382 × ~95), 4 × 4. Caption above it: "Spun thermosiphon cost ÷ best alternative (below 1 = cheaper)"

| Launch $/kg | Suncatcher 100 kW | Starmind 250 kW | Stampede 1 MW |
|---|---|---|---|
| $100 (Starship target) | **0.82** | **0.76** | **0.71** |
| $500 | 0.98 | 0.92 | **0.86** |
| $3,600 (Falcon 9 today) | 1.19 | 1.06 | 0.95 |

(Bold the cells ≤ 0.90.)

**Right column (x 432–684): three short callouts, slide-18 text style**
1. **Cheapest hardware, not lightest.** $816/kW vs $1,395 for a pumped loop at 1 MW (no pumps, no valves). All three weigh 6–7 kg/kW; loop heat pipes are the lightest.
2. **880 sealed tubes, no single point of failure.** One micrometeoroid hit costs ~0.1% of capacity. A pumped loop has 8 valve zones and needs ~20% extra area for the same P90 risk.
3. **Spin tax.** Despinning optical links (~$50k per terminal) erases the gain for tight-formation clusters like Suncatcher. Stampede (no crosslinks) fits best.

**Footnote:** Own TEA (space_tea). IT coolant 70/60 °C, dawn-dusk SSO, NOAK factory costs (factory_tea), P90 MMOD margin, 5-yr life; each option re-optimized per case. Reference loads: Suncatcher-class 100 kW, consistent with early demo orbital data centers; Starmind AI1 250 kW peak (SpaceX); Stampede 1 MW (Cowboy Space). Launch: Falcon 9 ~$3,600/kg (TechCrunch, Feb 2026); Starship target ~$100/kg.

---

## Slide B — design point, TEA and validation

**Kicker:** IN-SPACE · DESIGN, TEA & VALIDATION

**Headline:** About 5 rpm on a 14 m rim lets sealed 12 m ammonia tubes work in orbit; flooding, not wick pressure, sets the spin

**Left block (x 61–284): big-number callouts, exactly the slide-26 style (number box h 40, then a 36 pt caption)**
- **~5 rpm** / "on a 14 m rim: 0.35 g at the evaporator (outboard), 0.05 g at the inboard end"
- **1.1 kW** / "per sealed 19 mm × 12 m ammonia tube; ~880 tubes per MW at ~$370 each"
- **0.7–2.6×** / "a loop heat pipe wick's pumping pressure (136–542× a grooved wick): the win is a cheap wickless tube, not pressure head"

**Middle-right (x 320–684, y 108–200): table, 4 rows × 2 columns. Caption: "Radiator business, base case (2027–2041)"**

| NPV / P(NPV > 0) | +$64M / 60% |
|---|---|
| Revenue in 2041 | $419M (0.4× big-enough line) |
| First sales | ~2032, once launch < ~$600/kg |
| Peak cash need | $117M |

**Kill box (rounded rectangle, slide-18 style) at (320, 210, 364 × 70):** "Kill if a spun rig floods at under half the predicted limit (~1 kW per 16.6 mm tube at 0.35 g), or if under a quarter of orbital compute can spin"

**Validate line at (320, 288, 364 × 60):** "Validate, cheapest first: tilted-tube flooding rig (0.02–0.5 g axial) → turntable (Coriolis, start-up) → parabolic flight → rideshare demo"

**Footnote:** Own TEA (space_tea, tea/space_radiators). Flooding: Kutateladze/Wallis with g → ω²r at 60% of the limit (same correlations as geowell_tea). 12 m sealed tubes fit Starship and New Glenn fairings, so no on-orbit joints. Market: ABI Research (1.54 GW in orbit by 2035); launch falls from $800/kg in 2030 to a $100/kg floor.

---

## Suggested text edits to slide 26 (optional; the numbers there are partly off)

| Current text | Suggested text | Why |
|---|---|---|
| "gives 0.02–0.1 g at the hub for a ~70 m, 1 MW disk" | "gives 0.16–0.6 g at the rim of a ~70 m disk (0.02–0.1 g at the inboard end)" | ω²r at the 35 m rim is 0.16–0.63 g; 0.02–0.1 g is only true at r ≈ 4.5–5.6 m |
| "the pumping pressure of a wick, so 30 m tubes work" (with "~270×") | "~100–500× a grooved heat-pipe wick; 12 m sealed tubes fit the fairing" | An LHP wick already gives ~23 kPa (spun tube 0.7–2.6×); 30 m tubes fit no fairing (Starship extended ≤ 22 m) |
| "First test: finned thermosiphon on a turntable, 0.02–0.2 g. No TEA or market sizing yet." | "First tests: tilted-tube flooding rig, then turntable and parabolic flight. TEA: next slide." | On a ground turntable, Earth's 1 g acts across the tube; the design point needs ~0.35 g at the evaporator |

Also, slide 31 (manufacturing appendix) "Space" line: "10–25 mm grooved tube; electron-beam or friction seals; friction-stir-welded radiator panels". Our design is a **plain-bore** 19.05 × 1.25 mm 6063 tube (no grooves needed when spun), with a **laser seam weld** of a 0.3 mm fin to an integral saddle (0.3 mm is below the FSW floor, per factory_tea). Coordinate with the manufacturing slides.
