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
    # 6061-T6, 1.89 mm wall: tube 2700*pi/4*(0.08^2-0.07622^2)*12 = 15.03 kg; fins 25*0.474 = 11.85 kg; caps 1 kg; NH3 0.297 kg
    ln = LINES["icebank"]
    assert ln.al_tube_kg == pytest.approx(15.03, abs=0.01)
    assert ln.raw_usd() == pytest.approx((15.03 + 11.85 + 1.0) * 5.3 + 0.297 * 0.6, abs=0.1)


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
    assert pick["space"] == "6061-T6" and pick["icebank"] == "6061-T6" and pick["permafrost"] == "6061-T6"
    space = next(r for r in T.material_trade("space") if r["alloy"] == "6061-T6")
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


# ---------------------------------------------------------------------- scenarios: one line vs two lines
from factory_tea import scenarios as S  # noqa: E402


def test_scenario_line_variants_by_hand():
    # icebank_tea wall_m(): 2.6 MPa x 40 mm / 55 MPa (6061-T6 welded allowable) = 1.891 mm
    assert S.ICE_WALL_6061 == pytest.approx(0.001891, abs=1e-6)
    # Al string, 136 x 27.2 mm x 3,000 m: 2700 x pi/4 x (0.136^2 - 0.0816^2) x 3000 = 75.3 t
    assert S.WELLS_AL.al_tube_kg == pytest.approx(2700 * math.pi / 4 * (0.136 ** 2 - 0.0816 ** 2) * 3000, rel=1e-9)
    assert S.WELLS_AL.al_tube_kg / 1000 == pytest.approx(75.3, abs=0.1)
    assert S.WELLS_AL.steel_tube_kg == 0 and S.WELLS_AL.family != "steel"


def test_defaults_unchanged_by_scenario_options():
    # the scenario keywords must not move the published pooled indices
    r = F.scenario({k: LINES[k].volume["base"] for k in APPS}, pooled=True)
    assert r["icebank"].index == pytest.approx(1.77, abs=0.01)
    assert r["wells"].index == pytest.approx(2.06, abs=0.01)


def test_one_line_vs_two_lines_structure():
    b, c = S.line_results("B"), S.line_results("C")
    assert set(b["lines"]) == {"aluminium"} and set(b["lines"]["aluminium"]["products"]) == set(APPS)
    assert set(c["lines"]) == {"aluminium", "steel"} and c["lines"]["steel"]["products"] == ["wells"]
    # the Al well tube cannot run on the 7-8 inch press: always toll, kept out of the press tonnage
    assert b["products"]["wells"]["extrusion"].startswith("toll")
    assert b["lines"]["aluminium"]["al_tube_t_yr"] < 5_000
    # each line carries its own fixed crew
    assert c["lines"]["steel"]["fixed_staff_usd_yr"] == S.LINE_STAFF_USD


def test_two_lines_differ_only_in_the_wells():
    # since 2026-11-28 both lines use 6061-T6 for every aluminium product; only the well string changes
    b, c = S.line_results("B")["products"], S.line_results("C")["products"]
    assert c["wells"]["price_usd"] < 0.5 * b["wells"]["price_usd"]       # steel string vs 75 t Al string
    for k in ("icebank", "permafrost", "glacier", "space"):
        assert abs(c[k]["price_usd"] / b[k]["price_usd"] - 1) < 0.02     # same 6061 element, crew split differs


def test_price_level_index_is_cost_plus_sga():
    p = S.line_results("C")["products"]["icebank"]
    assert p["index_price"] == pytest.approx(p["index_cost"] * 1.25)


def test_glacier_unit_basis_by_hand():
    from factory_tea import app_bridges as A
    ix = {"B": S.line_results("B")["products"], "C": S.line_results("C")["products"]}
    g = A.glacier(ix)["C"]
    hand = ix["C"]["glacier"]["price_usd"] + 83 * 150 + 10 * (LINES["glacier"].al_kg + 50) + 50 * 0.6
    assert g["usd_per_unit"] == pytest.approx(hand)
    assert g["thwaites_usd"] == pytest.approx(19_000 * hand)


def test_scenario_headlines_consistent():
    # outputs/scenario_headlines.json is written by app_bridges.py (needs the moonshot TEAs; ~2 min)
    import json
    from pathlib import Path
    path = Path(__file__).resolve().parents[1] / "outputs" / "scenario_headlines.json"
    if not path.exists():
        pytest.skip("run python -m factory_tea.app_bridges first")
    r = json.loads(path.read_text())
    ib, gw, gl = r["icebank"], r["geowell"], r["glacier"]
    assert ib["A"]["usd_mwh"] == pytest.approx(170, abs=1)          # icebank_tea RESULTS.md: 170 vs 259
    assert max(ib["B"]["usd_mwh"], ib["C"]["usd_mwh"]) < ib["A"]["usd_mwh"]
    assert ib["C"]["usd_mwh"] == pytest.approx(ib["B"]["usd_mwh"], rel=0.01)   # both 6061-T6
    assert gw["A"]["noak_usd_mwh"] == pytest.approx(107.1, abs=0.2)  # geowell lever step 1
    assert gw["A"]["all_levers_usd_mwh"] == pytest.approx(69.0, abs=0.2)
    assert not gw["B"]["feasible"] and gw["B_threaded"]["feasible"]
    assert gw["B_threaded"]["noak_usd_mwh"] > gw["C"]["noak_usd_mwh"]
    for s in ("A", "B", "C"):
        assert gl[s]["usd_per_km2"] == pytest.approx(60 * gl[s]["usd_per_unit"])
