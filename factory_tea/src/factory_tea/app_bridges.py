"""Carry the scenario A/B/C hardware cost into each application's own TEA headline.

The moonshot TEAs (icebank_tea, geowell_tea, permafrost_tea) are imported read-only from MOONSHOT_DIR (or the
merged-repo root, or the default checkout path). Nothing is written inside them; outputs go to
factory_tea/outputs/. Only the factory-made items change between scenarios; every other TEA input is the
repo's own. Run: `python -m factory_tea.app_bridges` (~4 min: two geowell design searches + one ice-bank
simulation). Glacier and in-space have no moonshot hardware TEA: glacier is costed here on a stated basis and
in-space takes the IN-SPACE worker's space_tea figures (work/in-space @ d52cf5b) plus the factory delta.
"""
from __future__ import annotations

import contextlib
import csv
import json
import math
import os
import sys
from dataclasses import replace
from pathlib import Path

from . import prices as P
from . import scenarios as S
from .products import GLACIER

OUT = Path(__file__).resolve().parents[2] / "outputs"
DEFAULT_MOONSHOT = Path("/home/claude/mallorysnowden/thermosyphon-moonshot")


def moonshot_dir() -> Path:
    env = os.environ.get("MOONSHOT_DIR")
    cands = ([Path(env)] if env else []) + list(Path(__file__).resolve().parents) + [DEFAULT_MOONSHOT]
    for c in cands:
        if (c / "geowell_tea" / "src").is_dir() and (c / "icebank_tea" / "src").is_dir():
            return c
    raise FileNotFoundError("thermosyphon-moonshot not found: set MOONSHOT_DIR")


def _use(pkg: str) -> None:
    p = str(moonshot_dir() / pkg / "src")
    if p not in sys.path:
        sys.path.insert(0, p)


def scenario_indices() -> dict:
    """Price-level indices (and cost-level) at base volumes, per scenario and application."""
    out = {"A": {k: {"index_price": S.REPO_INDEX} for k in S.BASE}}
    for scn in ("B", "B_threaded", "C"):
        out[scn] = S.line_results(scn)["products"]
    out["C_wells_outsourced"] = {"wells": S.line_results("C", wells_inhouse=False)["products"]["wells"]}
    return out


# ------------------------------------------------------------------------------------------------ ice bank
def icebank(ix: dict) -> dict:
    """icebank_tea case A (100 MW AI data center, Fargo/Ellendale ND), ice only, median-year $/MWh."""
    _use("icebank_tea")
    from icebank_tea import run as R
    from icebank_tea.cases import CASES
    from icebank_tea.costs import CostInputs
    from icebank_tea.store import Physics
    from icebank_tea.weather import CLIMATES
    case, ci, years = CASES["A"], CostInputs(), 12
    t, load = R.series(case, years)
    b = R.bau(case, t, load, ci)
    designs, n_units = R.grid(False, case.heating), R.n_grid(b, False, case.heating)
    el = R.make_elec(case, t, load, ci)
    sim = R.simulate(designs, n_units, t, load, case.t_use_max, CLIMATES[case.climate].ground_c, Physics(),
                     partial_backup_w=0.3 * case.peak_w, el=el)
    variants = {"A": dict(index=S.REPO_INDEX),
                "B": dict(index=ix["B"]["icebank"]["index_price"], allowable_mpa=55.0),
                "C": dict(index=ix["C"]["icebank"]["index_price"], allowable_mpa=55.0)}   # 6061-T6 welded
    out = {}
    for scn, kw in variants.items():
        c = replace(ci, **kw)
        r = R.best(R.evaluate(case, designs, n_units, sim, c, b), "none")
        out[scn] = dict(usd_mwh=r["lcoc"], bau_usd_mwh=b["lcoc"], ratio=r["ratio"], unit_usd=r["unit_usd"],
                        n_units=r["n_units"], thermosiphon_usd_mwh=r["parts"]["thermosiphons"] / b["service_mwh"],
                        index=kw["index"])
    return out


# ------------------------------------------------------------------------------------------------- wells
@contextlib.contextmanager
def _aluminium_string(wb, ts_mod, yield_pa: float):
    """Al physics for the in-well string only (the existing steel casing keeps steel properties)."""
    al = {"STEEL_E": 68.9e9, "STEEL_NU": 0.33, "STEEL_RHO": 2700.0}
    old = {k: getattr(wb, k) for k in al}
    old_k = ts_mod.STEEL_K
    try:
        for k, v in al.items():
            setattr(wb, k, v)
        ts_mod.STEEL_K = 167.0   # 6061-T6 wall conduction
        yield
    finally:
        for k, v in old.items():
            setattr(wb, k, v)
        ts_mod.STEEL_K = old_k


