# space_tea model limitations

This is a screening trade. It compares three architectures on one consistent basis; it is not a thermal design of any vehicle.

## Physics

- **Steady state, end-of-life sized.** There are no orbit-average transients, eclipses (dawn-dusk SSO has almost none), thermal capacitance or load throttling. SpaceX appears to size for average load (see RESULTS §6).
- **Environment** is a single absorbed flux per face:
  - Earth IR at 237 W/m² times a numerically integrated view factor, plus a small albedo term.
  - Fixed radiators are edge-on to the Sun with their normal perpendicular to nadir. Spun panels use the rotation-averaged view factor.
  - Mutual radiation between panels and against the bus or arrays is a single view-efficiency factor (0.95 fixed, 0.90 spun), not a geometric calculation.
- **Radiator panels** are tube-and-fin with exact radiating-fin conduction, tabulated in its two dimensionless groups with 0.03% error. There's no honeycomb face-sheet conduction, no contact resistance at the saddle, and the fluid-side film is 0.5–1.0 K.
- **Pumped loop:**
  - Fixed Δp (250 kPa) and pump efficiency (0.40).
  - No flow-distribution analysis across thousands of parallel channels, and no freeze-protection or bypass control.
  - NH3 single-phase cp is a constant 4,740 J/kgK.
- **Loop heat pipes:**
  - Capillary budget check (sintered wick 1.2 µm, 60% usable) for vapour line, condenser branches and liquid line.
  - No evaporator heat-flux limit, start-up, compensation-chamber sizing or temperature control.
  - Per-LHP capacity (3 kW base) is the most uncertain LHP input: flight units are usually ≤1–2 kW.
- **Spun thermosiphon:**
  - Counter-current flooding with the same Kutateladze/Wallis form as `geowell_tea`, with g → ω²r, evaluated at the evaporator exit at 60% of the limit.
  - **There is no rotating-frame flooding data.** Coriolis on the vapour is ~9% of the centrifugal field and is reported, not modelled.
  - Entrainment, boiling and sonic limits aren't checked (the vapour is dense ammonia at 53 °C, far from sonic).
  - Geometry is a hub-and-spoke layout with 11.9 m radial tubes. Spoke-to-spoke view loss is the 0.90 factor above.
- **MMOD.** Single-wall Cour-Palais-type ballistic limit (Al on Al, ~7 km/s normal) and a power-law flux anchored at 3×10⁻³ m⁻²yr⁻¹ for d ≥ 0.3 mm. **This flux is an order-of-magnitude assumption; run ORDEM 3.x before design.**
  - Each architecture oversizes for the P90 capacity lost over life, counted in its own independent units: zones, LHPs or tubes.
- **Ammonia properties** are the moonshot `geowell_tea` Peng–Robinson / Rackett set (Psat within 1% of NIST at 40 °C; latent heat ~4% high).

## Cost and mass

- **Hardware** is NOAK factory cost on the factory_tea v1 basis:
  - Metal × 1.5 + $6.05 per metre of tube + coating $30/m² per face + structure $150/kg.
  - Thermosiphon flight QA is $170 per tube.
  - The fit reproduces factory_tea's $369 per flight-grade tube within 1%.
  - Pump packages, valves, LHP units, interface HX, optical despin and solar arrays are assumptions with wide ranges.
- **No margin.** SG&A or margin is not included in the trade. The business TEA adds price separately.
- **Structure and deployment mass** (0.6–0.9 kg/m² plus 20–25%) are assumptions. They are among the largest drivers and the main reason our kg/kW sits above what Starmind's 75 kW/ton implies.
- **Spin penalties** are counted, but not the redesign of the rest of the vehicle for 0.38 g at the rim (solar arrays, racks, antennas), beyond a 0.5 g cap and a 0.5% control-hardware allowance.
  - Docking and servicing on a spinning vehicle are not costed.
- **Launch** is mass × $/kg. No volume limits, no fairing packing, no integration cost.

## Scope

- **Two architectures are left out:**
  - Pumped two-phase loops, which are the likely incumbent upgrade.
  - Integrated solar/compute/radiator panels with vapour chambers (see the arXiv "reduced-mass orbital AI inference" concept). Both deserve a follow-up.
- **The three reference cases are anchors, not the companies' designs.** Suncatcher-class 100 kW is consistent with early demo orbital data centers such as Suncatcher; it is not Google's published figure.
