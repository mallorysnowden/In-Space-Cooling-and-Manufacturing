"""Size and cost the three heat-rejection architectures for one case.

System boundary (identical for all three): from the IT-coolant loop that leaves the racks to
space. The IT loop itself (cold plates, rack pumps, coolant) is common and excluded, except
where an architecture forces extra IT-loop hardware (the spun thermosiphon needs the IT
coolant carried out to the rim). Two interface modes:

* "cdu" (base): an interface heat exchanger between IT coolant (supply T_s, return T_r) and
  the radiator fluid, with approach dt_hx.
    - Pumped single-phase NH3: counterflow, NH3 runs T_r - dt_hx -> T_s - dt_hx through the
      radiator (sensible glide; balanced capacity rates).
    - Two-phase (LHP, spun thermosiphon): the evaporator is isothermal, so the IT-coolant
      outlet pinches it: T_sat = T_s - dt_hx - dt_evap.
* "direct": radiator fluid at the cold plates (no interface HX). Two-phase T_sat = T_r -
  dt_evap; single-phase NH3 glides T_r -> T_r - glide.

Base mode since 28 Nov 2026 is "direct" for every architecture (each option's best foot forward): the pumped loop runs
ammonia through the cold plates, the LHP evaporators sit on them, and the spun thermosiphon puts the compute racks on the
rim so the cold plates are the tube evaporators. A hub-mounted compute layout cannot do that (the evaporator must be
outboard) and falls back to a rim heat exchanger.

Each architecture's panel pitch and fin thickness (and tube OD and vane count for the thermosiphon) are
chosen to minimise installed $/kW at the given launch price, so every option is compared
at its own best design.
"""
from __future__ import annotations

import math

import numpy as np

from .cases import Case
from .environment import absorbed_flux, earth_view_factor, rotation_averaged_view_factor
from .props import saturation_table
from .radiator import RHO_AL, panel_areal_mass, panel_flux, tube_kg_per_m
from . import spin

SAT = saturation_table("ammonia")
CP_NH3_L = 4740.0          # J/kgK (geowell fluids constant)
CP_IT = 3600.0             # J/kgK, water-propylene glycol IT coolant
RHO_IT = 1040.0
PL_WALLS = (0.0007, 0.001, 0.0015, 0.002, 0.003)
PITCHES = (0.04, 0.05, 0.06, 0.08, 0.10, 0.12, 0.15, 0.18, 0.22, 0.26, 0.30)
FIN_T = (0.0003, 0.0004, 0.0005, 0.0006, 0.0008, 0.0010, 0.0012)
TS_OD = (0.0127, 0.01905, 0.0254)
LINE_OD = (0.00635, 0.0095, 0.0127, 0.01905, 0.0254, 0.0381, 0.0508)


def temps(v, mode):
    t_r = v["it.t_return_c"]
    t_s = t_r - v["it.dt_glide"]
    return t_s, t_r


def q_abs(v, case: Case, spun: bool) -> float:
    alt = case.alt_km * 1e3
    F = rotation_averaged_view_factor(alt) if spun else earth_view_factor(alt, 90.0)
    return absorbed_flux(F, v["env.eps"], v["env.alpha"], v["env.f_alb"])


def mmod_dc_mm(wall_m: float) -> float:
    """Critical (just-perforating) particle diameter [mm] for a single aluminium wall (Cour-Palais form,
    Al on Al, ~7 km/s normal; perforation at 1.8 x penetration depth). Screening only."""
    return (wall_m * 1e3 / 3.73) ** 0.947


def mmod_wall_for(dc_mm: float) -> float:
    return 3.73 * dc_mm ** (1 / 0.947) / 1e3


def mmod_rate(v, dc_mm: float) -> float:
    return v["mmod.flux_0p3mm"] * (dc_mm / 0.3) ** (-v["mmod.slope"])


def _oversize(lam: float, n: int) -> float:
    f = 1 - math.exp(-lam)
    sd = math.sqrt(max(f * (1 - f), 0.0) / max(n, 1))
    lost = min(f + 1.28 * sd, 0.5)
    return 1 / (1 - lost)


def _line_kg_per_m(od, wall=0.0009, rho=RHO_AL):
    return tube_kg_per_m(od, wall, rho)


