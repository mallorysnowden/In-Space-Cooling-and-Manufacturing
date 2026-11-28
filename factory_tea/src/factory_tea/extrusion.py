"""In-house extrusion vs toll (outsourced) extrusion.

Toll price over metal = billet upcharge + conversion fee. CRU (NA Extrusions, 2025) reports conversion fees
"held flat at $0.90-0.95/lb"; 2026 billet upcharges ~$0.15-0.20/lb over Midwest (CRU Aluminum Market Update).

In-house: one 7-8 inch press line (billet furnace, press, puller, quench, stretcher, saw, ageing oven,
handling) sized for small round tubes (19-136 mm OD). Capex anchors: Vimetco ~EUR 10M for a complete
automated 7-inch line (2021, alcircle.com); Sichuan Zhongde CNY 20M for a 4,500 t press adding 20,000 t/yr
(2026, SMM, Chinese prices); Hydro Cressona $53.5M for a 5,900 t indirect line (2026, Argus/alcircle);
Taber $60-70M for North America's largest press. US 2026 base taken as $18M for 8,000 t/yr net (range
$12-30M, with tariffs on European presses). Crew, energy, dies and recovery are assumptions (README).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from . import prices as P


@dataclass(frozen=True)
class ExtrusionLine:
    capex: float = 18e6
    capacity_t: float = 8_000.0      # net t/yr at 3 shifts
    crew_per_shift: float = 8.0
    shifts: float = 3.0
    hours_per_person: float = 2_000.0
    kwh_per_kg: float = 1.0          # billet heating (as electricity-equivalent), press, ageing
    die_usd_kg: float = 0.06
    recovery: float = 0.85           # net/gross (butts, ends, rejects)
    scrap_credit: float = 0.85       # remelt credit as share of metal + billet value
    building_m2: float = 4_000.0
    overhead_frac: float = 0.10
    min_lines: int = 1


def toll_usd_kg(small_lot: bool = False) -> float:
    """Price above metal for bought extruded tube ($/kg)."""
    return P.BILLET_UPCHARGE + P.TOLL_CONVERSION + (0.5 / 0.4536 * 0.5 if small_lot else 0.0)


def inhouse_usd_kg(volume_t: float, x: ExtrusionLine = ExtrusionLine(), plant: P.Plant = P.Plant(),
                   al_price: float = P.AL_US) -> float:
    """Cost above metal for in-house tube at an annual net volume [t/yr] (billet upcharge included)."""
    if volume_t <= 0:
        return float("inf")
    lines = max(x.min_lines, math.ceil(volume_t / x.capacity_t))
    fixed = lines * (x.capex * (P.crf(plant.rate, plant.equip_life) + plant.maint_frac)
                     + x.crew_per_shift * x.shifts * x.hours_per_person * plant.labor_usd_h
                     + x.building_m2 * plant.building_usd_m2 * P.crf(plant.rate, plant.building_life))
    kg = volume_t * 1000
    scrap_kg = 1 / x.recovery - 1
    variable = (x.kwh_per_kg * plant.elec_usd_kwh + x.die_usd_kg
                + scrap_kg * (al_price + P.BILLET_UPCHARGE) * (1 - x.scrap_credit))
    return P.BILLET_UPCHARGE + (fixed / kg + variable) * (1 + x.overhead_frac)


def breakeven_t(x: ExtrusionLine = ExtrusionLine(), plant: P.Plant = P.Plant()) -> float:
    """Annual volume [t/yr] above which in-house beats toll (single line)."""
    lo, hi = 1.0, x.capacity_t
    if inhouse_usd_kg(hi, x, plant) > toll_usd_kg():
        return float("inf")
    for _ in range(100):
        mid = (lo + hi) / 2
        if inhouse_usd_kg(mid, x, plant) > toll_usd_kg():
            lo = mid
        else:
            hi = mid
    return hi


def best_usd_kg(volume_t: float, mode: str = "auto", **kw) -> tuple[float, str]:
    """(cost above metal $/kg, chosen mode) for 'toll', 'inhouse' or 'auto' (cheaper of the two)."""
    t, i = toll_usd_kg(), inhouse_usd_kg(volume_t, **kw)
    if mode == "toll":
        return t, "toll"
    if mode == "inhouse":
        return i, "inhouse"
    return (i, "inhouse") if i < t else (t, "toll")
