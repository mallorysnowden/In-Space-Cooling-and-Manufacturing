"""Hand checks for space_tea. Each module has at least one number worked out by hand."""
import math

import pytest

from space_tea import envelope, spin
from space_tea.architectures import lhp, mmod_dc_mm, pumped_loop, spun_ts, CP_NH3_L, SAT
from space_tea.cases import CASES, base_values
from space_tea.environment import R_EARTH, SIGMA_SB, absorbed_flux, earth_view_factor
from space_tea.props import saturation_table
from space_tea.radiator import fin_heat, fin_heat_exact, panel_flux

V = base_values()


def test_ammonia_psat_matches_nist():
    # NIST: NH3 saturation pressure at 40 degC = 1.5549 MPa
    assert saturation_table("ammonia").psat(313.15) == pytest.approx(1.5549e6, rel=0.02)


def test_view_factor_nadir_and_zenith():
    h = 600e3
    assert earth_view_factor(h, 0.0) == pytest.approx((R_EARTH / (R_EARTH + h)) ** 2, rel=5e-3)
    assert earth_view_factor(h, 180.0) == pytest.approx(0.0, abs=1e-9)
    # by hand: eps F q_IR + alpha F albedo S f = 0.9*0.25*237 + 0.2*0.25*0.3*1361*0.1 = 53.3 + 2.04
    assert absorbed_flux(0.25, 0.9, 0.2, 0.1) == pytest.approx(55.37, rel=1e-3)


def test_fin_table_matches_exact_and_thick_fin_is_isothermal():
    for args in [(330.0, 0.07, 0.0003, 167.0, 0.9, 60.0), (300.0, 0.03, 0.0008, 167.0, 0.88, 80.0)]:
        assert fin_heat(*args) == pytest.approx(fin_heat_exact(*args), rel=5e-3)
    # a 50 mm thick fin is isothermal: panel flux = 2 (eps sigma T^4 - q_abs) x view efficiency
    T, qa = 330.0, 60.0
    by_hand = 2 * (0.9 * SIGMA_SB * T ** 4 - qa) * 0.95
    assert panel_flux(T, 0.15, 0.019, 0.05, 0.9, qa, 0.95) == pytest.approx(by_hand, rel=5e-3)


def test_spin_acceleration_by_hand():
    # 4 rpm: omega = 0.41888 rad/s; at 35 m: 0.17546 * 35 = 6.141 m/s2 = 0.626 g
    assert spin.accel(4, 35) / 9.80665 == pytest.approx(0.626, abs=1e-3)
    assert spin.rpm_for(spin.accel(3.3, 12.0), 12.0) == pytest.approx(3.3)


def test_flooding_kutateladze_by_hand():
    # large bore (D* > 30) uses Kutateladze only: Q = C hfg A (sigma a drho)^0.25 / (rv^-1/4 + rl^-1/4)^2
    p = spin.props(50.0)
    d, a = 0.30, 9.80665
    by_hand = 3.2 * p["h_fg"] * math.pi * d * d / 4 * (p["sigma"] * a * (p["rho_l"] - p["rho_v"])) ** 0.25 / (
        p["rho_v"] ** -0.25 + p["rho_l"] ** -0.25) ** 2
    assert spin.flooding_q_max(d, a, 50.0) == pytest.approx(by_hand, rel=1e-9)
    # small bore (D* < 30) is Wallis-limited: Q = 0.725 hfg A sqrt(a D drho) / (rv^-1/4 + rl^-1/4)^2
    d = 0.0166
    wallis = 0.725 * p["h_fg"] * math.pi * d * d / 4 * math.sqrt(a * d * (p["rho_l"] - p["rho_v"])) / (
        p["rho_v"] ** -0.25 + p["rho_l"] ** -0.25) ** 2
    assert spin.flooding_q_max(d, a, 50.0) == pytest.approx(wallis, rel=1e-9)


def test_slide26_heads_by_hand():
    # centrifugal head 5 -> 35 m at 2 rpm: rho_l * omega^2 * (35^2 - 5^2) / 2
    T = 53.5
    w = 2 * 2 * math.pi / 60
    assert spin.centrifugal_head(2, 5, 35, T) == pytest.approx(spin.props(T)["rho_l"] * w * w * 1200 / 2)
    c = envelope.check_slide26(T)
    assert c["b"]["ratio_vs_grooved"][0] > 100       # the slide's ~270x is within the grooved-wick range
    assert c["b"]["ratio_vs_lhp"][1] < 5             # but an LHP wick is the same order


