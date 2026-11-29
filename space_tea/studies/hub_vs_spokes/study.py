"""Hub radiator vs radiating spokes, 1 MW case, on the space_tea model with corrected vane view factors.
Options
  A0  model as published: compute at hub, IT coolant piped to rim HX, spokes radiate, vane view 0.90 (assumed)
  A   same, vane view from Monte Carlo geometry (8 vanes)
  A4  same, 4 taller vanes
  A'  compute on the rim, chips are the evaporators (direct), spokes radiate (GIF's compute + model's radiator)
  B   GIF: compute on the rim (direct), bare transport spokes, radiator hub (vanes r 0.5-4 m) using heat pipes
"""
import math, sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "src"))
from space_tea.cases import CASES, base_values
from space_tea.architectures import spun_ts, pumped_loop, lhp, _oversize, mmod_rate, mmod_dc_mm, ts_wall, q_abs, RHO_AL
from space_tea.radiator import panel_flux, panel_areal_mass, tube_kg_per_m
from space_tea import spin
from vf import vf

case = CASES["stampede"]; Q = case.q_design_kw * 1e3
V = base_values()

def spun_view(v, mode, N, ri=2.0, ro=13.9):
    f = 0.9
    for _ in range(6):
        r = spun_ts(case, {**v, "env.view_eff_spun": f}, mode)
        H = r["area_m2"] / (N * (v["ts.segment_m"] - v["ts.l_evap_m"] - v["ts.l_adiabatic_m"]))
        fn = vf(N, ri, ro, H, n=150_000)
        if abs(fn - f) < 0.005: break
        f = fn
    r = spun_ts(case, {**v, "env.view_eff_spun": f}, mode)
    r["view"] = f; r["H"] = H
    return r

def inertia_ratio(m_hub, m_rim, R, m_rad, ri, ro, H):
    # axial vs transverse moment of inertia; hub bus as a 4 m x 4 m cylinder, rim mass as a thin ring, vanes uniform in r, z
    r2 = (ro**3 - ri**3) / (3 * (ro - ri))
    Ia = m_hub * 2.0**2 / 2 + m_rim * R**2 + m_rad * r2
    It = m_hub * (2.0**2 / 4 + 4.0**2 / 12) + m_rim * R**2 / 2 + m_rad * (r2 / 2 + H**2 / 12)
    return Ia / It

def summarize(name, r, L, extra_note=""):
    kg = sum(r["mass"].values()); hw = sum(r["cost"].values())
    return dict(name=name, kg_kw=kg / 1e3, hw_kw=hw / 1e3, inst=(hw + kg * L) / 1e3, note=extra_note)

def option_Aprime(v, N=8, rim_frac=0.5):
    r = spun_view(v, "direct", N)
    for k in ("rim_hx", "it_coolant_to_rim", "solar_for_pumps"):
        r["mass"][k] = 0.0; r["cost"][k] = 0.0
    r["mass"]["spin_propellant"] *= 4.0      # rack mass moves to the rim (I up ~4x)
    return r

def option_B(v, N=8, r_in=0.5, r_out=4.0, R=13.9, a_rim_g=0.5, hp_od=0.0127, hp_qL=500.0, hp_usd_m=25.0, hp_unit_usd=150.0):
    t_sat = v["it.t_return_c"] - v["ts.dt_evap"]               # chips are the evaporators (direct)
    t_hp = t_sat - v["ts.dt_cond"] - 1.5                         # spoke condenser -> hub HX -> heat-pipe evaporator
    t_b = t_hp - 2.0 - 1.0                                       # heat-pipe evaporation + condensation
    qa = q_abs(v, case, spun=True)
    w = r_out - r_in
    best = None
    for p in (0.04, 0.05, 0.06, 0.08, 0.10, 0.12, 0.15):
        for t in (0.0003, 0.0004, 0.0005, 0.0006, 0.0008, 0.0010):
            f = 0.5
            for _ in range(6):
                q_pan = panel_flux(t_b + 273.15, p, hp_od, t, v["env.eps"], qa, f)
                area = Q / q_pan
                H = area / (N * w)
                fn = vf(N, r_in, r_out, H, n=60_000)
                if abs(fn - f) < 0.01: break
                f = fn
            q_hp = q_pan * p * w
            if q_hp * w / 2 > hp_qL:          # capillary limit (Q x effective length)
                continue
            wall = 0.0009
            hp_kgm = tube_kg_per_m(hp_od, wall) * 1.3                # grooves + wick
            n_hp0 = area / (p * w)
            lam = mmod_rate(v, mmod_dc_mm(wall)) * hp_od * w * v["life.years"]
            over = _oversize(lam, int(n_hp0)); area *= over; n_hp = math.ceil(n_hp0 * over)
            am = panel_areal_mass(p, hp_od, t, hp_kgm, v["panel.coat_kg_m2_side"], v["panel.struct_kg_m2_spun"], v["panel.deploy_frac_spun"])
            fin_al = t * RHO_AL * (p - hp_od) / p * area; tube_al = n_hp * hp_kgm * w
            struct = am * area - fin_al - tube_al - 2 * v["panel.coat_kg_m2_side"] * area
            # transport spokes: 25.4 mm, flooding-limited at the rim
            od = 0.0254; wl = ts_wall(v, od); d_in = od - 2 * wl
            rpm = spin.rpm_for(a_rim_g * 9.80665, R); a_e = spin.accel(rpm, R - v["ts.l_evap_m"])
            q_t = v["ts.flood_margin"] * spin.flooding_q_max(d_in, a_e, t_sat, v["ts.flooding_C"])
            Ls = R - r_out
            lam_s = mmod_rate(v, mmod_dc_mm(wl)) * od * Ls * v["life.years"]
            n_s = math.ceil(Q / q_t); over_s = _oversize(lam_s, n_s); n_s = math.ceil(Q * over_s / q_t)
            tkm = tube_kg_per_m(od, wl)
            spokes_kg = n_s * tkm * Ls
            raw_s = tkm * Ls * v["cost.al_usd_kg"]
            mass = dict(hub_radiator=am * area, transport_spokes=spokes_kg, hub_hx=v["it.hx_kg_per_kw"] * Q / 1e3,
                        spin_control=v["spin.control_frac"] * (case.spacecraft_kg + am * area), despun_optics=case.fso_terminals * v["spin.fso_kg_per_terminal"],
                        spin_propellant=0.1 * Q / 1e3, ammonia=0.09 * Q / 1e3)
            cost = dict(hub_panels=fin_al * v["cost.al_usd_kg"] * v["cost.raw_conversion"] + area * v["panel.coat_usd_m2"] + struct * v["panel.struct_usd_per_kg"],
                        heat_pipes=n_hp * (tube_al / n_hp * v["cost.al_usd_kg"] * v["cost.raw_conversion"] + hp_usd_m * w + hp_unit_usd + v["ts.flight_qa_usd_per_tube"]),
                        transport_spokes=n_s * (raw_s * v["cost.raw_conversion"] + Ls * v["cost.usd_per_tube_m"] + v["ts.flight_qa_usd_per_tube"]),
                        hub_hx=v["it.hx_usd_per_kw"] * Q / 1e3,
                        spin_systems=mass["spin_control"] * v["panel.struct_usd_per_kg"] + case.fso_terminals * v["spin.fso_usd_per_terminal"])
            r = dict(mass=mass, cost=cost, area_m2=area, H=H, view=f, n_hp=n_hp, n_spokes=n_s, kw_per_spoke=q_t / 1e3, rpm=rpm, t_b=t_b, p=p, t=t,
                     a_inner_g=spin.accel(rpm, r_in) / 9.80665)
            inst = sum(mass.values()) * 500 + sum(cost.values())
            if best is None or inst < best[0]:
                best = (inst, r)
    return best[1]

