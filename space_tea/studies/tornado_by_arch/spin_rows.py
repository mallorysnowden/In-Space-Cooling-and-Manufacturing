"""Spin-rate row for the tornado: the rim-gravity cap sets how fast the vehicle may spin (the optimiser then picks the
cheapest design under it, hub re-optimised). Low end 0.1 g = the low-spin design (~2 rpm); high end 1.5 g."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from space_tea.architectures import ARCHS
from space_tea.cases import CASES, base_values
CK = sys.argv[1] if len(sys.argv) > 1 else "stampede"
v = base_values()
for g in (0.1, 0.5, 1.5):
    r = ARCHS["spun_ts"](CASES[CK], {**v, "ts.a_rim_max_g": g}, "direct", 500.0)
    print(g, round(r["rpm"], 2), round(r["usd_per_kw"], 1), round(r["kg_per_kw"], 2), round(r["hub_radius_m"], 1), round(r["a_rim_g"], 2))
