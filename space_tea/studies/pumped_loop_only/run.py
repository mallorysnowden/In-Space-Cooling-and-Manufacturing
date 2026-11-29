"""Scenario, 29 Nov 2026: price against the pumped loop only (loop heat pipes dropped as an alternative).

Same business TEA (tea/space_radiators.py) and inputs; the only change is that the value-based price is
pumped-loop installed cost x (1 - discount) - our extras, instead of min(pumped loop, loop heat pipes).
Writes results/space_radiators_pl_only/. The base model is unchanged.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tea import space_radiators as m  # noqa: E402
from tea.framework.report import write_report  # noqa: E402
from tea.inputs import base_values, load_meta, load_params  # noqa: E402

_orig = m.installed


def installed_pl_only(v, cls, L):
    d = _orig(v, cls, L)
    ours_non_product = d["ours_at_price"] - d["price"]
    price = d["pumped_loop"] * (1 - v["company.price_discount"]) - ours_non_product
    return {**d, "price": price, "ours_at_price": price + ours_non_product, "best_alternative": d["pumped_loop"]}


m.installed = installed_pl_only
params = {**load_params(ROOT / "inputs" / "conventions.toml"), **load_params(ROOT / "inputs" / "space_radiators.toml")}
meta = {**load_meta(ROOT / "inputs" / "conventions.toml"), **load_meta(ROOT / "inputs" / "space_radiators.toml")}
v = base_values(params)
print(write_report(m.run(v), params, v, m.run, ROOT / "results" / "space_radiators_pl_only", meta, m.breakevens(v), None))