def geowell(ix: dict) -> dict:
    """geowell_tea Case B (ND, guided return Ku <= 4.4, full coverage): $/MWh at NOAK and with all 4 levers."""
    _use("geowell_tea")
    from geowell_tea import costs, levers
    from geowell_tea import thermosiphon as ts_mod
    from geowell_tea import wellbore as wb
    from geowell_tea.optimize import ts_grid
    from geowell_tea.pipeline import _sim_settings, load_case, load_series, run_designs
    case = load_case(str(moonshot_dir() / "geowell_tea" / "configs" / "case_b_nd.yaml"))
    sim = _sim_settings(case)
    geo, well, surf = case.geology, case.well, case.surface
    L = load_series(case.load["peak_month_kW"] * 1e3, case.load["shape"], case.load["flh"], sim.years)
    p0, dist = dict(case.params), sim.distance_m
    base_idx, steel_raw = p0["ts_noak_index"], p0["steel_raw_per_kg"]

    def run(yield_pa=None):
        archs = ts_grid(geo, surf, ku_validated=4.4)
        if yield_pa is not None:
            for a in archs:
                a.ts = replace(a.ts, yield_pa=yield_pa)
        return run_designs(archs, geo, well, surf, ("fixed", L), sim)

    def headline(res, string_factor, other_factor):
        orig = costs._ts_items

        def patched(mode, q, p, items, peak_geo_kW, hp_modes, depth):
            arch, mult = orig(mode, q, p, items, peak_geo_kW, hp_modes, depth)
            if p.get("ts_cost_level") == "noak":
                arch["pressure_string"] *= string_factor
                arch["internals"] *= other_factor
                arch["condensate_guide"] *= other_factor
            return arch, mult
        costs._ts_items = patched
        try:
            vals = []
            for label, p in levers.lever_steps(p0):
                v, r = levers.best(res, p, dist, "T_", full_cover=True)
                vals.append((label, v, r))
        finally:
            costs._ts_items = orig
        noak, allv = vals[1], vals[4]
        r = noak[2]
        q = r.quantities if r is not None else {}
        return dict(noak_usd_mwh=noak[1], all_levers_usd_mwh=allv[1], feasible=r is not None,
                    design=f"{r.arch.arch_id}, T_top {r.arch.ts.T_top:.0f} C, {r.arch.ts.liquid_distribution}"
                    if r is not None else None,
                    wall_mm=q.get("string_wall_m", float("nan")) * 1e3, bore_mm=q.get("string_id_m", float("nan")) * 1e3,
                    string_kg=q.get("steel_kg", float("nan")))

    out = {"incumbent_usd_mwh": p0.get("incumbent_useful_cost")}
    res_steel = run()
    out["A"] = headline(res_steel, 1.0, 1.0)
    c_idx = ix["C"]["wells"]["index_price"]
    out["C"] = headline(res_steel, c_idx / base_idx, c_idx / base_idx)
    co = ix["C_wells_outsourced"]["wells"]["index_price"]
    out["C_wells_outsourced"] = headline(res_steel, co / base_idx, co / base_idx)
    for scn, y in (("B", 103e6), ("B_threaded", 276e6)):   # welded HAZ vs parent 6061-T6 yield
        bi = ix[scn]["wells"]["index_price"]
        with _aluminium_string(wb, ts_mod, y):
            res_al = run(y)
            walls = sorted({round(r.quantities.get("string_wall_m", 0) * 1e3, 1) for r in res_al})
            flags = sorted({f for r in res_al for f in r.flags if "collapse" in f})[:1]
            out[scn] = headline(res_al, bi * P.AL_US / (base_idx * steel_raw), bi / base_idx)
            out[scn]["walls_mm"] = walls
            out[scn]["status_counts"] = {s: sum(1 for r in res_al if r.status == s)
                                         for s in ("FEASIBLE", "UNVALIDATED", "INFEASIBLE")}
            out[scn]["collapse_flag"] = flags[0] if flags else ""
    return out