def test_mmod_critical_diameter_by_hand():
    assert mmod_dc_mm(0.001) == pytest.approx((1 / 3.73) ** 0.947)


def test_pumped_loop_energy_and_pump_power():
    r = pumped_loop(CASES["stampede"], V)
    # rejected heat at the mean radiator flux covers the design load including the MMOD margin
    assert r["area_m2"] * r["q_w_m2"] == pytest.approx(CASES["stampede"].q_design_kw * 1e3, rel=1e-9)
    # pump power by hand: m = Q / (cp dT); P = (m / rho) dp / eta
    dT = V["it.dt_glide"]
    m = 1e6 / (CP_NH3_L * dT)
    rho = float(SAT.rhol((V["it.t_return_c"] - V["it.dt_hx"] - dT / 2) + 273.15))
    assert r["pump_kw"] == pytest.approx(m / rho * V["pl.dp_kpa"] * 1e3 / V["pl.pump_eff"] / 1e3, rel=1e-6)


def test_spun_ts_respects_flooding_and_bond_limits():
    r = spun_ts(CASES["stampede"], V)
    assert r["n_tubes"] * r["kw_per_tube"] == pytest.approx(1000 * r["oversize"], rel=1e-6)
    a_evap = r["a_evap_g"] * 9.80665
    assert r["kw_per_tube"] * 1e3 <= V["ts.flood_margin"] * spin.flooding_q_max(r["tube_id_mm"] / 1e3, a_evap, r["t_sat_c"]) * 1.001
    assert r["a_rim_g"] <= V["ts.a_rim_max_g"] + 1e-9
    assert r["a_inner_g"] * 9.80665 >= spin.a_for_bond(r["tube_id_mm"] / 1e3, r["t_sat_c"], V["ts.bond_min"]) * 0.999


def test_lhp_capillary_budget():
    r = lhp(CASES["starmind"], V)
    assert r["independent_units"] >= math.ceil(250 / V["lhp.q_max_kw"])
    assert r["cap_head_kpa"] == pytest.approx(2 * spin.props(r["t_sat_c"])["sigma"] / 1.2e-6 / 1e3, rel=1e-6)


def test_low_spin_design_by_hand():
    """Low-spin bound (inboard end 5 m, rim <= 0.1 g): kinematics and wall checked by hand."""
    from space_tea.run import DESIGNS, _design_overrides
    v = {**V, **_design_overrides("low_spin")}
    r = spun_ts(CASES["stampede"], v)
    hi = spun_ts(CASES["stampede"], V)
    R = 5.0 + V["ts.segment_m"]                       # 16.9 m
    assert r["rim_radius_m"] == pytest.approx(R)
    assert r["a_rim_g"] <= 0.1 + 1e-9
    # rpm from the evaporator acceleration at r_e = R - l_evap: omega = sqrt(a / r)
    r_e = R - V["ts.l_evap_m"]
    omega = math.sqrt(r["a_evap_g"] * 9.80665 / r_e)
    assert r["rpm"] == pytest.approx(omega * 60 / (2 * math.pi), rel=1e-6)
    # inboard acceleration scales with radius: a_in = a_evap * 5 / r_e  (~0.026 g)
    assert r["a_inner_g"] == pytest.approx(r["a_evap_g"] * 5.0 / r_e, rel=1e-6)
    assert 0.02 <= r["a_inner_g"] <= 0.1 and 2.0 < r["rpm"] < 2.4
    # wall: P D / (2 x 43 MPa) at the 85 degC hot case = 1.37 mm for 25.4 mm, rounded up to 1.5 mm
    p = spin.props(V["ts.design_c"])["p"]
    assert r["tube_od_mm"] == pytest.approx(25.4)
    assert p * 0.0254 / (2 * 43e6) == pytest.approx(1.37e-3, abs=0.02e-3)
    assert r["wall_mm"] == pytest.approx(1.5)
    # heavier than high spin by > 1 kg/kW, hardware cost within 5%
    assert r["kg_per_kw"] - hi["kg_per_kw"] > 1.0
    assert abs(r["hw_usd_per_kw"] / hi["hw_usd_per_kw"] - 1) < 0.05
    assert DESIGNS["low_spin"]["ts.a_rim_max_g"] == 0.1
