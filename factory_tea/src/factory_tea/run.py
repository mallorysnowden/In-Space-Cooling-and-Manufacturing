"""Run every factory_tea analysis and write outputs/ (CSV, JSON, PNG) and RESULTS.md.

    PYTHONPATH=src python -m factory_tea.run
"""
from __future__ import annotations

import csv
import json
from dataclasses import replace
from pathlib import Path

from . import extrusion as X
from . import factory as F
from . import prices as P
from . import trades as T
from . import welding as W
from .products import APPS, LINES

ROOT = Path(__file__).resolve().parents[2]
TUBES_PER_MW = 911  # space_tea 28 Nov 2026 (floating hub, 9 m), 1 MW high spin at $500/kg (3 vanes, ~1.1 kW per tube; 772/MW at 500 kW)
OUT = ROOT / "outputs"


def _csv(name: str, rows: list[dict]) -> None:
    if not rows:
        return
    keys = list(rows[0].keys())
    for r in rows[1:]:
        keys += [k for k in r if k not in keys]
    with open(OUT / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def _md(rows: list[dict], cols: list[str] | None = None, fmt: dict | None = None) -> str:
    cols = cols or list(rows[0].keys())
    fmt = fmt or {}
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        cells = []
        for c in cols:
            v = r.get(c, "")
            cells.append(fmt[c](v) if c in fmt and v not in ("", None) else ("" if v is None else str(v)))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


# ----------------------------------------------------------------------------------------- index results
def index_summary() -> list[dict]:
    rows = []
    for k in APPS:
        ln = LINES[k]
        r = F.evaluate(k, ln.volume["base"])
        fprod, fnre = F.foak_index_with_nre(k)
        rows.append({
            "line": k, "unit": ln.unit, "base_units_per_yr": ln.volume["base"], "raw_usd": round(r.raw, 2),
            "factory_cost_usd": round(r.total, 2), "index_noak": round(r.index, 2),
            "index_low_volume": round(F.evaluate(k, ln.volume["low"]).index, 2),
            "index_high_volume": round(F.evaluate(k, ln.volume["high"]).index, 2),
            "index_noak_dedicated_alone": round(F.evaluate(k, ln.volume["base"], jobshop=False).index, 2),
            "index_foak_production": round(fprod, 2), "index_foak_incl_nre": round(fnre, 2),
            "price_level_index_plus_25pct": round(r.index * 1.25, 2), "extrusion": r.extrusion_mode,
        })
    return rows


def breakdown_rows() -> list[dict]:
    rows = []
    for k in APPS + ("space_ind",):
        r = F.evaluate(k, LINES[k].volume["base"])
        b = r.breakdown()
        rows.append({"line": k, **{c: round(v, 2) for c, v in b.items()}, "total": round(r.total, 2),
                     "index": round(r.index, 2), **{f"share_{c}": round(v / r.total, 3) for c, v in b.items()}})
    return rows


def volume_curves() -> list[dict]:
    rows = []
    mult = [0.01, 0.03, 0.1, 0.3, 1, 3, 10]
    for k in APPS:
        base = LINES[k].volume["base"]
        for m in mult:
            v = max(1, round(base * m))
            rows.append({"line": k, "units_per_yr": v, "x_base": m,
                         "index_jobshop_allowed": round(F.evaluate(k, v).index, 3),
                         "index_dedicated": round(F.evaluate(k, v, jobshop=False).index, 3)})
    return rows


def pooling_rows() -> list[dict]:
    base = {k: LINES[k].volume["base"] for k in APPS}
    near = {"icebank": 21_518, "wells": 10, "permafrost": 300, "glacier": 20, "space": 5_000}
    rows = []
    for label, mix in (("base volumes", base), ("near-term volumes", near)):
        for js in (False, True):
            alone = F.scenario(mix, pooled=False, jobshop=js)
            pooled = F.scenario(mix, pooled=True, jobshop=js)
            for k in mix:
                rows.append({"mix": label, "equipment": "job shops allowed" if js else "own dedicated stations only",
                             "line": k, "units_per_yr": mix[k], "index_alone": round(alone[k].index, 2),
                             "index_pooled": round(pooled[k].index, 2)})
    return rows


def sensitivity_rows(key: str = "icebank") -> list[dict]:
    v = LINES[key].volume["base"]
    base = F.evaluate(key, v).index
    cases = [
        ("Aluminium price (world $2.85 / US x1.2 $6.36)", dict(al_price=P.AL_WORLD), dict(al_price=P.AL_US * 1.2)),
        ("Volume (low / high scenario)", dict(volume=LINES[key].volume["low"]), dict(volume=LINES[key].volume["high"])),
        ("Labour $/h (35 / 65)", dict(plant=replace(P.Plant(), labor_usd_h=35)), dict(plant=replace(P.Plant(), labor_usd_h=65))),
        ("OEE (0.85 / 0.60)", dict(plant=replace(P.Plant(), oee=0.85)), dict(plant=replace(P.Plant(), oee=0.60))),
        ("Plant overhead (2% / 10%)", dict(plant=replace(P.Plant(), plant_overhead_frac=0.02)), dict(plant=replace(P.Plant(), plant_overhead_frac=0.10))),
        ("Own dedicated stations only", dict(), dict(jobshop=False)),
    ]
    rows = []
    for label, lo, hi in cases:
        def ix(kw):
            vol = kw.pop("volume", v)
            return F.evaluate(key, vol, **kw).index
        rows.append({"line": key, "input": label, "base": round(base, 2), "at_low": round(ix(dict(lo)), 2),
                     "at_high": round(ix(dict(hi)), 2)})
    # conversion fee and capex sensitivities need module-level overrides
    for label, attr, lo, hi in (("Toll extrusion conversion ($0.65 / $1.20 per lb)", "TOLL_CONVERSION", 0.65 / 0.4536, 1.20 / 0.4536),
                                ("Fin strip conversion ($0.70 / $1.60 per lb)", "STRIP_CONVERSION", 0.70 / 0.4536, 1.60 / 0.4536)):
        orig = getattr(P, attr)
        vals = []
        for val in (lo, hi):
            setattr(P, attr, val)
            vals.append(F.evaluate(key, v).index)
        setattr(P, attr, orig)
        rows.append({"line": key, "input": label, "base": round(base, 2), "at_low": round(vals[0], 2), "at_high": round(vals[1], 2)})
    orig = dict(F.STATIONS)
    vals = []
    for m in (0.5, 2.0):
        F.STATIONS.update({k: replace(s, capex=s.capex * m) for k, s in orig.items()})
        vals.append(F.evaluate(key, v).index)
        F.STATIONS.update(orig)
    rows.append({"line": key, "input": "Station capex (x0.5 / x2)", "base": round(base, 2), "at_low": round(vals[0], 2), "at_high": round(vals[1], 2)})
    for r in rows:
        r["swing"] = round(abs(r["at_high"] - r["at_low"]), 3)
    rows.sort(key=lambda r: -r["swing"])
    return rows


def interface_json(summary: list[dict], space: dict) -> dict:
    """The index file shared with the other Project Siphon worker and the moonshot TEAs."""
    pooled = {r["line"]: r["index_pooled"] for r in pooling_rows()
              if r["mix"] == "base volumes" and r["equipment"] == "job shops allowed"}
    lines = {}
    for r in summary:
        lines[r["line"]] = {k: r[k] for k in ("unit", "base_units_per_yr", "raw_usd", "factory_cost_usd", "index_noak",
                                              "index_low_volume", "index_high_volume", "index_foak_production",
                                              "index_foak_incl_nre", "price_level_index_plus_25pct")}
        lines[r["line"]]["index_noak_pooled_one_factory"] = pooled.get(r["line"])
    lines["space"].update({"usd_per_tube_flight_grade": space["flight_usd_per_tube"],
                           "usd_per_tube_industrial_grade": space["industrial_usd_per_tube"],
                           "flight_qa_premium_usd_per_tube": space["flight_premium_usd_per_tube"],
                           "flight_qa_premium_low_high_usd_per_tube": [100, 600],
                           "usd_per_kw_at_design_tubes_per_mw": space["usd_per_kw_at_design_tubes_per_mw"],
                           "note": f"Raw is ~${space['raw_usd_per_tube']}/tube: cost space hardware per tube, not as raw x index."})
    return {"version": "v1.1", "owner": "MANUFACTURING (factory_tea, work/manufacturing)",
            "definition": ("Factory-gate manufactured cost / raw-material cost (metal at US prices + factory-charged "
                           "fluid). Includes semis conversion, stations, labour, energy, consumables, scrap, 5% plant "
                           "overhead. Excludes SG&A + margin (+25% for a price), freight, installation, field joints "
                           "and field charging. Not invariant to metal price: at world Al ($2.85/kg) the same ice-bank "
                           "unit is ~2.3x."),
            "recommendation_for_moonshot": ("Aluminium lines: NOAK 1.6-1.8x cost-level (2.0-2.2x with SG&A+margin) "
                                            "when pooled; 2.5x is conservative. Wells (steel): 2.0-2.1x (2.5-2.6x "
                                            "price-level). FOAK incl. NRE 3.8-6.5x for low-volume first units."),
            "lines": lines}


# --------------------------------------------------------------------------------------------- charts
def _plt():
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        return plt
    except ImportError:
        return None


COLORS = {"icebank": "#2f6db5", "wells": "#7a5c3a", "permafrost": "#3a8f6b", "glacier": "#6aa8d8", "space": "#b5452f"}
LABELS = {"icebank": "Seasonal cold storage", "wells": "Geothermal wells (steel)", "permafrost": "Permafrost",
          "glacier": "Glacier", "space": "In-space (flight)"}


def charts(curves, extr, summary) -> list[str]:
    plt = _plt()
    if plt is None:
        return []
    made = []
    # index vs volume (terrestrial lines; space on its own axis because flight QA dominates)
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    for k in ("icebank", "wells", "permafrost", "glacier"):
        pts = [r for r in curves if r["line"] == k]
        ax.plot([r["x_base"] for r in pts], [r["index_jobshop_allowed"] for r in pts], "-o", color=COLORS[k], label=LABELS[k], ms=3)
        ax.plot([r["x_base"] for r in pts], [r["index_dedicated"] for r in pts], ":", color=COLORS[k], lw=1)
    ax.axhline(2.5, color="black", lw=0.8, ls="--")
    ax.text(0.011, 2.55, "repo NOAK assumption 2.5x", fontsize=8)
    ax.axhline(3.5, color="grey", lw=0.8, ls="--")
    ax.text(0.011, 3.55, "repo FOAK 3.5x", fontsize=8, color="grey")
    ax.set_xscale("log")
    ax.set_ylim(1, 6)
    ax.set_xlabel("Annual volume / base-case volume")
    ax.set_ylabel("Finished / raw-material cost")
    ax.set_title("NOAK factory index vs volume (solid: job shops allowed; dotted: own stations only)", fontsize=9)
    ax.legend(fontsize=8, frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "fig_index_vs_volume.png", dpi=160)
    plt.close(fig)
    made.append("fig_index_vs_volume.png")
    # make vs buy
    fig, ax = plt.subplots(figsize=(6.5, 3.6))
    xs = [r["tonnes_per_yr"] for r in extr["curve"]]
    ax.plot(xs, [r["inhouse_usd_kg"] for r in extr["curve"]], "-o", color="#2f6db5", ms=3, label="In-house press line")
    ax.axhline(extr["toll_usd_kg"], color="#b5452f", label="Toll extrusion (billet upcharge + conversion)")
    ax.axvline(extr["breakeven_t"], color="grey", ls=":")
    ax.text(extr["breakeven_t"] * 1.05, 4.2, f"breakeven ~{extr['breakeven_t']:,} t/yr", fontsize=8)
    for p in extr["pooled"]:
        ax.axvline(p["al_tube_tonnes_per_yr"], color="#3a8f6b", lw=0.6)
    ax.set_xscale("log")
    ax.set_ylim(0, 6)
    ax.set_xlabel("Aluminium tube, t/yr (green: near-term, base, high mixes)")
    ax.set_ylabel("$/kg above metal")
    ax.legend(fontsize=8, frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "fig_extrusion_make_buy.png", dpi=160)
    plt.close(fig)
    made.append("fig_extrusion_make_buy.png")
    # cost breakdown per line (shares)
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    parts = ["raw", "semis", "capital", "labor", "energy", "consumables", "scrap", "overhead"]
    pal = ["#9aa5b1", "#2f6db5", "#6aa8d8", "#3a8f6b", "#d6b656", "#b5452f", "#7a5c3a", "#555555"]
    rows = breakdown_rows()
    for i, r in enumerate(rows):
        left = 0.0
        for j, c in enumerate(parts):
            ax.barh(i, r[c] / r["raw"], left=left, color=pal[j], label=c if i == 0 else None)
            left += r[c] / r["raw"]
    ax.set_yticks(range(len(rows)), [r["line"] for r in rows], fontsize=8)
    ax.axvline(2.5, color="black", lw=0.8, ls="--")
    ax.set_xlabel("Cost / raw-material cost")
    ax.set_xlim(0, 16)
    ax.legend(fontsize=7, ncol=4, frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(OUT / "fig_index_breakdown.png", dpi=160)
    plt.close(fig)
    made.append("fig_index_breakdown.png")
    return made


# ---------------------------------------------------------------------------------------------- main
def main() -> dict:
    OUT.mkdir(exist_ok=True)
    summary = index_summary()
    _csv("index_summary.csv", summary)
    bd = breakdown_rows()
    _csv("index_breakdown.csv", bd)
    curves = volume_curves()
    _csv("index_vs_volume.csv", curves)
    pool = pooling_rows()
    _csv("pooling.csv", pool)
    sens = {k: sensitivity_rows(k) for k in ("icebank", "glacier", "space")}
    _csv("sensitivity.csv", [r for v in sens.values() for r in v])
    common = T.commonality_rows()
    _csv("trade1_commonality.csv", common)
    mats = [r for app in APPS for r in T.material_trade(app)]
    _csv("trade2_materials.csv", mats)
    extr = T.extrusion_trade()
    _csv("trade3_extrusion_curve.csv", extr["curve"])
    _csv("trade3_extrusion_pooled.csv", extr["pooled"])
    fluids = T.fluid_trade()
    _csv("trade4_fluids.csv", fluids)
    ff = T.factory_field_rows()
    _csv("trade5_factory_field.csv", ff)
    glp = T.glacier_programme()
    tech = T.technique_rows()
    _csv("trade6_techniques.csv", tech)
    _csv("trade6_field_welding.csv", W.ATTRIBUTES)
    joints = [{"app": k, **{kk: vv for kk, vv in v.items()}} for k, v in W.JOINT_TYPES.items()]
    _csv("trade6_field_joints.csv", joints)
    space = {"flight_usd_per_tube": round(F.evaluate("space", 50_000).total),
             "industrial_usd_per_tube": round(F.evaluate("space_ind", 50_000).total)}
    space["flight_premium_usd_per_tube"] = space["flight_usd_per_tube"] - space["industrial_usd_per_tube"]
    space["raw_usd_per_tube"] = round(F.evaluate("space", 50_000).raw, 1)
    space["tubes_per_mw"] = TUBES_PER_MW
    space["usd_per_kw_at_design_tubes_per_mw"] = round(space["flight_usd_per_tube"] * TUBES_PER_MW / 1000)
    # ice-bank alloy lever: 6061-T6 at the pressure-set wall
    from .materials import ALLOYS
    from .mechanics import mass_per_m
    rows = {r["alloy"]: r for r in T.material_trade("icebank")}
    kg63 = mass_per_m(0.080, rows["6063-T6"]["wall_mm"] / 1000, 2700) * 12      # today's icebank_tea alloy
    lever_kg = mass_per_m(0.080, rows["6061-T6"]["wall_mm"] / 1000, 2700) * 12  # factory alloy (base since 2026-11-28)
    lever = {"tube_kg_6063": round(kg63, 2), "tube_kg_6061": round(lever_kg, 2),
             "raw_saving_usd": round((kg63 - lever_kg) * P.AL_US, 2),
             "cost_saving_usd": round((kg63 - lever_kg) * (P.AL_US + X.toll_usd_kg()) - lever_kg * 0.30, 2)}
    results = {"index_summary": summary, "space": space, "extrusion": {"breakeven_t": extr["breakeven_t"],
               "pooled": extr["pooled"]}, "glacier_programme": glp, "icebank_alloy_lever": lever,
               "material_recommendation": {k: v[0] for k, v in T.RECOMMENDED_MATERIAL.items()},
               "fluid_verdict": T.FLUID_VERDICT}
    (OUT / "results.json").write_text(json.dumps(results, indent=1))
    (OUT / "finished_raw_index.json").write_text(json.dumps(interface_json(summary, space), indent=1))
    figs = charts(curves, extr, summary)
    write_results_md(summary, bd, pool, sens, common, mats, extr, fluids, ff, glp, tech, joints, space, lever, figs)
    return results


def write_results_md(summary, bd, pool, sens, common, mats, extr, fluids, ff, glp, tech, joints, space, lever, figs):
    L = ["# factory_tea: results", "",
         "Generated by `PYTHONPATH=src python -m factory_tea.run`. Real 2026 USD. **Index = factory-gate manufactured "
         "cost / raw-material cost** (metal at US prices + factory-charged fluid). It includes semi-finished conversion, "
         "stations, labour, energy, consumables, scrap and 5% plant overhead, and excludes SG&A and margin (+25% for a price), "
         "freight, installation and field joints. Read `MODEL_LIMITATIONS.md` before quoting a number.", "",
         "## B. Derived finished/raw index vs the repo's 2.5x (2-3.5x), FOAK 3.5x", "",
         _md(summary, ["line", "base_units_per_yr", "raw_usd", "factory_cost_usd", "index_noak", "index_low_volume",
                       "index_high_volume", "index_noak_dedicated_alone", "index_foak_production", "index_foak_incl_nre",
                       "price_level_index_plus_25pct"]), "",
         f"Space: raw is ~${space['raw_usd_per_tube']} per tube, so the index is not a useful form. Use **${space['flight_usd_per_tube']} per tube** "
         f"flight grade (industrial-grade equivalent ${space['industrial_usd_per_tube']}; flight premium "
         f"${space['flight_premium_usd_per_tube']}), about ${space['usd_per_kw_at_design_tubes_per_mw']}/kW at {TUBES_PER_MW} tubes/MW "
         "(space_product_spec.json v1.0.1).", "",
         "### Where the money goes (base volume, $ per unit)", "",
         _md(bd, ["line", "raw", "semis", "capital", "labor", "energy", "consumables", "scrap", "overhead", "total", "index"]), "",
         "### Pooling (\"one factory\")", "",
         _md(pool, ["mix", "equipment", "line", "units_per_yr", "index_alone", "index_pooled"]), "",
         "### Sensitivities (index at low / high input)", ""]
    for k, rows in sens.items():
        L += [f"**{k}**", "", _md(rows, ["input", "base", "at_low", "at_high"]), ""]
    L += ["## A1. Common vs unique", "", _md(common), "",
          "## A2. Material selection (NH3; wall, mass, and $/m of tube and delivered)", "",
          _md(mats, ["app", "alloy", "joint basis", "wall_mm", "governs", "kg_per_m", "tube_usd_per_m",
                     "logistics_usd_per_m", "delivered_usd_per_m", "passes_screens", "screen_notes", "recommended"]), "",
          "Recommendations:", ""]
    L += [f"- **{T.APP[k]['name']}:** {v[0]}. {v[1]}" for k, v in T.RECOMMENDED_MATERIAL.items()]
    L += ["", f"Ice-bank alloy lever: 6061-T6 at the pressure-set wall cuts tube aluminium from {lever['tube_kg_6063']} to "
          f"{lever['tube_kg_6061']} kg per unit, ~${lever['cost_saving_usd']} per unit at bought-tube prices.", "",
          "## A3. Extrusion: in-house vs toll", "",
          f"Toll = billet upcharge + conversion = **${extr['toll_usd_kg']}/kg above metal**. One in-house 7-8 inch line "
          f"($18M, 8,000 t/yr) breaks even at **~{extr['breakeven_t']:,} t/yr** of tube.", "",
          _md(extr["pooled"]), "", _md(extr["curve"]), "",
          "## A4. Ammonia vs CO2", "",
          _md(fluids, ["app", "fluid", "condenses at t_op_max", "psat_at_t_op_max_mpa", "design_p_code_mpa",
                       "design_p_charge_limited_mpa", "al_alloy", "al_wall_mm", "steel_alloy", "steel_wall_mm",
                       "charge_kg_per_unit"]), ""]
    L += [f"- **{T.APP[k]['name']}:** {v}" for k, v in T.FLUID_VERDICT.items()]
    L += ["", "## A5. Factory vs field", "", _md(ff), "",
          f"Glacier programme (19,000 x 1 km units): **{glp['joints_total']:,} field joints**, ~{glp['station_hours_per_unit']} "
          f"station-hours per unit incl. lowering, ~{glp['station_seasons']} station-seasons (90 days x 20 h): "
          f"~{glp['stations_for_10_seasons']} orbital-FSW stations working 10 seasons.", "",
          "## A6. Technique per process step", "", _md(tech), "",
          "### Field welding (limited to orbital TIG, orbital FSW, orbital laser)", "", _md(W.ATTRIBUTES), "",
          _md(joints, ["app", "desc", "orbital TIG", "orbital FSW", "orbital laser", "recommend", "why"]), "",
          "Minutes per joint = weld + set-up + PAUT (lowering excluded); blank = not applicable.", ""]
    sc = OUT / "scenario_section.md"   # written by app_bridges.py (needs the moonshot TEAs)
    if sc.exists():
        L += [sc.read_text().rstrip(), ""]
    if figs:
        L += ["## Charts", ""] + [f"![{f}](outputs/{f})" for f in figs]
    (ROOT / "RESULTS.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    res = main()
    print(json.dumps({k: res[k] for k in ("space", "extrusion", "glacier_programme", "icebank_alloy_lever")}, indent=1))
    for r in res["index_summary"]:
        print(r["line"], r["index_noak"], r["index_foak_production"], r["index_foak_incl_nre"])
