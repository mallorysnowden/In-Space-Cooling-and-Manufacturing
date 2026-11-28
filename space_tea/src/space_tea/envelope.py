"""Design envelope of the spun thermosiphon, and a check of the claims on deck slide 26.

Slide 26 (Project Siphon backup deck, "BONUS · IN-SPACE THERMAL MANAGEMENT") says:
  (a) "2-4 rpm gives 0.02-0.1 g at the hub for a ~70 m, 1 MW disk"
  (b) "~270x the pumping pressure of a wick, so 30 m tubes work"
  (c) "First test: finned thermosiphon on a turntable, 0.02-0.2 g"
"""
from __future__ import annotations

import math

from . import spin

G0 = 9.80665

FAIRINGS = {
    # usable payload height [m]; sources in README / RESULTS
    "Falcon 9 (standard fairing)": 11.0,
    "Starship (standard bay, 8 m usable diameter)": 17.0,
    "Starship (extended volume)": 22.0,
}
FAIRING_SOURCES = {
    "Falcon 9 (standard fairing)": "Assumption from the Falcon user's guide envelope (~11 m usable): https://www.spacex.com/media/falcon-users-guide-2025-05-09.pdf",
    "Starship (standard bay, 8 m usable diameter)": "Assumption (~17 m); the guide gives 8 m usable diameter: https://www.spacex.com/media/starship_users_guide_v1.pdf",
    "Starship (extended volume)": "Starship user's guide: extended volume 'up to 22 m of height': https://www.spacex.com/media/starship_users_guide_v1.pdf",
}


def g_table(rpms=(1, 2, 3, 4, 5, 6, 8, 10), radii=(2, 5, 13.9, 35, 66)) -> list[dict]:
    return [{"rpm": r, **{f"g_at_{x:g}m": spin.accel(r, x) / G0 for x in radii}} for r in rpms]


def flooding_table(T_c: float, ids_mm=(10.7, 16.6, 22.9), gs=(0.02, 0.05, 0.1, 0.2, 0.35, 0.5, 1.0), margin: float = 0.6) -> list[dict]:
    rows = []
    for g in gs:
        row = {"accel_g": g}
        for d in ids_mm:
            row[f"usable_kw_id{d:g}mm"] = margin * spin.flooding_q_max(d / 1e3, g * G0, T_c) / 1e3
            row[f"bond_id{d:g}mm"] = (spin.props(T_c)["rho_l"] - spin.props(T_c)["rho_v"]) * g * G0 * (d / 1e3) ** 2 / spin.props(T_c)["sigma"]
        rows.append(row)
    return rows


def heads_table(T_c: float) -> list[dict]:
    rows = []
    for label, rp in [("Grooved heat pipe, r_p 0.5 mm", 0.5e-3), ("Grooved heat pipe, r_p 0.25 mm", 0.25e-3),
                      ("Grooved heat pipe, r_p 0.1 mm", 0.1e-3), ("LHP sintered wick, r_p 2 um", 2e-6), ("LHP sintered wick, r_p 1 um", 1e-6)]:
        rows.append({"device": label, "pressure_kpa": spin.capillary_head(rp, T_c) / 1e3})
    for rpm in (2, 4):
        rows.append({"device": f"Spun disk 5->35 m at {rpm} rpm (slide 26)", "pressure_kpa": spin.centrifugal_head(rpm, 5, 35, T_c) / 1e3})
    return rows


def check_slide26(T_c: float, design: dict | None = None) -> dict:
    """Return a dict of findings; `design` is the spun_ts result for the 1 MW case (optional)."""
    out = {}
    # (a) g at the rim vs near the hub
    rim = {r: spin.accel(r, 35.0) / G0 for r in (2, 4)}
    r_for_02 = 0.02 * G0 / (2 * math.pi * 2 / 60) ** 2
    r_for_10 = 0.10 * G0 / (2 * math.pi * 4 / 60) ** 2
    out["a"] = dict(
        claim="2-4 rpm gives 0.02-0.1 g at the hub for a ~70 m, 1 MW disk",
        rim_g_2rpm=rim[2], rim_g_4rpm=rim[4],
        radius_m_for_0p02g_at_2rpm=r_for_02, radius_m_for_0p1g_at_4rpm=r_for_10,
        verdict=(f"True only at r ~ {r_for_02:.1f}-{r_for_10:.1f} m, i.e. the inboard (condenser) end of a 30 m tube. At the 35 m rim, "
                 f"where the evaporator must be, 2-4 rpm gives {rim[2]:.2f}-{rim[4]:.2f} g. Say 'at the inboard end'."),
    )
    # (b) pumping pressure vs wicks
    cen = {r: spin.centrifugal_head(r, 5, 35, T_c) for r in (2, 4)}
    groove = spin.capillary_head(0.25e-3, T_c)
    lhp = spin.capillary_head(1.2e-6, T_c)
    out["b"] = dict(
        claim="~270x the pumping pressure of a wick, so 30 m tubes work",
        centrifugal_kpa_2rpm=cen[2] / 1e3, centrifugal_kpa_4rpm=cen[4] / 1e3,
        grooved_wick_kpa=groove / 1e3, lhp_wick_kpa=lhp / 1e3,
        ratio_vs_grooved=(cen[2] / groove, cen[4] / groove), ratio_vs_lhp=(cen[2] / lhp, cen[4] / lhp),
        verdict=(f"Holds against an axially grooved heat pipe ({cen[2] / groove:.0f}-{cen[4] / groove:.0f}x at 2-4 rpm), "
                 f"but a loop heat pipe's sintered wick already gives ~{lhp / 1e3:.0f} kPa, so the spun tube is only "
                 f"{cen[2] / lhp:.1f}-{cen[4] / lhp:.1f}x an LHP. Pressure head is not what limits a spun tube: counter-current flooding "
                 "is. 30 m tubes also do not fit any fairing (Starship extended volume <= 22 m), so they would need an on-orbit joint."),
    )
    if design:
        out["b"]["design_note"] = (f"Our 1 MW design uses {design['tube_od_mm']:.1f} mm x {11.9:g} m tubes at "
                                   f"{design['kw_per_tube']:.2f} kW each; flooding sets the spin at {design['rpm']:.1f} rpm "
                                   f"({design['a_evap_g']:.2f} g at the evaporator, {design['a_inner_g']:.3f} g at the inboard end).")
    # (c) turntable test
    out["c"] = dict(
        claim="First test: finned thermosiphon on a turntable, 0.02-0.2 g",
        bond_at_0p02g_id16p6=(spin.props(T_c)["rho_l"] - spin.props(T_c)["rho_v"]) * 0.02 * G0 * 0.0166 ** 2 / spin.props(T_c)["sigma"],
        verdict=("Right range for the inboard-end physics (Bond number ~2-22 for a 16.6 mm bore at 0.02-0.2 g), but on a ground turntable Earth's 1 g acts "
                 "ACROSS a horizontal radial tube and dominates the film, so it cannot reproduce flooding at 0.02-0.2 g axial. "
                 "Pair it with a tilted-tube rig (axial g = sin(tilt): 1.1-11.5 deg gives 0.02-0.2 g) for the flooding and Bond maps, use the "
                 "turntable for Coriolis and start-up, and plan a parabolic-flight or rideshare test before claiming flight performance. "
                 "Flooding needs ~0.3-0.4 g at the evaporator for ~1 kW per 16.6 mm tube, so test up to ~0.5 g, not 0.2 g."),
    )
    return out