# -------------------------------------------------------------------------------------------- permafrost
def permafrost(ix: dict) -> dict:
    """permafrost_tea cases A-D: platform NOAK installed price per unit and 30-yr NPV ratios.
    A = repo (raw x 2.5 + $12/m coating, then +25% margin). B/C = factory cost-level index (coating included
    in the factory cost) then the same +25% margin, so the hardware is priced like every other line here."""
    _use("permafrost_tea")
    from permafrost_tea import model as M
    from permafrost_tea import run as R
    from permafrost_tea.cases import CASES
    c0, ph = M.Costs(), M.Physics()
    variants = {"A": c0,
                "B": replace(c0, index=ix["B"]["permafrost"]["index_cost"], coat_per_m=0.0),
                "C": replace(c0, index=ix["C"]["permafrost"]["index_cost"], coat_per_m=0.0)}
    out = {}
    for scn, c in variants.items():
        out[scn] = {}
        for key in CASES:
            rows = R.evaluate(key, c, ph)
            plat = next(r for r in rows if "Platform" in r["option"] and "NOAK" in r["option"])
            alt = min(r["npv"] for r in rows if "Platform" not in r["option"])
            out[scn][key] = dict(units=plat["units"], usd_per_unit=plat["capex"] / max(plat["units"], 1),
                                 hardware_per_unit=plat["items"].get("Thermosyphon hardware", 0) / max(plat["units"], 1),
                                 npv_ratio_vs_bau=plat["ratio"], npv_ratio_vs_best_alt=plat["npv"] / alt)
    return out


# ----------------------------------------------------------------------------------------------- glacier
GL_FIELD_JOINTS = 83          # 84 x 12 m segments per 1 km unit
GL_JOINT_USD = 150.0          # orbital FSW joint: consumables, NDT, equipment (geowell/permafrost_tea per-joint basis)
GL_LOGISTICS_USD_KG = 10.0    # deep-field Antarctic freight (trades.py assumption)
GL_UNITS_PER_KM2 = 60
GL_THWAITES_UNITS = 19_000


def glacier(ix: dict) -> dict:
    """Installed cost of a 1 km unit, ex-drilling: hardware price + 83 field joints + freight + NH3 charge."""
    raw_a = S.GLACIER_6063.raw_usd()                              # today's basis: 6063-T6 4.6 mm at index 2.5
    kg = {"A": S.GLACIER_6063.al_kg, "B": S.LINE_SETS["B"]["glacier"].al_kg, "C": GLACIER.al_kg}
    hw = {"A": S.REPO_INDEX * raw_a, "B": ix["B"]["glacier"]["price_usd"], "C": ix["C"]["glacier"]["price_usd"]}
    out = {}
    for scn in ("A", "B", "C"):
        fluid = GLACIER.fluid_kg_field * P.NH3
        unit = hw[scn] + GL_FIELD_JOINTS * GL_JOINT_USD + GL_LOGISTICS_USD_KG * (kg[scn] + GLACIER.fluid_kg_field) + fluid
        out[scn] = dict(hardware_usd=hw[scn], joints_usd=GL_FIELD_JOINTS * GL_JOINT_USD,
                        freight_usd=GL_LOGISTICS_USD_KG * (kg[scn] + GLACIER.fluid_kg_field), al_kg=kg[scn],
                        usd_per_unit=unit, usd_per_km2=unit * GL_UNITS_PER_KM2,
                        thwaites_usd=unit * GL_THWAITES_UNITS)
    return out


# ------------------------------------------------------------------------------------------------ space
# space_tea (outputs/two_designs.csv), base $500/kg launch. Loads: 100 kW (early demo, Suncatcher-class), 500 kW
# (next-generation satellite), 1 MW (upper-stage class, Stampede-like).
# 28 Nov 2026 layout: compute on the rim, spokes only (no hub radiator), vane count set by passive spin stability, hub radius
# optimised per load (1 MW: 9 m).
SPACE_A = {
    "high_spin": {"tubes_per_mw": 911, "our_scope_usd_kw_1mw": 586,
                  "installed_usd_kw": {"100 kW": 5389, "500 kW": 3645, "1 MW": 3566}},
    "low_spin": {"tubes_per_mw": 788, "our_scope_usd_kw_1mw": 613,
                 "installed_usd_kw": {"100 kW": 6051, "500 kW": 4320, "1 MW": 4186}},
}


