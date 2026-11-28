"""One all-aluminium factory line vs two lines (aluminium + steel), carried to each application.

Scenario A: moonshot baseline. Each TEA uses its own materials at the assumed finished/raw index of 2.5
            (a price-level index: it is what the developer pays).
Scenario B: one all-aluminium line, as deck slide 31 implies ("extrude 6000-series aluminium tube" for all
            five products). One alloy (6063-T6) and one billet stock; the well string becomes aluminium and is
            sized for collapse (fusion-welded joints: 27.2 mm wall, see trades.py), so it weighs 75 t per well.
Scenario C: two lines, each application on its most suitable material.
            Al line: 6061-T6 for the 80 mm family (ice bank 1.9 mm, permafrost 3.0 mm, glacier 3.5 mm) and
            6063-T6 for the 19.05 mm space tube. Steel line: API 5CT L80 well strings (6 mm), bought as
            plain-end seamless OCTG and finished in house (cut/bevel, clean, internals, insulation, pack).

The B and C indices come from the same bottom-up factory model (factory.evaluate), pooled per production line,
plus a fixed crew per line (LINE_STAFF_USD: line manager, quality/NDT lead, process and maintenance engineers,
EHS, planner; ~7 FTE at ~$130k loaded). That crew is the cost of having a second line; it sits on top of the
model's 5% variable plant overhead. The index is reported at cost level and at price level (x1.25 SG&A and
margin, Plant.sga_margin_frac); the application TEAs take the price level, like their own 2.5.
"""
from __future__ import annotations

import math
from dataclasses import replace

from . import extrusion as X
from . import factory as F
from . import prices as P
from .materials import ALLOYS
from .products import GLACIER, ICEBANK, LINES, N_SEG_WELL, PERMAFROST, SPACE, WELLS, Step, _tube_kg

SCENARIOS = ("A", "B", "C")
LABELS = {"A": "Moonshot baseline (index 2.5, repo materials)",
          "B": "One all-aluminium line (6063-T6 everywhere; Al well string)",
          "C": "Two lines: aluminium (6061-T6 80 mm, 6063-T6 space) + steel (L80 wells)"}
REPO_INDEX = 2.5
LINE_STAFF_USD = 0.9e6          # fixed crew per production line, $/yr (assumption; see module docstring)
OUTSOURCED_STAFF_USD = 0.25e6   # supplier-quality / programme crew when every step of a line is bought out
EXT_PREMIUM_6061 = ALLOYS["6061-T6"].usd_kg_tube - ALLOYS["6063-T6"].usd_kg_tube   # +$0.30/kg, slower press

# ---------------------------------------------------------------------------------------- line variants
ICE_WALL_6061 = 2.6 * 0.040 / 55.0                    # icebank_tea wall_m(): 2.6 MPa x 40 mm / 55 MPa = 1.89 mm
GL_WALL_6063 = 0.0046                                 # trade2: 6063-T6 collapse wall under ~9 MPa ice, FSW joints
WELL_OD = 0.136
WELL_WALL_AL_WELDED = 0.0272                          # trade2: 6061/6063-T6, fusion-welded joints = 0.2 x OD
WELL_WALL_AL_THREADED = 0.011                         # parent-metal 6061-T6 (threaded joints, no weld softening)
WELL_LEN = 3000.0

ICEBANK_6061 = replace(ICEBANK, unit="sealed unit (80 x 1.9 mm 6061-T6 x 12 m, 25 m2 wound fins)",
                       al_tube_kg=_tube_kg(0.080, ICE_WALL_6061, 12.0))
GLACIER_6063 = replace(GLACIER, unit="1 km unit (84 x 12 m 6063-T6 80 x 4.6 mm segments + 10 m2 condenser)",
                       al_tube_kg=_tube_kg(0.080, GL_WALL_6063, 1000.0))