def _dp_friction(m_dot, rho, mu, d, L):
    A = math.pi * d * d / 4
    vel = m_dot / (rho * A)
    re = max(rho * vel * d / mu, 1.0)
    f = 64 / re if re < 2300 else 0.316 * re ** -0.25
    return f * L / d * rho * vel * vel / 2


def _hw_panel_cost(v, area, al_kg, struct_kg, tube_len_m):
    """Factory cost of tube-fin panels on the factory_tea v1 basis (same for every architecture): metal x
    conversion + fixed conversion per metre of tube (extrude, cut, fin attach) + coating + structure."""
    return (al_kg * v["cost.al_usd_kg"] * v["cost.raw_conversion"] + tube_len_m * v["cost.usd_per_tube_m"]
            + area * v["panel.coat_usd_m2"] + struct_kg * v["panel.struct_usd_per_kg"])


def _finish(res, v, Q_kw, launch):
    mass = sum(res["mass"].values())
    hw = sum(res["cost"].values())
    res.update(total_kg=mass, kg_per_kw=mass / Q_kw, hardware_usd=hw, launch_usd=mass * launch,
               installed_usd=hw + mass * launch, usd_per_kw=(hw + mass * launch) / Q_kw,
               hw_usd_per_kw=hw / Q_kw, launch_usd_per_kg=launch)
    return res


# --------------------------------------------------------------------------------------------- pumped loop
def pumped_loop(case: Case, v, mode="direct", launch=None) -> dict:
    launch = v["launch.usd_per_kg"] if launch is None else launch
    Q = case.q_design_kw * 1e3
    t_s, t_r = temps(v, mode)
    hx = 0.0 if mode == "direct" else v["it.dt_hx"]
    t_hot, t_cold = t_r - hx, t_s - hx
    qa = q_abs(v, case, spun=False)
    n_loops = int(v["pl.n_loops"])
    best = None
    Ts = np.linspace(t_cold, t_hot, 9) - 0.5          # 0.5 K forced-convection film
    n_zones = n_loops * int(v["pl.zones_per_loop"])
    for p in PITCHES:
        for t in FIN_T:
            for wall in PL_WALLS:
                od = v["pl.tube_id_m"] + 2 * wall
                qs = np.array([panel_flux(T + 273.15, p, od, t, v["env.eps"], qa, v["env.view_eff_fixed"]) for T in Ts])
                if np.any(qs <= 0):
                    continue
                area0 = Q * np.trapezoid(1 / qs, Ts) / (Ts[-1] - Ts[0])
                # a puncture vents one isolation zone (valves close it); size margin for the P90 loss over life
                a_exp_zone = 1.2 * area0 / p / n_zones * od
                lam = mmod_rate(v, mmod_dc_mm(wall)) * a_exp_zone * v["life.years"]
                over = _oversize(lam, n_zones)
                area = area0 * over
                tkm = tube_kg_per_m(od, wall)
                am = panel_areal_mass(p, od, t, tkm, v["panel.coat_kg_m2_side"], v["panel.struct_kg_m2_fixed"], v["panel.deploy_frac_fixed"])
                fin_al = t * RHO_AL * (p - od) / p * area
                tube_al = tkm / p * area
                struct = am * area - fin_al - tube_al - 2 * v["panel.coat_kg_m2_side"] * area
                # loop hydraulics
                dT = t_hot - t_cold
                m_dot = Q / (CP_NH3_L * dT)
                rho_l = float(SAT.rhol((t_hot + t_cold) / 2 + 273.15))
                vol_flow = m_dot / rho_l
                p_pump = vol_flow * v["pl.dp_kpa"] * 1e3 / v["pl.pump_eff"]
                line_id = math.sqrt(4 * vol_flow / n_loops / (math.pi * 2.0))      # 2 m/s
                line_od = line_id + 0.002
                lines_kg = n_loops * 2 * case.transport_m * _line_kg_per_m(line_od, 0.001)
                vol = (area / p * math.pi * v["pl.tube_id_m"] ** 2 / 4 + n_loops * 2 * case.transport_m * math.pi * line_id ** 2 / 4
                       + 0.05e-3 * Q / 1e3) * (1 + v["pl.accumulator_frac"])
                nh3 = vol * rho_l
                pumps = n_loops * (v["pl.pump_kg_per_loop"] + v["pl.pump_kg_per_kw"] * Q / 1e3 / n_loops) * v["pl.pump_redundancy"]
                hinges = n_loops * 2 * 2 * v["pl.hinge_kg"] + n_zones * v["pl.valve_kg_per_zone"]
                hx_kg = 0.0 if mode == "direct" else v["it.hx_kg_per_kw"] * Q / 1e3
                solar_kg = p_pump / 1e3 * v["solar.kg_per_kw"]
                mass = dict(panels=am * area, lines=lines_kg + hinges, pumps_accumulators=pumps, ammonia=nh3,
                            interface_hx=hx_kg, solar_for_pumps=solar_kg)
                cost = dict(panels=_hw_panel_cost(v, area, fin_al + tube_al, struct, area / p),
                            panel_qa=area * v["pl.qa_usd_m2"],
                            lines=lines_kg * v["cost.al_usd_kg"] * v["cost.panel_index"] + n_loops * 4 * v["pl.hinge_kg"] * v["panel.struct_usd_per_kg"]
                            + n_zones * v["pl.valve_usd_per_zone"],
                            pumps=v["pl.pump_redundancy"] * n_loops * v["pl.pump_usd_per_loop"] + v["pl.pump_usd_per_kw"] * Q / 1e3,
                            ammonia=nh3 * v["cost.nh3_usd_kg"], interface_hx=0.0 if mode == "direct" else v["it.hx_usd_per_kw"] * Q / 1e3,
                            solar_for_pumps=p_pump * v["solar.usd_per_w"])
                res = _finish(dict(arch="pumped_loop", mode=mode, pitch_m=p, fin_mm=t * 1e3, tube_od_mm=od * 1e3, wall_mm=wall * 1e3,
                                   area_m2=area, t_rad_mean_c=float(np.mean(Ts)), q_w_m2=Q / area, areal_kg_m2=am,
                                   pump_kw=p_pump / 1e3, pump_frac=p_pump / Q, independent_units=n_zones, loops=n_loops,
                                   oversize=over, capacity_lost_eol=1 - 1 / over, q_abs_w_m2=qa,
                                   mass=mass, cost=cost), v, case.q_design_kw, launch)
                if best is None or res["usd_per_kw"] < best["usd_per_kw"]:
                    best = res
    return best