def space(ix: dict) -> dict:
    """Space $/kW = space_tea figure + (scenario tube factory cost - the factory_tea pooled baseline) x tubes/kW."""
    from . import factory as F
    base_tube = F.scenario(S.BASE, pooled=True)["space"].total
    out = {"baseline_tube_usd": base_tube}
    for scn in ("A", "B", "C"):
        d_tube = 0.0 if scn == "A" else ix[scn]["space"]["factory_usd"] - base_tube
        out[scn] = {"delta_tube_usd": d_tube}
        for spin, a in SPACE_A.items():
            dk = d_tube * a["tubes_per_mw"] / 1000
            out[scn][spin] = {"our_scope_usd_kw_1mw": a["our_scope_usd_kw_1mw"] + dk,
                              **{k: v + dk for k, v in a["installed_usd_kw"].items()}}
    return out


# ------------------------------------------------------------------------------------------------ table
def table(ix, ib, gw, pf, gl, sp) -> list[dict]:
    rows = []

    def add(app, metric, a, b, c, unit, note=""):
        rows.append(dict(app=app, metric=metric, unit=unit, A=a, B=b, C=c,
                         C_vs_A=(c / a - 1) if (a and c and math.isfinite(a) and math.isfinite(c)) else float("nan"),
                         C_vs_B=(c / b - 1) if (b and c and math.isfinite(b) and math.isfinite(c)) else float("nan"),
                         note=note))
    add("icebank", "100 MW ND, ice only", ib["A"]["usd_mwh"], ib["B"]["usd_mwh"], ib["C"]["usd_mwh"], "$/MWh",
        f"chillers {ib['A']['bau_usd_mwh']:.0f}")
    add("wells", "Case B NOAK", gw["A"]["noak_usd_mwh"], gw["B"]["noak_usd_mwh"], gw["C"]["noak_usd_mwh"], "$/MWh",
        f"propane {gw['incumbent_usd_mwh']:.0f}; B threaded {gw['B_threaded']['noak_usd_mwh']:.1f}")
    add("wells", "Case B all 4 levers", gw["A"]["all_levers_usd_mwh"], gw["B"]["all_levers_usd_mwh"],
        gw["C"]["all_levers_usd_mwh"], "$/MWh", f"B threaded {gw['B_threaded']['all_levers_usd_mwh']:.1f}")
    for key, lab in (("A", "foundation thermopile"), ("C", "inclined (school)"), ("D", "road, sloped")):
        add("permafrost", f"case {key} {lab}, per unit", pf["A"][key]["usd_per_unit"], pf["B"][key]["usd_per_unit"],
            pf["C"][key]["usd_per_unit"], "$/unit installed",
            f"NPV ratio vs BAU {pf['A'][key]['npv_ratio_vs_bau']:.3f} / {pf['B'][key]['npv_ratio_vs_bau']:.3f} / "
            f"{pf['C'][key]['npv_ratio_vs_bau']:.3f}")
    add("glacier", "1 km unit, ex-drilling", gl["A"]["usd_per_unit"], gl["B"]["usd_per_unit"], gl["C"]["usd_per_unit"],
        "$/unit", "hardware + 83 FSW joints x $150 + $10/kg freight")
    add("glacier", "per km2 (60 units)", gl["A"]["usd_per_km2"], gl["B"]["usd_per_km2"], gl["C"]["usd_per_km2"], "$/km2")
    add("glacier", "Thwaites (~19,000 units)", gl["A"]["thwaites_usd"], gl["B"]["thwaites_usd"], gl["C"]["thwaites_usd"], "$")
    for anchor in ("100 kW", "500 kW", "1 MW"):
        add("space", f"{anchor}, installed (high spin)", sp["A"]["high_spin"][anchor], sp["B"]["high_spin"][anchor],
            sp["C"]["high_spin"][anchor], "$/kW",
            f"low spin {sp['A']['low_spin'][anchor]:.0f} / {sp['B']['low_spin'][anchor]:.0f} / {sp['C']['low_spin'][anchor]:.0f}")
    add("space", "our scope at 1 MW (high spin)", sp["A"]["high_spin"]["our_scope_usd_kw_1mw"],
        sp["B"]["high_spin"]["our_scope_usd_kw_1mw"], sp["C"]["high_spin"]["our_scope_usd_kw_1mw"], "$/kW")
    return rows


def _k(x: float) -> str:
    return f"${x / 1e3:,.1f}k"


def _pct(x: float) -> str:
    return "n/a" if not math.isfinite(x) else f"{100 * x:+.0f}%"


