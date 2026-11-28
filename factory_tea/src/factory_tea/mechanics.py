"""Tube wall sizing: internal pressure (hoop) and external collapse.

Collapse follows moonshot geowell_tea/src/geowell_tea/wellbore.py (b7a3baa) - 0.8 x min(yield collapse,
elastic collapse), safety factor 1.125 - generalised from L80 steel to any alloy's E, nu and yield. For a
welded string the governing yield is the weld/HAZ yield (fusion or friction-stir), because a soft ring at
every field joint can start a local collapse; this is conservative and flagged in MODEL_LIMITATIONS.

Internal pressure: ASME B31.3-style straight-pipe wall t = P*D / (2*(S*E + P*Y)), E = 1, Y = 0.4,
with S the welded allowable from materials.py.
"""
from __future__ import annotations

import math

from .materials import Alloy

G = 9.80665


def collapse_pressure(od: float, t: float, alloy: Alloy, yield_pa: float | None = None) -> float:
    """Conservative collapse resistance [Pa] (geowell_tea formula with alloy-specific E, nu, yield)."""
    fy = (yield_pa if yield_pa is not None else alloy.yield_mpa * 1e6)
    x = od / t
    p_yield = 2 * fy * (x - 1) / x ** 2
    p_elastic = 2 * alloy.e_gpa * 1e9 / (1 - alloy.nu ** 2) / (x * (x - 1) ** 2)
    return 0.8 * min(p_yield, p_elastic)


def wall_for_collapse(od: float, dp_ext: float, alloy: Alloy, joint: str = "parent", sf: float = 1.125,
                      t_min: float = 0.0015, step: float = 0.0001) -> float | None:
    """Smallest wall [m] whose collapse resistance >= sf x net external pressure (None if > 0.2 OD)."""
    fy = {"parent": alloy.yield_mpa, "fusion": alloy.weld_yield_fusion, "fsw": alloy.weld_yield_fsw}[joint] * 1e6
    t = t_min
    while t <= 0.2 * od:
        if collapse_pressure(od, t, alloy, fy) >= sf * max(dp_ext, 0.0):
            return t
        t += step
    return None


def wall_for_pressure(od: float, p_int: float, alloy: Alloy) -> float:
    """B31.3-style wall [m] for internal design pressure p_int [Pa] (welded allowable, Y = 0.4)."""
    s = alloy.allow_welded_mpa * 1e6
    return p_int * od / (2 * (s + 0.4 * p_int))


def mass_per_m(od: float, t: float, rho: float) -> float:
    return rho * math.pi / 4 * (od ** 2 - (od - 2 * t) ** 2)


def required_wall(od: float, p_int: float, dp_ext: float, alloy: Alloy, joint: str, t_floor: float,
                  corrosion_allowance: float = 0.0) -> dict:
    """Governing wall and which load sets it."""
    t_p = wall_for_pressure(od, p_int, alloy)
    t_c = wall_for_collapse(od, dp_ext, alloy, joint) if dp_ext > 0 else 0.0
    feasible = t_c is not None
    t_c = t_c if feasible else 0.2 * od
    t = max(t_p, t_c, t_floor) + corrosion_allowance
    gov = "collapse" if t_c >= max(t_p, t_floor) else ("pressure" if t_p >= t_floor else "handling minimum")
    return {"t_m": t, "t_pressure_m": t_p, "t_collapse_m": t_c, "governs": gov, "feasible": feasible,
            "kg_per_m": mass_per_m(od, t, alloy.rho), "id_m": od - 2 * t}
