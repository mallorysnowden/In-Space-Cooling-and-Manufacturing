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

Each architecture's panel pitch and fin thickness (and tube OD for the thermosiphon) are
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
def pumped_loop(case: Case, v, mode="cdu", launch=None) -> dict:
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
def lhp(case: Case, v, mode="cdu", launch=None) -> dict:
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


def spun_ts(case: Case, v, mode="cdu", launch=None) -> dict:
    launch = v["launch.usd_per_kg"] if launch is None else launch
    Q = case.q_design_kw * 1e3
    t_s, t_r = temps(v, mode)
    t_sat = (t_r if mode == "direct" else t_s - v["it.dt_hx"]) - v["ts.dt_evap"]
    t_b = t_sat - v["ts.dt_cond"]
    qa = q_abs(v, case, spun=True)
    L = v["ts.segment_m"]
    l_c = L - v["ts.l_evap_m"] - v["ts.l_adiabatic_m"]
    r_hub = v["ts.hub_radius_m"]
    R = r_hub + L
    r_e = R - v["ts.l_evap_m"]
    pr = spin.props(t_sat)
    n_sp = int(v["ts.n_spokes"])
    best = None
    for od in TS_OD:
        wall = ts_wall(v, od)
        d_in = od - 2 * wall
        tkm = tube_kg_per_m(od, wall)
        for p in PITCHES:
            if p < od + 0.005:
                continue
            for t in FIN_T:
                q_pan = panel_flux(t_b + 273.15, p, od, t, v["env.eps"], qa, v["env.view_eff_spun"])
                if q_pan <= 0:
                    continue
                q_tube_nom = q_pan * p * l_c
                lam = mmod_rate(v, mmod_dc_mm(wall)) * od * L * v["life.years"]
                over = 1.0
                for _ in range(5):
                    n = math.ceil(Q * over / q_tube_nom)
                    over = _oversize(lam, n)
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
                area = n * p * l_c
                am = panel_areal_mass(p, od, t, tkm * L / l_c, v["panel.coat_kg_m2_side"], v["panel.struct_kg_m2_spun"],
                                      v["panel.deploy_frac_spun"])
                fin_al = t * RHO_AL * (p - od) / p * area
                tube_al = n * tkm * L
                struct = am * area - fin_al - tube_al - 2 * v["panel.coat_kg_m2_side"] * area
                charge = pr["rho_l"] * (math.pi * d_in ** 2 / 4 * v["ts.l_evap_m"] * 0.6 + math.pi * d_in * l_c * 1e-4)
                nh3 = n * charge
                # IT coolant carried from the bus at the hub to the rim manifolds of each spoke (supply + return)
                m_it = Q / (CP_IT * v["it.dt_glide"])
                vol_it = m_it / RHO_IT
                id_it = math.sqrt(4 * vol_it / n_sp / (math.pi * 2.0))
                it_lines = n_sp * 2 * R * _line_kg_per_m(id_it + 0.002, 0.001)
                it_fluid = n_sp * 2 * R * math.pi * id_it ** 2 / 4 * RHO_IT
                p_extra = vol_it * v["spin.extra_it_dp_kpa"] * 1e3 / v["pl.pump_eff"]
                solar_kg = p_extra / 1e3 * v["solar.kg_per_kw"]
                hx_kg = v["it.hx_kg_per_kw"] * Q / 1e3
                m_rad = am * area + nh3
                m_rest = case.spacecraft_kg
                mean_r2 = (R ** 3 - r_hub ** 3) / (3 * (R - r_hub))
                I_eq = m_rest * 2.0 ** 2 + m_rad * mean_r2 + (hx_kg + it_fluid) * R ** 2
                prop = v["spin.cycles"] * (I_eq * rpm * 2 * math.pi / 60 / R) / (v["spin.isp_s"] * 9.80665)
                ctrl = v["spin.control_frac"] * (m_rest + m_rad)
                fso = case.fso_terminals * v["spin.fso_kg_per_terminal"]
                mass = dict(panels=am * area, ammonia=nh3, rim_hx=hx_kg, it_coolant_to_rim=it_lines + it_fluid,
                            solar_for_pumps=solar_kg, spin_propellant=prop, spin_control=ctrl, despun_optics=fso)
                raw_tube = (tkm * L + t * RHO_AL * (p - od) * l_c) * v["cost.al_usd_kg"] + charge * v["cost.nh3_usd_kg"]
                unit_ind = raw_tube * v["cost.raw_conversion"] + L * v["cost.usd_per_tube_m"]     # industrial, ex coating
                cost = dict(tubes_and_fins=n * unit_ind,
                            flight_qa=n * v["ts.flight_qa_usd_per_tube"],
                            coating_structure=area * v["panel.coat_usd_m2"] + struct * v["panel.struct_usd_per_kg"],
                            rim_hx=v["it.hx_usd_per_kw"] * Q / 1e3,
                            it_coolant_to_rim=it_lines * v["cost.al_usd_kg"] * v["cost.panel_index"],
                            solar_for_pumps=p_extra * v["solar.usd_per_w"],
                            spin_systems=ctrl * v["panel.struct_usd_per_kg"] + case.fso_terminals * v["spin.fso_usd_per_terminal"])
                res = _finish(dict(arch="spun_ts", mode=mode, pitch_m=p, fin_mm=t * 1e3, tube_od_mm=od * 1e3, wall_mm=wall * 1e3,
                                   tube_id_mm=d_in * 1e3, area_m2=area, t_rad_mean_c=t_b, t_sat_c=t_sat, q_w_m2=Q / area,
                                   areal_kg_m2=am, pump_kw=p_extra / 1e3, pump_frac=p_extra / Q, independent_units=n,
                                   n_tubes=n, kw_per_tube=q_t / 1e3, oversize=over, capacity_lost_eol=1 - 1 / over,
                                   rim_radius_m=R, rpm=rpm, a_evap_g=a_e / 9.80665, a_rim_g=a_rim / 9.80665,
                                   a_inner_g=spin.accel(rpm, r_hub) / 9.80665, flood_limited=a_fl >= a_bo,
                                   coriolis_ratio=spin.coriolis_ratio(rpm, r_e, q_t, d_in, t_sat),
                                   centrifugal_head_kpa=spin.centrifugal_head(rpm, r_hub, R, t_sat) / 1e3, q_abs_w_m2=qa,
                                   tube_kg=n * tkm * L, usd_per_tube_flight=unit_ind + v["ts.flight_qa_usd_per_tube"]
                                   + p * l_c * v["panel.coat_usd_m2"], mass=mass, cost=cost), v, case.q_design_kw, launch)
                if best is None or res["usd_per_kw"] < best["usd_per_kw"]:
                    best = res
    return best


ARCHS = {"pumped_loop": pumped_loop, "lhp": lhp, "spun_ts": spun_ts}
ARCH_NAMES = {"pumped_loop": "Pumped NH3 loop", "lhp": "Loop heat pipes", "spun_ts": "Spun thermosiphon"}