def _al_well(wall: float, threaded: bool) -> "type(WELLS)":
    steps = list(WELLS.steps)
    if threaded:
        # steel box-pin tool joints shrunk on each Al segment (aluminium drill-pipe practice): machining time
        # plus ~$500 per segment of bought steel joints (assumption).
        steps.append(Step("tool_joint_al", 2.0 * N_SEG_WELL, 1.0, 500.0 * N_SEG_WELL, 1.0 * N_SEG_WELL, 0.998))
    joint = "threaded steel tool joints" if threaded else "orbital-welded"
    return replace(
        WELLS, key="wells", family="al136",
        unit=f"well string (3,000 m Al 136 x {wall * 1e3:.1f} mm, {joint}, 250 x 12 m segments)",
        al_tube_kg=_tube_kg(WELL_OD, wall, WELL_LEN), steel_tube_kg=0.0, steps=steps,
        note="Scenario B: aluminium string sized for collapse in geowell Case B (water-filled annulus, 3 km).")


WELLS_AL = _al_well(WELL_WALL_AL_WELDED, threaded=False)
WELLS_AL_THREADED = _al_well(WELL_WALL_AL_THREADED, threaded=True)

LINE_SETS = {
    "B": {"icebank": ICEBANK, "wells": WELLS_AL, "permafrost": PERMAFROST, "glacier": GLACIER_6063,
          "space": SPACE},
    "B_threaded": {"icebank": ICEBANK, "wells": WELLS_AL_THREADED, "permafrost": PERMAFROST,
                   "glacier": GLACIER_6063, "space": SPACE},
    "C": {"icebank": ICEBANK_6061, "wells": WELLS, "permafrost": PERMAFROST, "glacier": GLACIER, "space": SPACE},
}
# production line -> products on it
PRODUCTION_LINES = {
    "B": {"aluminium": ("icebank", "wells", "permafrost", "glacier", "space")},
    "B_threaded": {"aluminium": ("icebank", "wells", "permafrost", "glacier", "space")},
    "C": {"aluminium": ("icebank", "permafrost", "glacier", "space"), "steel": ("wells",)},
}
MATERIAL = {
    "A": {"icebank": "6063-T6, 2.4 mm", "wells": "L80 steel, 6 mm", "permafrost": "6063-T6, 3.0 mm",
          "glacier": "6063-T6, 4.6 mm", "space": "6063-T6, 1.25 mm"},
    "B": {"icebank": "6063-T6, 2.4 mm", "wells": "6063/6061-T6, 27.2 mm welded", "permafrost": "6063-T6, 3.0 mm",
          "glacier": "6063-T6, 4.6 mm", "space": "6063-T6, 1.25 mm"},
    "C": {"icebank": "6061-T6, 1.9 mm", "wells": "L80 steel, 6 mm", "permafrost": "6061-T6, 3.0 mm",
          "glacier": "6061-T6, 3.5 mm", "space": "6063-T6, 1.25 mm"},
}
NEAR_TERM = {"icebank": 21_518, "wells": 10, "permafrost": 300, "glacier": 20, "space": 5_000}
BASE = {k: LINES[k].volume["base"] for k in ("icebank", "wells", "permafrost", "glacier", "space")}

# The 136 mm x 27 mm (or 11 mm) Al well tube has an extrusion ratio of ~3.5-6 on the 7-8 inch press assumed in
# extrusion.py (well below the ~10+ needed for wrought properties); it needs a >=12 inch press (Hydro Cressona
# class, ~$54M) or seamless drawn tube, so it is bought at the toll price and kept out of the in-house tonnage.
TOLL_ONLY = {"B": ("wells",), "B_threaded": ("wells",), "C": ()}
PREMIUM = {"B": {}, "B_threaded": {},
           "C": {"icebank": EXT_PREMIUM_6061, "permafrost": EXT_PREMIUM_6061, "glacier": EXT_PREMIUM_6061}}


def _plant() -> P.Plant:
    return P.Plant()