# --------------------------------------------------------------------------------------------- loop heat pipes
def lhp(case: Case, v, mode="direct", launch=None) -> dict:
    launch = v["launch.usd_per_kg"] if launch is None else launch
    Q = case.q_design_kw * 1e3
    t_s, t_r = temps(v, mode)
    t_sat = (t_r if mode == "direct" else t_s - v["it.dt_hx"]) - v["lhp.dt_evap"]
    t_b = t_sat - 1.0                                   # condensation + subcooling zone
    pr = spin.props(t_sat)
    mu_v = float(SAT.mu_v(t_sat + 273.15))
    mu_l = float(SAT.mu_l(t_sat + 273.15))
    dp_cap = spin.capillary_head(v["lhp.pore_radius_um"] * 1e-6, t_sat) * 0.6
    qa = q_abs(v, case, spun=False)
    od_c, wall_c = 0.00635, 0.000875
    id_c = od_c - 2 * wall_c
    q_lhp = v["lhp.q_max_kw"] * 1e3
    best = None
    for p in PITCHES:
        for t in FIN_T:
            q_pan = panel_flux(t_b + 273.15, p, od_c, t, v["env.eps"], qa, v["env.view_eff_fixed"])
            if q_pan <= 0:
                continue
            over = 1.0
            for _ in range(6):
                n = math.ceil(Q * over / q_lhp)
                area = Q * over / q_pan
                l_cond = area / p / n
                a_exp = l_cond * od_c + 2 * (case.transport_m + 1.0) * 0.0095
                lam = mmod_rate(v, mmod_dc_mm(wall_c)) * a_exp * v["life.years"]
                over_new = _oversize(lam, n)
                if abs(over_new - over) < 1e-4:
                    break
                over = over_new
            m_l = (Q * over / n) / pr["h_fg"]
            # condenser branches: vapour friction over ~half the branch must stay within 50 % of the capillary budget
            nb = 1
            while nb < 64 and _dp_friction(m_l / nb, pr["rho_v"], mu_v, id_c, 0.5 * l_cond / nb) > 0.5 * dp_cap:
                nb += 1
            vap_len = case.transport_m + 1.0
            dv = next((d for d in LINE_OD if _dp_friction(m_l, pr["rho_v"], mu_v, d - 0.0018, vap_len) <= 0.3 * dp_cap), None)
            if dv is None or nb >= 64:
                continue
            dl = 0.00635
            tkm = tube_kg_per_m(od_c, wall_c)
            am = panel_areal_mass(p, od_c, t, tkm, v["panel.coat_kg_m2_side"], v["panel.struct_kg_m2_fixed"], v["panel.deploy_frac_fixed"])
            fin_al = t * RHO_AL * (p - od_c) / p * area
            tube_al = tkm / p * area
            struct = am * area - fin_al - tube_al - 2 * v["panel.coat_kg_m2_side"] * area
            lines = n * vap_len * (_line_kg_per_m(dv) + _line_kg_per_m(dl))
            evap = n * (v["lhp.evap_kg_fixed"] + v["lhp.evap_kg_per_kw"] * q_lhp / 1e3)
            vol = n * (l_cond * math.pi * id_c ** 2 / 4 + vap_len * math.pi * ((dv - 0.0018) ** 2 + (dl - 0.0018) ** 2) / 4) + n * 0.3e-3
            nh3 = 0.6 * vol * pr["rho_l"]
            hx_kg = 0.0 if mode == "direct" else v["it.hx_kg_per_kw"] * Q / 1e3
            mass = dict(panels=am * area, lines=lines, evaporators=evap, ammonia=nh3, interface_hx=hx_kg)
            cost = dict(panels=_hw_panel_cost(v, area, fin_al + tube_al, struct, area / p),
                        lhp_units=n * (v["lhp.unit_usd"] + v["lhp.qa_usd"]),
                        lines=lines * v["cost.al_usd_kg"] * v["cost.panel_index"],
                        ammonia=nh3 * v["cost.nh3_usd_kg"], interface_hx=0.0 if mode == "direct" else v["it.hx_usd_per_kw"] * Q / 1e3)
            res = _finish(dict(arch="lhp", mode=mode, pitch_m=p, fin_mm=t * 1e3, tube_od_mm=od_c * 1e3, wall_mm=wall_c * 1e3,
                               area_m2=area, t_rad_mean_c=t_b, t_sat_c=t_sat, q_w_m2=Q / area, areal_kg_m2=am, pump_kw=0.0,
                               pump_frac=0.0, independent_units=n, condenser_branches=nb, vapour_line_od_mm=dv * 1e3,
                               cap_head_kpa=dp_cap / 0.6 / 1e3, oversize=over, capacity_lost_eol=1 - 1 / over, q_abs_w_m2=qa,
                               mass=mass, cost=cost), v, case.q_design_kw, launch)
            if best is None or res["usd_per_kw"] < best["usd_per_kw"]:
                best = res
    return best