if __name__ == "__main__":
    out = []
    a0 = spun_ts(case, V); a0["view"] = 0.9; a0["H"] = a0["area_m2"] / (8 * 10.7)
    A = spun_view(V, "cdu", 8); A4 = spun_view(V, "cdu", 4); Ap = option_Aprime(V); Ap4 = option_Aprime(V, N=4); B = option_B(V)
    pl, lh = pumped_loop(case, V), lhp(case, V); pld, lhd = pumped_loop(case, V, "direct"), lhp(case, V, "direct")
    rows = [("A0 model as published (8 vanes, view 0.90 assumed)", a0), ("A  same, view from geometry (8 vanes)", A),
            ("A4 same, 4 taller vanes", A4), ("A' compute on rim, chips evaporate, 8 vanes", Ap),
            ("A'4 compute on rim, 4 vanes", Ap4), ("B  GIF: compute on rim, radiator hub (heat pipes)", B)]
    for L in (100, 500):
        print(f"\n--- launch ${L}/kg ---")
        best_cdu = min(pl["hardware_usd"] + pl["total_kg"] * L, lh["hardware_usd"] + lh["total_kg"] * L) / 1e3
        best_dir = min(pld["hardware_usd"] + pld["total_kg"] * L, lhd["hardware_usd"] + lhd["total_kg"] * L) / 1e3
        print(f"best alternative installed $/kW: via heat exchanger {best_cdu:,.0f}; cold plates direct {best_dir:,.0f}")
        for nm, r in rows:
            s = summarize(nm, r, L); base = best_dir if ("rim" in nm) else best_cdu
            print(f"{nm:55s} {s['kg_kw']:5.2f} kg/kW  hw ${s['hw_kw']:6,.0f}  installed ${s['inst']:6,.0f}  ratio {s['inst']/base:4.2f}  "
                  f"view {r['view']:.2f}  H {r['H']:.0f} m  area {r['area_m2']:,.0f} m2")
    print("\nB detail:", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in B.items() if k not in ("mass", "cost")})
    print("  B mass kg/kW", {k: round(x / 1e3, 2) for k, x in B["mass"].items()}); print("  B cost $/kW", {k: round(x / 1e3) for k, x in B["cost"].items()})
    print("  A' mass kg/kW", {k: round(x / 1e3, 2) for k, x in Ap["mass"].items()})
    print("  A  mass kg/kW", {k: round(x / 1e3, 2) for k, x in A["mass"].items()})
    for nm, r, rr in (("A ", A, 0.0), ("A4", A4, 0.0), ("A'", Ap, 0.5), ("A'4", Ap4, 0.5)):
        m_rad = r["mass"]["panels"]; ms = case.spacecraft_kg
        print(nm, "inertia ratio axial/transverse", round(inertia_ratio(ms * (1 - rr), ms * rr, 13.9, m_rad, 2.0, 13.9, r["H"]), 2))
    print("B  inertia ratio", round(inertia_ratio(case.spacecraft_kg * 0.5, case.spacecraft_kg * 0.5, 13.9, B["mass"]["hub_radiator"], 0.5, 4.0, B["H"]), 2))
    print("alts cdu:", round(pl["kg_per_kw"], 2), round(pl["hw_usd_per_kw"]), "|", round(lh["kg_per_kw"], 2), round(lh["hw_usd_per_kw"]),
          " direct:", round(pld["kg_per_kw"], 2), round(pld["hw_usd_per_kw"]), "|", round(lhd["kg_per_kw"], 2), round(lhd["hw_usd_per_kw"]))