def section(ix, ib, gw, pf, gl, sp, lines_base, lines_near) -> str:
    """Markdown for RESULTS.md section C."""
    B, C, Ct = ix["B"], ix["C"], ix["B_threaded"]
    co = ix["C_wells_outsourced"]["wells"]
    L = ["## C. One aluminium line vs two lines (aluminium + steel)", "",
         "**A** = moonshot baseline: each TEA's own materials at its assumed index of 2.5 (a price: what the "
         "developer pays). **B** = one all-aluminium line, as slide 31 implies: 6061-T6 everywhere, the well string "
         "in aluminium sized for collapse (27.2 mm wall with fusion-welded joints, 75 t per well). **C** = two lines, "
         "each application on its most suitable material: aluminium line (6061-T6 for every aluminium product) "
         "and steel line (L80 well strings from bought plain-end seamless OCTG, finished "
         "in house). B and C come from the same bottom-up factory model, pooled per production line, plus a fixed "
         f"crew of ${S.LINE_STAFF_USD / 1e6:.1f}M/yr per line; indices are at price level (factory cost x 1.25 "
         "SG&A and margin), like the repo's 2.5. Base volumes. Only the factory-made items change in each "
         "application TEA (`factory_tea/src/factory_tea/app_bridges.py`, which imports the moonshot TEAs read-only).",
         "",
         "| App | Material A / B / C | C line | Index A / B / C | Headline | A | B | C | C vs A | C vs B |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    m = S.MATERIAL
    ice = lambda s_: f"{ib[s_]['usd_mwh']:.0f}"
    L.append(f"| Cold storage | {m['A']['icebank']} / {m['B']['icebank']} / {m['C']['icebank']} | Al | "
             f"2.50 / {B['icebank']['index_price']:.2f} / {C['icebank']['index_price']:.2f} | "
             f"100 MW ND, ice only, $/MWh (chillers {ib['A']['bau_usd_mwh']:.0f}) | {ice('A')} | {ice('B')} | {ice('C')} | "
             f"{_pct(ib['C']['usd_mwh'] / ib['A']['usd_mwh'] - 1)} | {_pct(ib['C']['usd_mwh'] / ib['B']['usd_mwh'] - 1)} |")
    for lab, key in (("NOAK", "noak_usd_mwh"), ("all 4 levers", "all_levers_usd_mwh")):
        L.append(f"| Wells | {m['A']['wells']} / {m['B']['wells']} / {m['C']['wells']} | steel | "
                 f"2.50 / {B['wells']['index_price']:.2f} (on Al) / {C['wells']['index_price']:.2f} | "
                 f"Case B {lab}, $/MWh (propane {gw['incumbent_usd_mwh']:.0f}) | {gw['A'][key]:.0f} | "
                 f"infeasible (threaded 11 mm Al: {gw['B_threaded'][key]:.0f}) | {gw['C'][key]:.0f} | "
                 f"{_pct(gw['C'][key] / gw['A'][key] - 1)} | {_pct(gw['C'][key] / gw['B_threaded'][key] - 1)} vs threaded |")
    for key, lab in (("A", "A foundations"), ("C", "C inclined (school)"), ("D", "D road, per unit")):
        a, b, c = (pf[s_][key] for s_ in ("A", "B", "C"))
        L.append(f"| Permafrost | {m['A']['permafrost']} / {m['B']['permafrost']} / {m['C']['permafrost']} | Al | "
                 f"2.50 (+$12/m coat, +25%) / {B['permafrost']['index_price']:.2f} / {C['permafrost']['index_price']:.2f} | "
                 f"case {lab}: installed $/unit (30-yr NPV / BAU) | {_k(a['usd_per_unit'])} ({a['npv_ratio_vs_bau']:.3f}) | "
                 f"{_k(b['usd_per_unit'])} ({b['npv_ratio_vs_bau']:.3f}) | {_k(c['usd_per_unit'])} ({c['npv_ratio_vs_bau']:.3f}) | "
                 f"{_pct(c['usd_per_unit'] / a['usd_per_unit'] - 1)} | {_pct(c['usd_per_unit'] / b['usd_per_unit'] - 1)} |")
    for lab, key, fmt in (("1 km unit, ex-drilling", "usd_per_unit", _k),
                          ("per km2 (60 units)", "usd_per_km2", lambda x: f"${x / 1e6:.2f}M"),
                          ("Thwaites (~19,000 units)", "thwaites_usd", lambda x: f"${x / 1e9:.2f}B")):
        L.append(f"| Glacier | {m['A']['glacier']} / {m['B']['glacier']} / {m['C']['glacier']} | Al | "
                 f"2.50 / {B['glacier']['index_price']:.2f} / {C['glacier']['index_price']:.2f} | {lab} | "
                 f"{fmt(gl['A'][key])} | {fmt(gl['B'][key])} | {fmt(gl['C'][key])} | "
                 f"{_pct(gl['C'][key] / gl['A'][key] - 1)} | {_pct(gl['C'][key] / gl['B'][key] - 1)} |")
    for anchor in ("100 kW", "500 kW", "1 MW"):
        a, b, c = (sp[s_]["high_spin"][anchor] for s_ in ("A", "B", "C"))
        lo = [sp[s_]["low_spin"][anchor] for s_ in ("A", "B", "C")]
        L.append(f"| In-space | 6061-T6 1.25 mm (all) | Al (cleanroom cell) | tube ${sp['baseline_tube_usd']:.0f} / "
                 f"${sp['baseline_tube_usd'] + sp['B']['delta_tube_usd']:.0f} / ${sp['baseline_tube_usd'] + sp['C']['delta_tube_usd']:.0f} | "
                 f"{anchor}, installed $/kW, high spin (low spin) | {a:,.0f} ({lo[0]:,.0f}) | {b:,.0f} ({lo[1]:,.0f}) | "
                 f"{c:,.0f} ({lo[2]:,.0f}) | {_pct(c / a - 1)} | {_pct(c / b - 1)} |")
    a, b, c = (sp[s_]["high_spin"]["our_scope_usd_kw_1mw"] for s_ in ("A", "B", "C"))
    L.append(f"| In-space | | | | our scope at 1 MW, $/kW (high spin) | {a:.0f} | {b:.0f} | {c:.0f} | {_pct(c / a - 1)} | {_pct(c / b - 1)} |")
    L += ["", "Basis notes: ice bank = icebank_tea case A, re-optimised on one simulation (C also uses the 6061-T6 "
          "welded allowable of 55 MPa, so the optimiser sees the 1.9 mm wall). Wells = geowell_tea Case B (Ku <= 4.4 "
          "guided return, full coverage); the index scales the string, internals and condensate guide only (surface "
          "condenser, safety system and coupling stay at 2.5). B re-runs the design search with aluminium string "
          f"physics: with welded joints all {gw['B']['status_counts']['INFEASIBLE']} designs fail "
          f"(\"{gw['B']['collapse_flag']}\"); a threaded 6061-T6 string with steel tool joints sizes at 11 mm "
          f"({gw['B_threaded']['string_kg'] / 1e3:.0f} t, {gw['B_threaded']['bore_mm']:.0f} mm bore) and is feasible but "
          "dearer. Permafrost = permafrost_tea cases A, C, D (platform NOAK capex / units; deck's $11.0k and $13.5k "
          "are cases A and C); B/C replace raw x 2.5 + $12/m coating with the factory cost-level index (coating "
          "included), then the same +25% margin. Glacier (no moonshot TEA) = hardware price + 83 orbital-FSW field "
          f"joints x ${GL_JOINT_USD:.0f} + ${GL_LOGISTICS_USD_KG:.0f}/kg deep-field freight + field NH3; excludes "
          "hot-water drilling, field crew and camp. In-space = space_tea (work/in-space @ d52cf5b, $500/kg launch) "
          "plus the scenario change in factory cost per tube x tubes per kW.", ""]
    L += ["### Factory capex and fixed cost: one line vs two", "",
          "| Volumes | Scenario | Line | Capex | of which press | Fixed cost/yr | of which line crew | Stations | Utilisation | Extrusion |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for lab, rows_ in (("base", lines_base), ("near-term", lines_near)):
        for r in rows_:
            if r["scenario"] in ("B", "B_toll_extrusion", "C", "C_wells_outsourced"):
                L.append(f"| {lab} | {r['scenario']} | {r['line']} | ${r['capex_musd']:.1f}M | ${r['capex_press_musd']:.1f}M | "
                         f"${r['fixed_musd_yr']:.2f}M | ${r['fixed_staff_musd_yr']:.2f}M | {r['stations_bought']} | "
                         f"{100 * r['utilisation']:.0f}% | {r['extrusion']} |")
    tb = {r["scenario"] + r["line"]: r for r in lines_base}
    two_capex = tb["Caluminium"]["capex_musd"] + tb["Csteel"]["capex_musd"]
    two_fixed = tb["Caluminium"]["fixed_musd_yr"] + tb["Csteel"]["fixed_musd_yr"]
    L += ["", f"At base volumes two lines cost ${two_capex:.1f}M and ${two_fixed:.2f}M/yr, against "
          f"${tb['B_toll_extrusionaluminium']['capex_musd']:.1f}M and ${tb['B_toll_extrusionaluminium']['fixed_musd_yr']:.2f}M/yr "
          "for one line on toll extrusion: the five well-cell stations are needed either way, so the second line "
          "adds only its crew. With 6061-T6 on both, B and C pool the same "
          f"{tb['Caluminium']['press_tube_t_yr']:,} t/yr of aluminium tube (B's aluminium well string is a toll-only section).", "",
          "**Steel line: always buy plain-end OCTG; buy the finishing too until ~200 wells/yr.** Seamless L80 is "
          "bought from a mill in every case: 50 wells/yr is ~2.9 kt/yr of pipe, a rounding error for a seamless mill. The finishing "
          f"stations then run at {100 * tb['Csteel']['utilisation']:.0f}%, so an in-house steel line prices strings at "
          f"{C['wells']['index_price']:.2f}x against {co['index_price']:.2f}x bought from an OCTG service yard "
          f"(Case B NOAK ${gw['C']['noak_usd_mwh']:.0f} vs ${gw['C_wells_outsourced']['noak_usd_mwh']:.0f}/MWh); the two "
          "meet at ~200 wells/yr. Until then the steel line is a supplier-quality team ($0.25M/yr) buying finished strings; "
          "the proprietary insulation and reflux internals could stay in house as a small cell (not costed separately).", "",
          "**Verdict.** " + VERDICT, ""]
    return "\n".join(L)


VERDICT = ("Two lines beat one because only steel keeps the well string feasible: an all-aluminium string fails "
           "collapse with fusion-welded joints, and a threaded one is ~18% dearer at NOAK. The second line costs only its "
           "~$0.9M/yr crew (capex ~$38M either way). With 6061-T6 on both set-ups every aluminium product costs the "
           "same (within 0.5%); against today's TEAs at 2.5x, 6061 cuts glacier installed cost 26%, ice-bank cooling 6% "
           "and permafrost 3%, and in-space is unchanged (+0.1%). Buy the steel finishing until ~200 wells/yr.")


def write_results_section(text: str) -> None:
    """Insert or replace section C in RESULTS.md (run.py also includes outputs/scenario_section.md)."""
    (OUT / "scenario_section.md").write_text(text + "\n")
    path = OUT.parent / "RESULTS.md"
    md = path.read_text()
    start = md.find("## C. One aluminium line vs two lines")
    if start >= 0:
        nxt = md.find("\n## ", start + 5)
        md = md[:start] + text + "\n" + (md[nxt + 1:] if nxt >= 0 else "")
    else:
        cut = md.find("## Charts")
        md = md[:cut] + text + "\n\n" + md[cut:] if cut >= 0 else md + "\n" + text + "\n"
    path.write_text(md)


def main() -> dict:
    OUT.mkdir(exist_ok=True)
    prod_b, lin_b = S.rows(None, "base")
    prod_n, lin_n = S.rows(S.NEAR_TERM, "near-term")
    for name, rows_ in (("scenario_products.csv", prod_b + prod_n), ("scenario_lines.csv", lin_b + lin_n)):
        with open(OUT / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows_[0]))
            w.writeheader()
            w.writerows(rows_)
    ix = scenario_indices()
    ib = icebank(ix)
    gw = geowell(ix)
    pf = permafrost(ix)
    gl = glacier(ix)
    sp = space(ix)
    rows = table(ix, ib, gw, pf, gl, sp)
    with open(OUT / "scenario_headlines.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    res = dict(indices=ix, icebank=ib, geowell=gw, permafrost=pf, glacier=gl, space=sp, table=rows,
               moonshot_dir=str(moonshot_dir()))
    (OUT / "scenario_headlines.json").write_text(json.dumps(res, indent=1, default=str))
    write_results_section(section(ix, ib, gw, pf, gl, sp, lin_b, lin_n))
    return res


if __name__ == "__main__":
    r = main()
    for row in r["table"]:
        print(row)