# --------------------------------------------------------------------------------------------- spun thermosiphon
def ts_wall(v, od):
    p = spin.props(v["ts.design_c"])["p"]
    t = max(0.001, p * od / (2 * v["ts.allowable_mpa"] * 1e6))
    return math.ceil(t / 0.00025) * 0.00025


VANES = (3, 4, 6, 8)
HUB_HP_KG_FACTOR = 1.3          # grooves + wick over a plain tube of the same wall


def inertia_ratio(m_hub: float, m_rim: float, R: float, m_vanes: float, r0: float, ro: float, H: float,
                  h_rim: float = 0.0) -> float:
    """Spin-axis / transverse moment of inertia. Hub bus as a 2 m-radius x 4 m cylinder, rim racks at radius R spread
    over axial height h_rim (0 = a thin ring; = H when the racks line the vane tips so every tube's evaporator meets a
    cold plate), vanes uniform in radius r0..ro and height H (centred). A passively stable spinner needs this well above 1."""
    r2 = (ro ** 3 - r0 ** 3) / (3 * (ro - r0))
    ia = m_hub * 2.0 ** 2 / 2 + m_rim * R ** 2 + m_vanes * r2
    it = (m_hub * (2.0 ** 2 / 4 + 4.0 ** 2 / 12) + m_rim * (R ** 2 / 2 + h_rim ** 2 / 12)
          + m_vanes * (r2 / 2 + H ** 2 / 12))
    return ia / it