def line_results(scn: str, volumes: dict | None = None, plant: P.Plant | None = None,
                 line_staff: float = LINE_STAFF_USD, wells_inhouse: bool = True, extrusion: str = "auto") -> dict:
    """Per-product and per-production-line economics for scenario B / B_threaded / C.

    Each production line is its own pool (stations and press tonnage). Aluminium-line steps go to a job shop
    wherever that is cheaper than a dedicated station (factory.evaluate). The well string is finished on the
    line's own stations (`wells_inhouse=True`, i.e. a real steel line in C and a real well cell in B);
    `wells_inhouse=False` lets its steps go to an OCTG service yard / job shop as well."""
    plant = plant or _plant()
    volumes = dict(volumes or BASE)
    lines = LINE_SETS[scn]
    res = {}
    for pl, members in PRODUCTION_LINES[scn].items():
        pool = {m: volumes[m] for m in members if volumes.get(m, 0) > 0}
        for m, v in pool.items():
            res[m] = F.evaluate(m, v, pool=pool, lines=lines, toll_only=TOLL_ONLY[scn], ext_premium=PREMIUM[scn],
                                plant=plant, jobshop=not (m == "wells" and wells_inhouse), extrusion=extrusion)
    avail = F._avail_min(plant, False)
    crf_e, crf_b = P.crf(plant.rate, plant.equip_life), P.crf(plant.rate, plant.building_life)
    plines = {}
    for pl, members in PRODUCTION_LINES[scn].items():
        members = [m for m in members if volumes.get(m, 0) > 0]
        stations: dict[str, int] = {}
        for m in members:
            for st, n in res[m].stations.items():
                stations[st] = max(stations.get(st, 0), n)
        capex_st = sum(n * F.STATIONS[st].capex for st, n in stations.items())
        floor_usd = sum(n * F.STATIONS[st].m2 * plant.building_usd_m2 * (3.0 if F.STATIONS[st].cleanroom else 1.0)
                        for st, n in stations.items())
        fixed_st = capex_st * (crf_e + plant.maint_frac) + floor_usd * crf_b
        # utilisation of the stations actually bought (capex-weighted machine minutes / available minutes)
        mins = {}
        for m in members:
            for s in lines[m].steps:
                if stations.get(s.station, 0) > 0:
                    mins[s.station] = mins.get(s.station, 0.0) + s.cycle * volumes[m]
        util = (sum(F.STATIONS[st].capex * mins[st] / (stations[st] * avail) for st in mins)
                / sum(F.STATIONS[st].capex for st in mins)) if mins else 0.0
        modes = {res[m].extrusion_mode for m in members}
        press_t = F.al_tube_tonnes({m: volumes[m] for m in members if lines[m].al_tube_kg > 0
                                    and m not in TOLL_ONLY[scn]}, lines)
        x = X.ExtrusionLine()
        n_press = math.ceil(press_t / x.capacity_t) if "inhouse" in modes else 0
        capex_press = n_press * (x.capex + x.building_m2 * plant.building_usd_m2)
        fixed_press = n_press * (x.capex * (crf_e + plant.maint_frac)
                                 + x.crew_per_shift * x.shifts * x.hours_per_person * plant.labor_usd_h
                                 + x.building_m2 * plant.building_usd_m2 * crf_b)
        staff = line_staff if any(n > 0 for n in stations.values()) else OUTSOURCED_STAFF_USD
        factory_usd = sum(res[m].total * volumes[m] for m in members)
        plines[pl] = dict(products=members, stations_bought=sum(stations.values()),
                          capex_usd=capex_st + floor_usd + capex_press, capex_stations_usd=capex_st,
                          capex_building_usd=floor_usd, capex_press_usd=capex_press,
                          fixed_usd_yr=fixed_st + fixed_press + staff, fixed_staff_usd_yr=staff,
                          utilisation=util, extrusion=sorted(modes), al_tube_t_yr=press_t,
                          output_factory_cost_usd_yr=factory_usd)
    prods = {}
    for pl, d in plines.items():
        for m in d["products"]:
            r = res[m]
            alloc = d["fixed_staff_usd_yr"] * r.total * volumes[m] / d["output_factory_cost_usd_yr"] / volumes[m]
            cost = r.total + alloc
            prods[m] = dict(line=pl, volume=volumes[m], raw_usd=r.raw, factory_usd=cost,
                            index_cost=cost / r.raw, index_price=cost * (1 + plant.sga_margin_frac) / r.raw,
                            price_usd=cost * (1 + plant.sga_margin_frac), extrusion=r.extrusion_mode,
                            extrusion_usd_kg=r.extrusion_usd_kg, al_kg=lines[m].al_kg,
                            steel_kg=lines[m].steel_tube_kg, unit=lines[m].unit)
    return dict(products=prods, lines=plines)


