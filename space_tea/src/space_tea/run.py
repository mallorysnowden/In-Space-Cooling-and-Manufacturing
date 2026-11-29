"""Run the in-space radiator trade and write every output to space_tea/outputs/.

    PYTHONPATH=src python -m space_tea.run            # full run (~45 min with the tornado: the hub radius is optimised per case)
    PYTHONPATH=src python -m space_tea.run --quick    # skip the tornado
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from dataclasses import replace
from pathlib import Path

from .architectures import ARCH_NAMES, ARCHS
from .cases import CASES, LAUNCH_MARKS, LAUNCH_SWEEP, PARAMS, STARMIND_AI1, base_values
from . import envelope

OUT = Path(__file__).resolve().parents[2] / "outputs"
SCALAR_KEYS = ("arch", "mode", "area_m2", "t_rad_mean_c", "q_w_m2", "areal_kg_m2", "kg_per_kw", "total_kg", "hw_usd_per_kw",
               "usd_per_kw", "pump_kw", "pump_frac", "independent_units", "capacity_lost_eol", "pitch_m", "fin_mm", "tube_od_mm",
               "wall_mm", "tube_id_mm", "t_sat_c", "n_tubes", "kw_per_tube", "rpm", "rim_radius_m", "a_evap_g", "a_rim_g", "a_inner_g", "coriolis_ratio",
               "centrifugal_head_kpa", "condenser_branches", "q_abs_w_m2", "usd_per_tube_flight", "rack_layout",
               "n_vanes", "vane_height_m", "view_spoke", "view_hub", "area_spoke_m2", "area_hub_m2", "hub_hp_len_m", "hub_share",
               "t_hub_c", "inertia_ratio", "hub_radius_m")


def run_all(v, mode="direct", launch=None) -> dict:
    return {ck: {ak: f(c, v, mode, launch) for ak, f in ARCHS.items()} for ck, c in CASES.items()}


def ratio_ts(res: dict) -> float:
    """Spun thermosiphon installed $/kW divided by the better non-spun option (nan if no feasible spun design)."""
    if res["spun_ts"] is None:
        return float("nan")
    return res["spun_ts"]["usd_per_kw"] / min(res["pumped_loop"]["usd_per_kw"], res["lhp"]["usd_per_kw"])


def _csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def _r(x, n=4):
    return round(float(x), n) if isinstance(x, (int, float)) and not isinstance(x, bool) else x


def calibrate_starmind(v) -> dict:
    """IT-coolant return temperature at which the pumped loop needs exactly 110 m2 (Starmind AI1 early spec)."""
    out = {}
    for label, q in (("150 kW peak", 150.0), ("120 kW average", 120.0)):
        case = replace(STARMIND_AI1, q_design_kw=q)
        lo, hi = 40.0, 130.0
        for _ in range(30):
            mid = (lo + hi) / 2
            a = ARCHS["pumped_loop"](case, {**v, "it.t_return_c": mid})["area_m2"]
            lo, hi = (mid, hi) if a > 110.0 else (lo, mid)
        r = ARCHS["pumped_loop"](case, {**v, "it.t_return_c": hi})
        out[label] = dict(it_return_c=hi, radiator_mean_c=r["t_rad_mean_c"], area_m2=r["area_m2"],
                          area_at_base_boundary_m2=ARCHS["pumped_loop"](case, v)["area_m2"])
    out["note"] = ("SpaceX published 110 m2 of liquid radiators for the 120/150 kW AI1. The model matches that only with radiators near the "
                   "temperatures above, so the base IT boundary (70 degC return) is on the cool side of what SpaceX implies.")
    return out


SCENARIOS = {
    "base (chips boil/heat the radiator fluid directly, 70/60 degC equivalent)": {},
    "interface heat exchanger (CDU) for every option": {"_mode": "cdu"},
    "spokes only (no hub radiator)": {"ts.hub_radiator": 0},
    "earlier layout: compute at hub, CDU, spokes only (stability check off)": {"_mode": "cdu", "ts.compute_on_rim": 0, "ts.hub_radiator": 0,
                                                                              "spin.min_inertia_ratio": 0.0},
    "terrestrial-class coolant (55/45 degC)": {"it.t_return_c": 55.0},
    "hot coolant (80/70 degC)": {"it.t_return_c": 80.0},
    "lighter panels (struct 0.5, deploy 15%)": {"panel.struct_kg_m2_fixed": 0.5, "panel.struct_kg_m2_spun": 0.35,
                                                 "panel.deploy_frac_fixed": 0.15, "panel.deploy_frac_spun": 0.12},
    "10 kW loop heat pipes": {"lhp.q_max_kw": 10.0},
    "3x MMOD flux": {"mmod.flux_0p3mm": 1e-2},
    "spin cap 1.0 g": {"ts.a_rim_max_g": 1.0},
    "no despun optics needed": {"spin.fso_kg_per_terminal": 0.0, "spin.fso_usd_per_terminal": 0.0},
}


def scenarios(v) -> list[dict]:
    rows = []
    for name, ov in SCENARIOS.items():
        ov = dict(ov)
        mode = ov.pop("_mode", "direct")
        res = run_all({**v, **ov}, mode)
        for ck, r in res.items():
            ok = all(r[ak] is not None for ak in ARCHS)
            rows.append({"scenario": name, "case": ck,
                         **{f"{ak}_usd_per_kw": (round(r[ak]["usd_per_kw"]) if r[ak] else "infeasible") for ak in ARCHS},
                         **{f"{ak}_kg_per_kw": (round(r[ak]["kg_per_kw"], 2) if r[ak] else "") for ak in ARCHS},
                         "ts_n_vanes": r["spun_ts"]["n_vanes"] if r["spun_ts"] else "",
                         "ts_view_spoke": round(r["spun_ts"]["view_spoke"], 3) if r["spun_ts"] else "",
                         "ts_vs_best_alternative": round(ratio_ts(r), 3) if ok else ""})
    return rows


def launch_sweep(v) -> list[dict]:
    rows = []
    for L in LAUNCH_SWEEP:
        res = run_all(v, "direct", L)
        for ck, r in res.items():
            rows.append({"launch_usd_per_kg": L, "case": ck, **{f"{ak}_usd_per_kw": round(r[ak]["usd_per_kw"]) for ak in ARCHS},
                         "ts_vs_best_alternative": round(ratio_ts(r), 3)})
    return rows


# Inputs that move the hub-radius choice itself: re-optimise the hub for these. For every other input the hub radius is
# held at each case's base optimum (re-optimising it for ~45 inputs x 2 x 3 cases would take hours; the effect is second order).
HUB_KEYS = ("ts.hub_radius_max_m", "spin.standoff_kg_m2", "ts.a_rim_max_g", "spin.min_inertia_ratio")


def tornado(v) -> list[dict]:
    res0 = run_all(v)
    base = {ck: ratio_ts(r) for ck, r in res0.items()}
    hub = {ck: r["spun_ts"]["hub_radius_m"] for ck, r in res0.items()}

    def ratio(ck, vv):
        c = CASES[ck]
        r = {ak: f(c, vv) for ak, f in ARCHS.items()}
        return ratio_ts(r)

    rows = []
    for key, p in PARAMS.items():
        if p.low is None or p.high is None:
            continue
        out = {}
        for ck in CASES:
            fixed = {} if key in HUB_KEYS else {"ts.hub_radius_float": 0, "ts.hub_radius_m": hub[ck]}
            out[ck] = (ratio(ck, {**v, **fixed, key: p.low}), ratio(ck, {**v, **fixed, key: p.high}))
        for ck in CASES:
            lo, hi = out[ck]
            rows.append({"case": ck, "input": key, "low": p.low, "high": p.high, "ratio_base": round(base[ck], 3),
                         "ratio_at_low": round(lo, 3), "ratio_at_high": round(hi, 3), "swing": round(abs(hi - lo), 3),
                         "hub_radius_m": "re-optimised" if key in HUB_KEYS else hub[ck]})
    rows.sort(key=lambda r: (r["case"], -r["swing"]))
    return rows


def spin_rate_trade(v) -> list[dict]:
    """How much the spin rate (rim acceleration cap) and hub radius cost in mass and $/kW (1 MW and 500 kW cases)."""
    rows = []
    for ck in ("mid500", "stampede"):
        best_alt = min(ARCHS["pumped_loop"](CASES[ck], v)["usd_per_kw"], ARCHS["lhp"](CASES[ck], v)["usd_per_kw"])
        for hub in (2.0, 5.0, 10.0):
            for cap in (0.1, 0.2, 0.5, 1.0):
                r = ARCHS["spun_ts"](CASES[ck], {**v, "ts.a_rim_max_g": cap, "ts.hub_radius_m": hub, "ts.hub_radius_float": 0})
                row = {"case": ck, "hub_radius_m": hub, "rim_cap_g": cap}
                if r is None:
                    rows.append({**row, "feasible": False})
                    continue
                rows.append({**row, "feasible": True, "tube_od_mm": r["tube_od_mm"], "rpm": round(r["rpm"], 2),
                             "a_evap_g": round(r["a_evap_g"], 3), "a_inner_g": round(r["a_inner_g"], 3), "n_tubes": r["n_tubes"],
                             "kg_per_kw": round(r["kg_per_kw"], 2), "hw_usd_per_kw": round(r["hw_usd_per_kw"]),
                             "usd_per_kw": round(r["usd_per_kw"]), "vs_best_alternative": round(r["usd_per_kw"] / best_alt, 3)})
    return rows


# ------------------------------------------------------------------ two spin designs (bounds)
# HIGH-SPIN is the base-case optimum (rim <= 0.5 g). LOW-SPIN keeps the whole spoke inside slide 26's 0.02-0.1 g regime
# (rim capped at 0.1 g). Since 28 Nov 2026 (night) the hub radius floats for both (best foot forward per power level). Both are re-optimised (tube OD, pitch, fin) for each case and launch price.
DESIGNS = {
    "high_spin": {"label": "High spin (base)", "ts.a_rim_max_g": 0.5},
    "low_spin": {"label": "Low spin (slide-26 regime)", "ts.a_rim_max_g": 0.1},
}
DESIGN_LAUNCH = (100, 200, 500, 3600)   # $/kg: Starship target, Suncatcher threshold, base, Falcon 9 (TechCrunch)
TEA_CLASS = {"stampede": "mw", "mid500": "mid", "suncatcher": "rack"}


def _design_overrides(name: str) -> dict:
    return {k: x for k, x in DESIGNS[name].items() if k != "label"}


def two_designs(v) -> list[dict]:
    """Both spin designs x three anchors x launch prices, with the ratio to the better non-spun option."""
    rows = []
    for L in DESIGN_LAUNCH:
        for ck, case in CASES.items():
            best_alt = min(ARCHS["pumped_loop"](case, v, "direct", L)["usd_per_kw"], ARCHS["lhp"](case, v, "direct", L)["usd_per_kw"])
            for dn in DESIGNS:
                r = ARCHS["spun_ts"](case, {**v, **_design_overrides(dn)}, "direct", L)
                rows.append({"design": dn, "launch_usd_per_kg": L, "case": ck, "design_kw": case.q_design_kw,
                             "rpm": round(r["rpm"], 2), "inboard_radius_m": r["hub_radius_m"],
                             "rim_radius_m": round(r["rim_radius_m"], 2), "a_evap_g": round(r["a_evap_g"], 3),
                             "a_inboard_g": round(r["a_inner_g"], 3), "a_rim_g": round(r["a_rim_g"], 3),
                             "tube_od_mm": r["tube_od_mm"], "wall_mm": r["wall_mm"], "tube_id_mm": round(r["tube_id_mm"], 2),
                             "pitch_m": r["pitch_m"], "fin_mm": r["fin_mm"], "kw_per_tube": round(r["kw_per_tube"], 3),
                             "n_tubes": r["n_tubes"], "tubes_per_mw": round(r["n_tubes"] / (case.q_design_kw / 1e3)),
                             "n_vanes": r["n_vanes"], "vane_height_m": round(r["vane_height_m"], 1), "view_spoke": round(r["view_spoke"], 3),
                             "hub_share": round(r["hub_share"], 3), "inertia_ratio": round(r["inertia_ratio"], 2),
                             "usd_per_tube_flight": round(r["usd_per_tube_flight"]), "kg_per_kw": round(r["kg_per_kw"], 2),
                             "hw_usd_per_kw": round(r["hw_usd_per_kw"]), "installed_usd_per_kw": round(r["usd_per_kw"]),
                             "best_alternative_usd_per_kw": round(best_alt), "vs_best_alternative": round(r["usd_per_kw"] / best_alt, 3)})
    return rows


def tea_trade_values(v, design: str) -> dict:
    """Per-kW inputs the business TEA (tea/space_radiators.py) takes from the trade, at the base launch price."""
    out = {}
    for ck, cls in TEA_CLASS.items():
        r = ARCHS["spun_ts"](CASES[ck], {**v, **_design_overrides(design)})
        c, kw = r["cost"], CASES[ck].q_design_kw
        ours = sum(c.get(k, 0.0) for k in ("tubes_and_fins", "flight_qa", "coating_structure", "hub_radiator", "evaporator_interface",
                                             "rim_hx", "it_coolant_to_rim"))
        out[f"trade.ours_cost_{cls}"] = round(ours / kw)
        out[f"trade.ours_extra_{cls}"] = round(sum(c.get(k, 0.0) for k in ("spin_systems", "solar_for_pumps", "rim_power")) / kw)
        out[f"trade.ours_kg_{cls}"] = round(r["kg_per_kw"], 2)
        if cls == "mw":
            out["cost.share_hardware"] = round((c["tubes_and_fins"] + c["coating_structure"] + c.get("hub_radiator", 0.0)) / ours, 3)
            out["cost.share_qa"] = round(c["flight_qa"] / ours, 3)
            out["cost.share_integration"] = round(1 - out["cost.share_hardware"] - out["cost.share_qa"], 3)
    return out


def tea_alt_values(v) -> dict:
    """Per-kW incumbent inputs for the business TEA (pumped loop and loop heat pipes, base mode, base launch price)."""
    out = {}
    for ck, cls in TEA_CLASS.items():
        kw = CASES[ck].q_design_kw
        pl, lh = ARCHS["pumped_loop"](CASES[ck], v), ARCHS["lhp"](CASES[ck], v)
        out[f"trade.pl_cost_{cls}"] = round((pl["hardware_usd"] - pl["cost"]["solar_for_pumps"]) / kw)
        out[f"trade.pl_kg_{cls}"] = round(pl["kg_per_kw"], 2)
        out[f"trade.lhp_kg_{cls}"] = round(lh["kg_per_kw"], 2)
        if cls == "mw":
            out["trade.pl_extra"] = round(pl["cost"]["solar_for_pumps"] / kw)
            out["trade.lhp_cost"] = round(lh["hardware_usd"] / kw)
    return out


def _patch_toml(text: str, base: dict, vals: dict, tag: str) -> str:
    import re
    for key, new in vals.items():
        sec, name = key.split(".", 1)
        spec = base[sec][name]
        scale = new / spec["base"] if spec["base"] else 1.0
        block = re.search(rf"^\[{re.escape(key)}\]\n(.*?)(?=^\[|\Z)", text, re.S | re.M)
        body = block.group(1)
        nb = re.sub(r"^base = .*$", f"base = {new:g}", body, flags=re.M)
        for bound in ("low", "high"):
            if bound in spec:
                x = spec[bound] * scale
                nb = re.sub(rf"^{bound} = .*$", f"{bound} = {round(x) if abs(x) >= 100 else round(x, 2):g}", nb, flags=re.M)
        nb = re.sub(r'^source = "(.*?)( \[[^\]]*space_tea[^\]]*\])?"$', lambda m: f'source = "{m.group(1)} [{tag}]"', nb, flags=re.M)
        text = text[:block.start(1)] + nb + text[block.end(1):]
    return text


def update_base_inputs(v, base_toml: Path) -> dict:
    """Write the high-spin design and incumbent values from this trade into the business-TEA base inputs file."""
    import tomllib
    vals = {**tea_trade_values(v, "high_spin"), **tea_alt_values(v)}
    text = base_toml.read_text()
    base_toml.write_text(_patch_toml(text, tomllib.loads(text), vals, "space_tea 28 Nov 2026 layout"))
    return vals


def write_design_inputs(v, design: str, base_toml: Path, out_toml: Path) -> dict:
    """Copy the business-TEA inputs file with the trade-derived values for `design` (ranges scaled with the base)."""
    import tomllib
    vals = tea_trade_values(v, design)
    text = base_toml.read_text()
    text = _patch_toml(text, tomllib.loads(text), vals, f"{DESIGNS[design]['label']}: space_tea two_designs")
    header = (f"# GENERATED by `PYTHONPATH=src python -m space_tea.run --two-designs` from inputs/space_radiators.toml:\n"
              f"# {DESIGNS[design]['label']} spun-thermosiphon design (hub radius optimised per class, rim <= "
              f"{DESIGNS[design]['ts.a_rim_max_g']:g} g). Only the trade-derived per-kW values differ from the base file.\n")
    out_toml.write_text(header + text)
    return vals


def run_two_designs(v) -> list[dict]:
    rows = two_designs(v)
    _csv(OUT / "two_designs.csv", rows)
    root = Path(__file__).resolve().parents[3]
    update_base_inputs(v, root / "inputs" / "space_radiators.toml")
    vals = write_design_inputs(v, "low_spin", root / "inputs" / "space_radiators.toml", root / "inputs" / "space_radiators_lowspin.toml")
    # bounding case: the cheaper design per vehicle class (at $500/kg, 1 MW low spin vs high spin elsewhere)
    hi_vals = tea_trade_values(v, "high_spin")
    two = {(r["design"], r["case"]): r["installed_usd_per_kw"] for r in rows if r["launch_usd_per_kg"] == 500}
    best_vals = {}
    for ck, cls in TEA_CLASS.items():
        src = vals if two[("low_spin", ck)] < two[("high_spin", ck)] else hi_vals
        for k in (f"trade.ours_cost_{cls}", f"trade.ours_extra_{cls}", f"trade.ours_kg_{cls}"):
            best_vals[k] = src[k]
    import tomllib
    base_text = (root / "inputs" / "space_radiators.toml").read_text()
    (root / "inputs" / "space_radiators_best_per_class.toml").write_text(
        "# GENERATED by space_tea.run --two-designs: the cheaper spin design for each vehicle class at $500/kg.\n"
        + _patch_toml(base_text, tomllib.loads(base_text), best_vals, "best design per class: space_tea two_designs"))
    (OUT / "two_designs_tea_inputs.json").write_text(json.dumps({"high_spin": tea_trade_values(v, "high_spin"), "low_spin": vals}, indent=1))
    return rows


def product_spec(res: dict, v) -> dict:
    d = res["stampede"]["spun_ts"]
    s = res["mid500"]["spun_ts"]
    return {
        "version": "1.0",
        "updated": "from space_tea run",
        "owner": "IN-SPACE worker (space_tea)",
        "status": "Design chosen by the space_tea optimiser at the base case (min installed $/kW at $500/kg launch). Same element for all three reference cases.",
        "tube": {"alloy": "6061-T6 extrusion (factory alloy since 2026-11-28; 6063-T6 fallback)", "internal_profile": "plain bore (spun: centrifugal return); no grooves",
                 "od_mm": d["tube_od_mm"], "wall_mm": d["wall_mm"], "id_mm": d["tube_id_mm"], "segment_length_m": v["ts.segment_m"],
                 "design_pressure_mpa": round(envelope.spin.props(v["ts.design_c"])["p"] / 1e6, 2),
                 "design_pressure_note": f"NH3 saturation at {v['ts.design_c']:g} degC non-operating hot case; wall = P D / (2 x 43 MPa), min 1.0 mm"},
        "layout": {"n_vanes": d["n_vanes"], "vane_height_m": round(d["vane_height_m"], 1), "view_to_space_spoke": round(d["view_spoke"], 3),
                   "hub_share_of_heat": round(d["hub_share"], 3), "inertia_ratio": round(d["inertia_ratio"], 2), "compute": "racks on the rim"},
        "panel": {"fin_alloy": "6061-T6 sheet", "fin_thickness_mm": d["fin_mm"], "tube_pitch_m": d["pitch_m"],
                  "joining": "laser seam weld of the 0.3 mm fin sheet to an extruded integral tube saddle/flange (factory; 0.3 mm is below the ~0.5-1 mm FSW floor, per factory_tea)", "coating": "AZ-93-class white, both faces",
                  "radiating_sides": 2, "panel_kg_per_m2_planform": round(d["areal_kg_m2"], 2),
                  "planform_m2_per_tube": round(d["pitch_m"] * (v["ts.segment_m"] - v["ts.l_evap_m"] - v["ts.l_adiabatic_m"]), 3)},
        "fluid": {"name": "ammonia 99.999%", "charge_g_per_tube": round(d["mass"]["ammonia"] / d["n_tubes"] * 1e3, 1)},
        "counts": {"kw_per_tube": round(d["kw_per_tube"], 3), "tubes_per_mw": round(d["n_tubes"] / (CASES["stampede"].q_design_kw / 1e3)),
                   "tube_kg_per_mw": round(d["tube_kg"] / (CASES["stampede"].q_design_kw / 1e3)),
                   "panel_m2_planform_per_mw": round(d["area_m2"] / (CASES["stampede"].q_design_kw / 1e3)),
                   "tubes_per_case": {ck: res[ck]["spun_ts"]["n_tubes"] for ck in CASES},
                   "mid500_check": {"n_tubes": s["n_tubes"], "kw_per_tube": round(s["kw_per_tube"], 3)}},
        "joints": {"factory": ["end-cap closure", "fill-tube pinch-off + seal weld", "tube-to-fin laser seam weld"], "on_orbit": "none",
                   "evaporator_interface": "outboard 1.0 m evaporator section clamped to the rack cold-plate rails on the rim (the chips boil the ammonia)",
                   "hub_heat_pipe": f"inboard end feeds a {v['hub.hp_od_m'] * 1e3:g} mm grooved Al/NH3 heat pipe, {d['hub_hp_len_m']:.2f} m, that continues the vane into the hub"},
        "flight_qa": ["proof 1.5 x MDP", "He mass-spec leak per tube", "weld CT", "NCG / thermal test", "serialization", "lot qual"],
        "volumes": "See results/space_radiators (TEA): tubes/yr = kW deployed x tubes_per_mw / 1000",
    }


def charts(res, sweep, out: Path) -> list[str]:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return []
    made = []
    colors = {"pumped_loop": "#9aa5b1", "lhp": "#6b8fb5", "spun_ts": "#d9822b"}
    # 1. installed $/kW vs launch price
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.6), sharey=True)
    for ax, ck in zip(axes, CASES):
        rows = [r for r in sweep if r["case"] == ck]
        xs = [r["launch_usd_per_kg"] for r in rows]
        for ak in ARCHS:
            ax.plot(xs, [r[f"{ak}_usd_per_kw"] / 1e3 for r in rows], marker="o", color=colors[ak], label=ARCH_NAMES[ak])
        for lab, x in LAUNCH_MARKS.items():
            ax.axvline(x, color="#cccccc", lw=0.8, ls="--")
        ax.set_xscale("log")
        ax.set_title(f"{CASES[ck].name} ({CASES[ck].q_design_kw:g} kW)", fontsize=10)
        ax.set_xlabel("Launch price ($/kg)")
    axes[0].set_ylabel("Installed $k per kW rejected")
    axes[0].legend(fontsize=8, frameon=False)
    fig.tight_layout()
    fig.savefig(out / "installed_cost_vs_launch.png", dpi=150)
    plt.close(fig)
    made.append("installed_cost_vs_launch.png")
    # 2. mass per kW stacked
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.6), sharey=True)
    for ax, ck in zip(axes, CASES):
        cats = sorted({k for ak in ARCHS for k in res[ck][ak]["mass"]})
        bottom = [0.0, 0.0, 0.0]
        for cat in cats:
            vals = [res[ck][ak]["mass"].get(cat, 0.0) / CASES[ck].q_design_kw for ak in ARCHS]
            ax.bar([ARCH_NAMES[a].replace(" ", "\n", 1) for a in ARCHS], vals, bottom=bottom, label=cat)
            bottom = [b + x for b, x in zip(bottom, vals)]
        ax.set_title(CASES[ck].name, fontsize=10)
    axes[0].set_ylabel("kg per kW rejected")
    axes[-1].legend(fontsize=7, frameon=False, bbox_to_anchor=(1.0, 1.0))
    fig.tight_layout()
    fig.savefig(out / "mass_per_kw.png", dpi=150)
    plt.close(fig)
    made.append("mass_per_kw.png")
    # 3. flooding envelope
    T = res["stampede"]["spun_ts"]["t_sat_c"]
    fl = envelope.flooding_table(T, gs=[0.02 * 1.25 ** i for i in range(23)])
    fig, ax = plt.subplots(figsize=(6, 3.6))
    for d in (10.7, 16.6, 22.9):
        ax.plot([r["accel_g"] for r in fl], [r[f"usable_kw_id{d:g}mm"] for r in fl], label=f"{d:g} mm bore")
    ax.axhline(res["stampede"]["spun_ts"]["kw_per_tube"], color="#d9822b", ls="--", lw=1, label="design load per tube")
    ax.axvspan(0.02, 0.1, color="#eeeeee", label="slide 26 'hub' range")
    ax.set_xscale("log")
    ax.set_xlabel("Centrifugal acceleration at the evaporator (g)")
    ax.set_ylabel("Usable kW per tube (60% of flooding)")
    ax.legend(fontsize=8, frameon=False)
    fig.tight_layout()
    fig.savefig(out / "spun_ts_flooding_envelope.png", dpi=150)
    plt.close(fig)
    made.append("spun_ts_flooding_envelope.png")
    return made


def main(quick: bool = False) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    v = base_values()
    res = run_all(v)
    rows, mass_rows, cost_rows = [], [], []
    for ck, r in res.items():
        for ak, x in r.items():
            rows.append({"case": ck, "case_name": CASES[ck].name, "design_kw": CASES[ck].q_design_kw,
                         **{k: _r(x[k]) for k in SCALAR_KEYS if k in x}})
            mass_rows.append({"case": ck, "arch": ak, **{k: round(m, 1) for k, m in x["mass"].items()}, "total_kg": round(x["total_kg"], 1)})
            cost_rows.append({"case": ck, "arch": ak, **{k: round(c) for k, c in x["cost"].items()}, "hardware_usd": round(x["hardware_usd"]),
                              "launch_usd": round(x["launch_usd"])})
    _csv(OUT / "trade_summary.csv", rows)
    _csv(OUT / "mass_breakdown.csv", mass_rows)
    _csv(OUT / "cost_breakdown.csv", cost_rows)
    sweep = launch_sweep(v)
    _csv(OUT / "launch_sweep.csv", sweep)
    sc = scenarios(v)
    _csv(OUT / "scenarios.csv", sc)
    _csv(OUT / "spin_rate_trade.csv", spin_rate_trade(v))
    run_two_designs(v)
    T = res["stampede"]["spun_ts"]["t_sat_c"]
    _csv(OUT / "envelope_g_vs_rpm.csv", [{k: _r(x) for k, x in r.items()} for r in envelope.g_table()])
    _csv(OUT / "envelope_flooding.csv", [{k: _r(x) for k, x in r.items()} for r in envelope.flooding_table(T)])
    _csv(OUT / "envelope_pumping_heads.csv", [{k: _r(x) for k, x in r.items()} for r in envelope.heads_table(T)])
    claims = envelope.check_slide26(T, res["stampede"]["spun_ts"])
    cal = calibrate_starmind(v)
    spec = product_spec(res, v)
    summary = {"ratio_ts_vs_best_alternative": {ck: round(ratio_ts(r), 3) for ck, r in res.items()},
               "slide26_checks": claims, "starmind_calibration": cal, "fairings_m": envelope.FAIRINGS,
               "fairing_sources": envelope.FAIRING_SOURCES, "product_spec": spec,
               "results": {ck: {ak: {k: _r(x[k]) for k in SCALAR_KEYS if k in x} for ak, x in r.items()} for ck, r in res.items()}}
    (OUT / "trade_results.json").write_text(json.dumps(summary, indent=1, default=str))
    if not quick:
        _csv(OUT / "tornado_ts_ratio.csv", tornado(v))
    made = charts(res, sweep, OUT)
    print(f"wrote {OUT} ({len(made)} charts)")
    for ck, r in res.items():
        print(ck, {ak: (round(x["kg_per_kw"], 2), round(x["usd_per_kw"])) for ak, x in r.items()}, "TS/best", round(ratio_ts(r), 3))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--two-designs", action="store_true", help="only write outputs/two_designs*.{csv,json} and inputs/space_radiators_lowspin.toml")
    a = ap.parse_args()
    if a.two_designs:
        OUT.mkdir(parents=True, exist_ok=True)
        for row in run_two_designs(base_values()):
            if row["launch_usd_per_kg"] == 500:
                print(row["design"], row["case"], row["rpm"], row["tube_od_mm"], row["kg_per_kw"], row["installed_usd_per_kw"], row["vs_best_alternative"])
    else:
        main(a.quick)
