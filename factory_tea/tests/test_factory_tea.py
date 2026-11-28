"""factory_tea tests. Each module checks at least one number worked by hand."""
import math

import pytest

from factory_tea import extrusion as X
from factory_tea import factory as F
from factory_tea import prices as P
from factory_tea import trades as T
from factory_tea import welding as W
from factory_tea.fluids import CO2, NH3, c2k
from factory_tea.materials import ALLOYS
from factory_tea.mechanics import collapse_pressure, mass_per_m, required_wall, wall_for_collapse, wall_for_pressure
from factory_tea.products import APPS, LINES


# ------------------------------------------------------------------------------------------------ fluids
@pytest.mark.parametrize("fluid,t_c,nist_mpa", [(NH3, 40.0, 1.5549), (NH3, 0.0, 0.4294), (NH3, 80.0, 4.1425),
                                                 (CO2, 0.0, 3.4851), (CO2, 20.0, 5.7291), (CO2, -40.0, 1.0045)])
def test_psat_matches_nist(fluid, t_c, nist_mpa):
    # NIST Chemistry WebBook saturation pressures; PR within 1.5%
    assert fluid.psat(c2k(t_c)) / 1e6 == pytest.approx(nist_mpa, rel=0.015)


def test_ammonia_shut_in_pressure_matches_geowell():
    # geowell_tea Case B reports a 76 bar shut-in (stagnation) pressure at 110 degC
    assert NH3.psat(c2k(110)) / 1e5 == pytest.approx(76.26, rel=0.02)


def test_charge_limited_ammonia_is_below_saturation():
    # 6 kg/m3 fill at 60 degC is below the saturated-vapour density (~20 kg/m3): single-phase, P << Psat
    p = NH3.sealed_pressure(c2k(60), 6.0)
    assert p < 0.5 * NH3.psat(c2k(60))
    # ideal-gas hand check: 6 * 8.314 * 333.15 / 0.017031 = 0.976 MPa; real gas a little lower
    assert p / 1e6 == pytest.approx(0.976, rel=0.08)


def test_co2_supercritical_sealed_pressure():
    assert CO2.min_fill_rho(c2k(40)) == float("inf")            # no liquid above Tc
    assert CO2.sealed_pressure(c2k(60), 150) > CO2.psat(c2k(25))  # still well above 6 MPa


# --------------------------------------------------------------------------------------------- mechanics
def test_reproduces_geowell_l80_wall():
    # geowell Case B: 136 mm OD string in a 3 km water-filled annulus -> 6.0 mm L80 wall
    dp = 1000 * 9.80665 * 3000 - NH3.psat(c2k(-5))
    t = wall_for_collapse(0.136, dp, ALLOYS["L80"], "parent", t_min=0.0055, step=0.0005)
    assert t == pytest.approx(0.006, abs=1e-6)


def test_hoop_wall_by_hand():
    # t = P D / (2 (S + 0.4 P)) = 2.6 x 80 / (2 x (41 + 1.04)) = 2.474 mm
    assert wall_for_pressure(0.080, 2.6e6, ALLOYS["6063-T6"]) * 1e3 == pytest.approx(2.474, rel=1e-3)


def test_aluminium_well_string_needs_far_thicker_wall():
    dp = 1000 * 9.80665 * 3000
    al = required_wall(0.136, 7.6e6, dp, ALLOYS["6061-T6"], "fsw", 0.003)
    st = required_wall(0.136, 7.6e6, dp, ALLOYS["L80"], "parent", 0.0055)
    assert al["t_m"] > 3 * st["t_m"]


def test_collapse_formula_elastic_by_hand():
    # x = OD/t = 20: elastic = 2E/(1-nu^2)/(x(x-1)^2) = 2*68.9e9/0.8911/(20*361) = 21.42 MPa; yield = 2*276e6*19/400 = 26.2 MPa
    p = collapse_pressure(0.080, 0.004, ALLOYS["6061-T6"])
    assert p / 1e6 == pytest.approx(0.8 * 21.42, rel=0.01)


