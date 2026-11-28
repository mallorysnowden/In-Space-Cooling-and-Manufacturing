# Slide update: in-space slides 27–28 show both spin designs as bounds

From the IN-SPACE worker. Source: `space_tea/outputs/two_designs.csv`, `results/space_radiators{,_lowspin}/summary.md` on work/in-space. Every cell below was read from those files.

Design definitions (both re-optimized per case and launch price; every other input is base):
- **High spin** (current base): inboard end 2.0 m, rim 13.9 m, 4.9 rpm; 0.35 g at the evaporator, 0.05 g inboard, 0.38 g at the rim; 19.05 × 1.25 mm tube; 1.14 kW per tube; ~880 tubes/MW; $365/tube.
- **Low spin** (slide-26 regime, whole spoke ≤ 0.1 g): inboard end 5.0 m, rim 16.9 m, 2.1–2.2 rpm; 0.08 g at the evaporator, 0.03 g inboard, 0.09 g at the rim; 25.4 × 1.5 mm tube; 1.17 kW per tube; ~855 tubes/MW; $376/tube (factory_tea: $378).

---

## Slide 27 (BONUS · IN-SPACE RADIATOR TRADE)

**Headline:** the current headline still holds for low spin at Starship-era prices. At $100/kg low spin is 0.79–0.86, and at $200/kg 0.89–0.94, in all three cases. It fails at $500/kg (1.01–1.09). A headline covering both, about the same length as the current one (2 lines at 26 pt):
> At Starship-era launch prices, a spun thermosiphon wins in all three cases at either spin rate

**Bar chart** (1 MW, installed $/kW incl. launch at $200/kg). Add a fourth bar and relabel the third. The scale stays at 0.039 pt per $.

| Row label | Value | Bar (pt) | Color |
|---|---|---|---|
| Pumped NH₃ loop | $2,760 | 108 | ACCENT2 (unchanged) |
| Loop heat pipes | $4,880 | 190 | grey (unchanged) |
| Spun, high spin | $2,150 (−22%) | 84 | ACCENT1 (unchanged) |
| Spun, low spin | $2,450 (−11%) | 96 | ACCENT1 at lighter tint, or ACCENT1 |

(Exact: high 2,151; low 2,449; pumped loop 2,764; LHP 4,884.)

**Ratio table:** keep 3×3 and make each cell "high / low". New caption: "Thermosiphon ÷ best alternative, high / low spin (below 1 = cheaper)"

| Launch $/kg | Suncatcher | Starmind | Stampede |
|---|---|---|---|
| $100 (Starship) | 0.82 / 0.85 | 0.76 / 0.82 | 0.71 / 0.79 |
| $500 | 0.98 / 1.09 | 0.92 / 1.05 | 0.86 / 1.01 |
| $3,600 (Falcon 9) | 1.19 / 1.40 | 1.06 / 1.26 | 0.95 / 1.14 |

Shade the $100 row (both bounds below 1). If a row can be added, the $200 row is also below 1 at both bounds: 0.87 / 0.94, 0.82 / 0.91, 0.78 / 0.89.

**Callout 1:** replace with
> **Cheapest hardware, not lightest:** $816/kW vs $1,395 for a pumped loop at 1 MW. Low spin costs about the same ($843/kW) but weighs ~20% more (8.0 vs 6.7 kg/kW).

Callouts 2 (878 sealed tubes) and 3 (spin tax) are unchanged.

**Footnote:** replace the "Loads:" sentence with
> Loads: Suncatcher-class 100 kW, consistent with early demo orbital data centers; Starmind AI1 250 kW peak (SpaceX); Stampede 1 MW (Cowboy Space). High spin: 4.9 rpm, 13.9 m rim; low spin: 2.1–2.2 rpm, 16.9 m rim, ≤ 0.1 g everywhere.

---

## Slide 28 (BONUS · IN-SPACE DESIGN, TEA & VALIDATION)

**Headline** covering both (~85 chars, 2 lines):
> Sealed 12 m ammonia tubes work at 2–5 rpm; only the faster, ~17% lighter spin pays back

**Body:** replace the three big numbers and the 4-row TEA table with ONE comparison table on the left (x 36–420, ~9 rows × ~25 pt ≈ 225 pt, y 108–333). Kill box and validate line move to the right column (x 432–684), unchanged in text.

| | High spin | Low spin |
|---|---|---|
| Spin, rim radius | 4.9 rpm, 13.9 m | 2.1 rpm, 16.9 m |
| g at evaporator / inboard | 0.35 / 0.05 g | 0.08 / 0.03 g |
| Tube, kW per tube | 19 mm, 1.1 kW | 25 mm, 1.2 kW |
| Mass, 1 MW | 6.7 kg/kW | 8.0 kg/kW |
| ÷ best alternative, 1 MW, $100 / $500 | 0.71 / 0.86 | 0.79 / 1.01 |
| NPV, P(NPV > 0) | +$64M, 60% | −$54M, 31% |
| First sales | 2032 (launch < ~$600/kg) | 2037 (< ~$260/kg) |
| Revenue in 2041 | $419M | $354M |
| Peak cash need | $117M | $225M |

If space is short, drop "Peak cash need" first, then "g at evaporator / inboard".

**Footnote:** keep the current one and append
> Low spin keeps the whole spoke at ≤ 0.1 g (slide 26's 0.02–0.1 g regime) with a 5 m inboard end; the heavier 25.4 mm tube is what makes it ~20% heavier. TEA: same inputs except the trade-derived cost and mass (results/space_radiators_lowspin).

The "0.7–2.6× an LHP wick" big number can go; the footnote already carries the pumping-head comparison.

**Talking point:** both bounds beat the incumbent once launch reaches Starship prices. The business case rests on the faster spin; a vehicle that can't tolerate more than ~0.1 g anywhere waits until ~2037 and doesn't pay back within the horizon.