def _spun_ts_at(case: Case, v, mode="direct", launch=None) -> dict:
    """Spun thermosiphon at a fixed inboard (hub) radius ts.hub_radius_m; 28 Nov 2026 layout (best foot forward):
    * compute racks on the rim; in "direct" mode the chips' cold plates are the tube evaporators (no rim HX, no coolant run);
    * sealed tubes run rim -> hub in N radial vanes (planes containing the Sun-pointed spin axis) and radiate along their length;
    * hub radiator: each tube's inboard end feeds a short heat pipe that continues the vane into the hub (r < inboard end);
      the heat pipes are centrifugally assisted (liquid returns outward) and also work when the vehicle is not spinning;
    * vane-to-vane blocking from geometry (viewfactor.py); N chosen by the optimiser subject to passive spin stability.
    ts.compute_on_rim = 0 gives the earlier layout (compute at the hub, IT coolant piped to a rim heat exchanger)."""
    from .viewfactor import strip_view
    launch = v["launch.usd_per_kg"] if launch is None else launch
    Q = case.q_design_kw * 1e3
    t_s, t_r = temps(v, mode)
    on_rim = v["ts.compute_on_rim"] >= 0.5
    hub_on = v["ts.hub_radiator"] >= 0.5
    # Rack layouts with compute on the rim: "tips" = racks line each vane tip so every tube's evaporator is a chip cold
    # plate (chips boil the ammonia; the rack columns are as tall as the vanes); "ring" = racks in a ring at the rim and
    # a short coolant loop runs up each vane tip to a heat exchanger on the evaporators. The cheaper one is kept.
    layouts = ("tips", "ring") if (mode == "direct" and on_rim) else ("ring",)
    qa = q_abs(v, case, spun=True)
    blk = v["env.view_eff_spun"]
    L = v["ts.segment_m"]
    l_c = L - v["ts.l_evap_m"] - v["ts.l_adiabatic_m"]
    r_hub = v["ts.hub_radius_m"]
    R = r_hub + L
    r_e = R - v["ts.l_evap_m"]
    n_sp = int(v["ts.n_spokes"])
    hp_od = v["hub.hp_od_m"]
    hp_wall = 0.0009
    hp_kgm = tube_kg_per_m(hp_od, hp_wall) * HUB_HP_KG_FACTOR
    m_veh = case.spacecraft_kg
    m_rim = v["spin.rim_mass_frac"] * m_veh if on_rim else 0.0
    best = None
    for layout, N in ((lay, nv) for lay in layouts for nv in VANES):
        direct = layout == "tips"
        t_sat = (t_r if direct else t_s - v["it.dt_hx"]) - v["ts.dt_evap"]
        t_b = t_sat - v["ts.dt_cond"]
        t_hub = t_b - v["hub.dt_k"]
        pr = spin.props(t_sat)
        for od in TS_OD:
            wall = ts_wall(v, od)
            d_in = od - 2 * wall
            tkm = tube_kg_per_m(od, wall)
            for p in PITCHES:
                if p < od + 0.005:
                    continue
                for t in FIN_T:
                    q0_s = panel_flux(t_b + 273.15, p, od, t, v["env.eps"], qa, 1.0)
                    q0_h = panel_flux(t_hub + 273.15, p, hp_od, t, v["env.eps"], qa, 1.0) if hub_on else 0.0
                    if q0_s <= 0:
                        continue
                    f_s, f_h, n, H, L_hp, over = 0.6, 0.6, 1, 10.0, 0.0, 1.0
                    for _ in range(8):
                        q_s, q_h = q0_s * f_s * blk, max(q0_h * f_h * blk, 0.0)
                        L_hp = 0.0
                        if hub_on and q_h > 0:
                            L_hp = min(r_hub - v["hub.r_inner_m"], math.sqrt(2 * v["hub.hp_qL_wm"] / (q_h * p)))
                        q_tube_nom = q_s * p * l_c + q_h * p * L_hp
                        lam = mmod_rate(v, mmod_dc_mm(wall)) * od * L * v["life.years"]
                        lam += mmod_rate(v, mmod_dc_mm(hp_wall)) * hp_od * L_hp * v["life.years"] * (q_h * p * L_hp / q_tube_nom)
                        over = 1.0
                        for _ in range(5):
                            n = math.ceil(Q * over / q_tube_nom)
                            over = _oversize(lam, n)
                        n = math.ceil(Q * over / q_tube_nom)
                        H_new = n * p / N
                        r0 = r_hub - L_hp if L_hp > 0 else r_hub
                        f_s_new = strip_view(N, r_hub, R, r0, R, H_new)
                        f_h_new = strip_view(N, r0, r_hub, r0, R, H_new) if L_hp > 0 else 0.6
                        done = abs(f_s_new - f_s) < 0.004 and abs(f_h_new - f_h) < 0.004
                        f_s, f_h, H = f_s_new, f_h_new, H_new
                        if done:
                            break
                    q_s, q_h = q0_s * f_s * blk, max(q0_h * f_h * blk, 0.0)
                    q_tube_nom = q_s * p * l_c + q_h * p * L_hp
                    n = math.ceil(Q * over / q_tube_nom)
                    q_t = Q * over / n
                    a_fl = spin.a_for_flooding(q_t, d_in, t_sat, v["ts.flood_margin"], v["ts.flooding_C"])
                    a_bo = spin.a_for_bond(d_in, t_sat, v["ts.bond_min"]) * r_e / r_hub
                    a_e = max(a_fl, a_bo)
                    if not math.isfinite(a_e):
                        continue
                    rpm = spin.rpm_for(a_e, r_e)
                    a_rim = spin.accel(rpm, R)
                    if a_rim > 9.80665 * v["ts.a_rim_max_g"]:    # arrays, deployables and racks sized for this
                        continue
                    area_s = n * p * l_c
                    area_h = n * p * L_hp
                    am = panel_areal_mass(p, od, t, tkm * L / l_c, v["panel.coat_kg_m2_side"], v["panel.struct_kg_m2_spun"],
                                          v["panel.deploy_frac_spun"])
                    am_h = panel_areal_mass(p, hp_od, t, hp_kgm, v["panel.coat_kg_m2_side"], v["panel.struct_kg_m2_spun"],
                                            v["panel.deploy_frac_spun"]) if L_hp > 0 else 0.0
                    fin_al = t * RHO_AL * (p - od) / p * area_s
                    tube_al = n * tkm * L
                    struct = am * area_s - fin_al - tube_al - 2 * v["panel.coat_kg_m2_side"] * area_s
                    fin_al_h = t * RHO_AL * (p - hp_od) / p * area_h
                    hp_al = n * hp_kgm * L_hp
                    struct_h = am_h * area_h - fin_al_h - hp_al - 2 * v["panel.coat_kg_m2_side"] * area_h
                    m_hubrad = am_h * area_h + (n * v["hub.saddle_kg"] if L_hp > 0 else 0.0)
                    charge = pr["rho_l"] * (math.pi * d_in ** 2 / 4 * v["ts.l_evap_m"] * 0.6 + math.pi * d_in * l_c * 1e-4)
                    nh3 = n * charge + (n * 0.02 if L_hp > 0 else 0.0)
                    m_rad = am * area_s + m_hubrad + nh3
                    r_in = r_hub - L_hp if L_hp > 0 else r_hub
                    # open truss frame that holds each vane's inboard edge off the hub core (r_core .. r_in, full vane height);
                    # it grows with the hub radius, so a bigger wheel is not free. Counted with the hub for stability (conservative).
                    r_core = v["hub.r_inner_m"]
                    m_so = v["spin.standoff_kg_m2"] * N * H * max(r_in - r_core, 0.0)
                    ir = inertia_ratio(m_veh - m_rim + m_so, m_rim, R, m_rad, r_in, R, H, H if direct else 0.0)
                    if ir < v["spin.min_inertia_ratio"]:
                        continue
                    mass = dict(panels=am * area_s, hub_radiator=m_hubrad, ammonia=nh3, vane_standoffs=m_so)
                    cost = dict(tubes_and_fins=0.0, flight_qa=n * v["ts.flight_qa_usd_per_tube"],
                                coating_structure=area_s * v["panel.coat_usd_m2"] + (struct + m_so) * v["panel.struct_usd_per_kg"])
                    raw_tube = (tkm * L + t * RHO_AL * (p - od) * l_c) * v["cost.al_usd_kg"] + charge * v["cost.nh3_usd_kg"]
                    unit_ind = raw_tube * v["cost.raw_conversion"] + L * v["cost.usd_per_tube_m"]     # industrial, ex coating
                    cost["tubes_and_fins"] = n * unit_ind
                    cost["hub_radiator"] = 0.0
                    if L_hp > 0:
                        hp_raw = (hp_kgm * L_hp + fin_al_h / n) * v["cost.al_usd_kg"]
                        cost["hub_radiator"] = (n * (hp_raw * v["cost.raw_conversion"] + v["hub.hp_usd_per_m"] * L_hp + v["hub.hp_unit_usd"]
                                                     + v["hub.hp_qa_usd"] + v["hub.saddle_usd"])
                                                + area_h * v["panel.coat_usd_m2"] + struct_h * v["panel.struct_usd_per_kg"])
                    # heat source interface and power/coolant routing
                    if direct:
                        mass["evaporator_interface"] = v["ts.evap_interface_kg_per_kw"] * Q / 1e3
                        cost["evaporator_interface"] = v["ts.evap_interface_usd_per_kw"] * Q / 1e3
                    else:
                        mass["rim_hx"] = v["it.hx_kg_per_kw"] * Q / 1e3
                        cost["rim_hx"] = v["it.hx_usd_per_kw"] * Q / 1e3
                    it_lines = it_fluid = p_extra = 0.0
                    if on_rim:
                        mass["rim_power"] = v["spin.rim_power_kg_per_kw"] * Q / 1e3
                        cost["rim_power"] = v["spin.rim_power_usd_per_kw"] * Q / 1e3
                    if not direct:
                        # coolant loop: from the hub bus out to each spoke's rim manifold (compute at hub), or from the
                        # rack ring up and down each vane tip (compute on the rim); supply + return, 2 m/s
                        n_run, run_len = (N, H) if on_rim else (n_sp, R)
                        m_it = Q / (CP_IT * v["it.dt_glide"])
                        vol_it = m_it / RHO_IT
                        id_it = math.sqrt(4 * vol_it / n_run / (math.pi * 2.0))
                        it_lines = n_run * 2 * run_len * _line_kg_per_m(id_it + 0.002, 0.001)
                        it_fluid = n_run * 2 * run_len * math.pi * id_it ** 2 / 4 * RHO_IT
                        p_extra = vol_it * v["spin.extra_it_dp_kpa"] * 1e3 / v["pl.pump_eff"]
                        mass["it_coolant_to_rim"] = it_lines + it_fluid
                        mass["solar_for_pumps"] = p_extra / 1e3 * v["solar.kg_per_kw"]
                        cost["it_coolant_to_rim"] = it_lines * v["cost.al_usd_kg"] * v["cost.panel_index"]
                        cost["solar_for_pumps"] = p_extra * v["solar.usd_per_w"]
                    mean_r2 = (R ** 3 - r_in ** 3) / (3 * (R - r_in))
                    so_r2 = (r_in ** 3 - r_core ** 3) / (3 * (r_in - r_core)) if r_in > r_core else 0.0
                    I_eq = ((m_veh - m_rim) * 2.0 ** 2 + m_rim * R ** 2 + m_rad * mean_r2 + m_so * so_r2
                            + (mass.get("rim_hx", 0.0) + it_fluid) * R ** 2)
                    mass["spin_propellant"] = v["spin.cycles"] * (I_eq * rpm * 2 * math.pi / 60 / R) / (v["spin.isp_s"] * 9.80665)
                    mass["spin_control"] = v["spin.control_frac"] * (m_veh + m_rad)
                    mass["despun_optics"] = case.fso_terminals * v["spin.fso_kg_per_terminal"]
                    cost["spin_systems"] = mass["spin_control"] * v["panel.struct_usd_per_kg"] + case.fso_terminals * v["spin.fso_usd_per_terminal"]
                    hub_kw = n * q_h * p * L_hp / over
                    res = _finish(dict(arch="spun_ts", mode=mode, pitch_m=p, fin_mm=t * 1e3, tube_od_mm=od * 1e3, wall_mm=wall * 1e3,
                                       tube_id_mm=d_in * 1e3, area_m2=area_s + area_h, area_spoke_m2=area_s, area_hub_m2=area_h,
                                       t_rad_mean_c=t_b, t_hub_c=t_hub, t_sat_c=t_sat, q_w_m2=Q / (area_s + area_h),
                                       areal_kg_m2=am, pump_kw=p_extra / 1e3, pump_frac=p_extra / Q, independent_units=n,
                                       n_tubes=n, kw_per_tube=q_t / 1e3, oversize=over, capacity_lost_eol=1 - 1 / over,
                                       n_vanes=N, vane_height_m=H, view_spoke=f_s, view_hub=f_h if L_hp > 0 else None,
                                       hub_hp_len_m=L_hp, hub_inner_radius_m=r_in, hub_radius_m=r_hub, hub_share=hub_kw / Q, inertia_ratio=ir,
                                       compute_on_rim=on_rim, chips_are_evaporators=direct, rack_layout=layout if on_rim else "hub",
                                       rim_radius_m=R, rpm=rpm, a_evap_g=a_e / 9.80665, a_rim_g=a_rim / 9.80665,
                                       a_inner_g=spin.accel(rpm, r_hub) / 9.80665, flood_limited=a_fl >= a_bo,
                                       coriolis_ratio=spin.coriolis_ratio(rpm, r_e, q_t, d_in, t_sat),
                                       centrifugal_head_kpa=spin.centrifugal_head(rpm, r_hub, R, t_sat) / 1e3, q_abs_w_m2=qa,
                                       tube_kg=n * tkm * L, usd_per_tube_flight=unit_ind + v["ts.flight_qa_usd_per_tube"]
                                       + p * l_c * v["panel.coat_usd_m2"], mass=mass, cost=cost), v, case.q_design_kw, launch)
                    if best is None or res["usd_per_kw"] < best["usd_per_kw"]:
                        best = res
    return best