# -------------------------------------------------------------------------------------------- extrusion
def test_toll_price_by_hand():
    # billet upcharge $0.20/lb + conversion $0.925/lb = $1.125/lb = $2.480/kg
    assert X.toll_usd_kg() == pytest.approx(1.125 / 0.4536, rel=1e-6)


def test_inhouse_beats_toll_only_at_scale():
    be = X.breakeven_t()
    assert 2_000 < be < 8_000
    assert X.inhouse_usd_kg(8_000) < X.toll_usd_kg() < X.inhouse_usd_kg(1_000)


# ---------------------------------------------------------------------------------------------- factory
def test_icebank_raw_by_hand():
    # tube 2700*pi/4*(0.08^2-0.0752^2)*12 = 18.96 kg; fins 25*0.474 = 11.85 kg; caps 1 kg; NH3 0.297 kg
    ln = LINES["icebank"]
    assert ln.al_tube_kg == pytest.approx(18.96, abs=0.01)
    assert ln.raw_usd() == pytest.approx((18.96 + 11.85 + 1.0) * 5.3 + 0.297 * 0.6, abs=0.1)


def test_icebank_labour_by_hand():
    # sum(ops x cycle) = 0.4+0.3+0.75+1.25+0.75+1.0+0.2+0.4 = 5.05 operator-min; x $48/h x 1.35 = $5.45
    r = F.evaluate("icebank", LINES["icebank"].volume["base"])
    assert r.labor == pytest.approx(5.05 / 60 * 48 * 1.35, rel=1e-6)


def test_noak_index_below_repo_assumption_and_foak_higher():
    for k in ("icebank", "wells", "glacier"):
        noak = F.evaluate(k, LINES[k].volume["base"]).index
        foak, foak_nre = F.foak_index_with_nre(k)
        assert 1.3 < noak < 2.5
        assert foak > noak and foak_nre > foak


def test_pooling_helps_small_lines():
    base = {k: LINES[k].volume["base"] for k in APPS}
    alone = F.evaluate("permafrost", base["permafrost"]).index
    pooled = F.evaluate("permafrost", base["permafrost"], pool=base).index
    assert pooled < 0.8 * alone


def test_flight_grade_costs_more_than_industrial():
    assert F.evaluate("space", 50_000).total > F.evaluate("space_ind", 50_000).total + 100


# ----------------------------------------------------------------------------------------------- trades
def test_every_trade_covers_all_five_apps():
    assert set(T.APP) == set(APPS)
    assert {r["app"] for r in T.fluid_trade()} == set(APPS)
    assert {r["app"] for r in T.factory_field_rows()} == set(APPS)
    assert all(set(APPS) <= set(r) for r in T.commonality_rows())
    assert set(T.RECOMMENDED_MATERIAL) == set(APPS) and set(T.FLUID_VERDICT) == set(APPS)


def test_material_picks():
    pick = {app: next(r["alloy"] for r in T.material_trade(app) if r["recommended"]) for app in APPS}
    assert pick["wells"] == "API 5CT L80-1"
    assert pick["glacier"] == "6061-T6"
    assert pick["space"] == "6063-T6"
    space = next(r for r in T.material_trade("space") if r["alloy"] == "6063-T6")
    assert space["wall_mm"] == pytest.approx(1.25)


def test_co2_ruled_out_for_wells_and_space():
    rows = {(r["app"], r["fluid"]): r for r in T.fluid_trade()}
    assert not rows[("wells", "CO2")]["condenses at t_op_max"]
    assert not rows[("space", "CO2")]["condenses at t_op_max"]
    assert rows[("icebank", "CO2")]["al_wall_mm"] > 2 * rows[("icebank", "NH3")]["al_wall_mm"]


def test_glacier_field_joint_count():
    g = T.glacier_programme()
    assert g["joints_total"] == 19_000 * 83
    # 83 joints x 12 min = 16.6 h + 1,000 m / 300 m/h = 3.33 h -> 19.9 h per unit
    assert g["station_hours_per_unit"] == pytest.approx(19.9, abs=0.05)
    assert W.joint_hours_per_unit("wells", 249) == pytest.approx(249 * 25 / 60)