def summary(volumes: dict | None = None, **kw) -> dict:
    """{scenario: line_results} for B, B_threaded and C, plus A (repo index) for the same products."""
    out = {s: line_results(s, volumes, **kw) for s in ("B", "B_threaded", "C")}
    out["A"] = {"products": {k: dict(index_price=REPO_INDEX, material=MATERIAL["A"][k]) for k in BASE},
                "lines": {}}
    return out


def one_vs_two(volumes: dict | None = None, **kw) -> dict:
    """Factory capex and fixed cost, one line (B) vs two lines (C)."""
    b, c = line_results("B", volumes, **kw), line_results("C", volumes, **kw)
    tot = lambda r, k: sum(d[k] for d in r["lines"].values())
    return {"B_one_line": {"capex_usd": tot(b, "capex_usd"), "fixed_usd_yr": tot(b, "fixed_usd_yr"),
                           "lines": b["lines"]},
            "C_two_lines": {"capex_usd": tot(c, "capex_usd"), "fixed_usd_yr": tot(c, "fixed_usd_yr"),
                            "lines": c["lines"]}}


def rows(volumes: dict | None = None, label: str = "base") -> tuple[list[dict], list[dict]]:
    """CSV rows: (per product, per production line) for B, B_threaded, C, C with outsourced well finishing."""
    prod, lin = [], []
    variants = (("B", "B", {}), ("B_threaded", "B_threaded", {}), ("C", "C", {}),
                ("C_wells_outsourced", "C", {"wells_inhouse": False}), ("B_toll_extrusion", "B", {"extrusion": "toll"}))
    for name, scn, kw in variants:
        r = line_results(scn, volumes, **kw)
        for k, d in r["products"].items():
            prod.append({"volumes": label, "scenario": name, "app": k, "line": d["line"], "unit": d["unit"],
                         "units_per_yr": d["volume"], "raw_usd": round(d["raw_usd"], 2),
                         "factory_cost_usd": round(d["factory_usd"], 2), "price_usd": round(d["price_usd"], 2),
                         "index_cost": round(d["index_cost"], 3), "index_price": round(d["index_price"], 3),
                         "extrusion": d["extrusion"], "al_kg": round(d["al_kg"], 1), "steel_kg": round(d["steel_kg"], 1)})
        for pl, d in r["lines"].items():
            lin.append({"volumes": label, "scenario": name, "line": pl, "products": " ".join(d["products"]),
                        "capex_musd": round(d["capex_usd"] / 1e6, 2),
                        "capex_stations_musd": round(d["capex_stations_usd"] / 1e6, 2),
                        "capex_building_musd": round(d["capex_building_usd"] / 1e6, 2),
                        "capex_press_musd": round(d["capex_press_usd"] / 1e6, 2),
                        "fixed_musd_yr": round(d["fixed_usd_yr"] / 1e6, 2),
                        "fixed_staff_musd_yr": round(d["fixed_staff_usd_yr"] / 1e6, 2),
                        "stations_bought": d["stations_bought"], "utilisation": round(d["utilisation"], 3),
                        "extrusion": " / ".join(d["extrusion"]), "press_tube_t_yr": round(d["al_tube_t_yr"]),
                        "output_factory_cost_musd_yr": round(d["output_factory_cost_usd_yr"] / 1e6, 2)})
    return prod, lin