# Inboard (hub) radius grid. With ts.hub_radius_float = 1 the hub radius is chosen per case and launch price (best foot
# forward), up to ts.hub_radius_max_m; with 0 the fixed ts.hub_radius_m is used.
HUB_GRID = (1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 7.5, 9.0, 10.0, 11.0, 12.5, 15.0, 17.5, 20.0)
_SPUN_CACHE: dict = {}


def spun_ts(case: Case, v, mode="direct", launch=None) -> dict:
    """Spun thermosiphon, best design over tube, pitch, fin, vane count and (if floating) the inboard hub radius.
    Coarse pass over a few hub radii, then the grid neighbours of the best one (the cost curve is smooth and one-humped)."""
    key = (case, mode, launch, tuple(sorted(v.items())))
    if key in _SPUN_CACHE:
        return _SPUN_CACHE[key]
    if v.get("ts.hub_radius_float", 0) < 0.5:
        best = _spun_ts_at(case, v, mode, launch)
    else:
        grid = [h for h in HUB_GRID if h <= v["ts.hub_radius_max_m"] + 1e-9]
        done: dict = {}

        def ev(h):
            if h not in done:
                done[h] = _spun_ts_at(case, {**v, "ts.hub_radius_m": h}, mode, launch)
            return done[h]

        for h in grid[::3] + [grid[-1]]:
            ev(h)
        while True:
            ok = {h: r for h, r in done.items() if r is not None}
            if not ok:
                break
            hb = min(ok, key=lambda h: ok[h]["usd_per_kw"])
            i = grid.index(hb)
            nxt = [grid[j] for j in (i - 1, i + 1) if 0 <= j < len(grid) and grid[j] not in done]
            if not nxt:
                break
            for h in nxt:
                ev(h)
        ok = {h: r for h, r in done.items() if r is not None}
        best = min(ok.values(), key=lambda r: r["usd_per_kw"]) if ok else None
    _SPUN_CACHE[key] = best
    return best


ARCHS = {"pumped_loop": pumped_loop, "lhp": lhp, "spun_ts": spun_ts}
ARCH_NAMES = {"pumped_loop": "Pumped NH3 loop", "lhp": "Loop heat pipes", "spun_ts": "Spun thermosiphon"}
