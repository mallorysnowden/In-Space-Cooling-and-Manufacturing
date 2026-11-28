"""Hand checks for the in-space business TEA (tea/space_radiators.py)."""
from pathlib import Path

import pytest

from tea import space_radiators as m
from tea.inputs import base_values, load_params

ROOT = Path(__file__).resolve().parents[1]
V = base_values({**load_params(ROOT / "inputs" / "conventions.toml"), **load_params(ROOT / "inputs" / "space_radiators.toml")})


def test_launch_price_by_hand():
    assert m.launch_price(V, 2030) == pytest.approx(800)
    assert m.launch_price(V, 2032) == pytest.approx(800 * 0.85 ** 2)
    assert m.launch_price(V, 2060) == pytest.approx(100)          # floor


def test_value_based_price_by_hand():
    L = 500.0
    pl = 1032 / 0.8 + 363 + 6.84 * L                               # 5,073
    lhp = 3600 / 0.8 + 6.55 * L                                    # 7,775
    price = min(pl, lhp) * 0.85 - (181 + 6.68 * L)                 # 4,312 - 3,521 = 791
    assert m.installed(V, "mw", L)["price"] == pytest.approx(price)
    assert price == pytest.approx(791.05, abs=0.1)


def test_mw_class_not_served_at_2030_launch_price():
    # at $800/kg, launch mass makes our customer-side cost so large that the value price is below NOAK cost
    i = m.installed(V, "mw", 800.0)
    assert i["price"] < V["trade.ours_cost_mw"]


def test_foak_multiplier_by_hand():
    # 20 % learning over 100x experience: (1/100)^-log2(1/0.8) = 4.40
    mults = m.multipliers(V, V["learning.first_year_experience"])
    assert mults["hardware"] == pytest.approx(100 ** 0.32193, rel=1e-3)
    assert m.multipliers(V, 1e6)["qa"] == 1.0


def test_run_shape_and_final_revenue_by_hand():
    r = m.run(V)
    assert [y.phase for y in r.years[:3]] == ["R&D"] * 3
    # final year (2041): market capped at 3,000 MW; ramp 0.40; all three classes served at $134/kg
    L = m.launch_price(V, 2041)
    kw = {"mw": 3e6 * 0.25, "mid": 3e6 * 0.45, "rack": 3e6 * 0.30}
    by_hand = sum(kw[c] * V[f"spin.compat_{c}"] * 0.40 * m.installed(V, c, L)["price"] for c in kw)
    assert r.years[-1].revenue == pytest.approx(by_hand, rel=1e-9)
    assert r.full_scale_revenue < V["scale.big_enough_revenue"]
