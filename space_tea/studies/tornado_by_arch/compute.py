"""Tornado inputs, 29 Nov 2026: installed $/kW (hardware + launch) of the spun thermosiphon (high spin) and of the pumped
ammonia loop, each input swung across its low / high range from cases.PARAMS. 1 MW case, $500/kg launch. Launch price
itself is left out (it moves everything; the launch-price rows on the deck show it). For the thermosiphon the hub radius
stays at its base optimum unless the input is one that sets it (same rule as run.tornado)."""
import csv, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from space_tea.architectures import ARCHS
from space_tea.cases import CASES, PARAMS, base_values
from space_tea.run import HUB_KEYS

CK = sys.argv[1] if len(sys.argv) > 1 else "stampede"
v = base_values()
c = CASES[CK]
L = 500.0
t0 = time.time()
ts0 = ARCHS["spun_ts"](c, v, "direct", L)
pl0 = ARCHS["pumped_loop"](c, v, "direct", L)
hub = ts0["hub_radius_m"]
rows = []
for key, p in PARAMS.items():
    if p.low is None or p.high is None or key.startswith("launch."):
        continue
    for arch, base in (("spun_ts", ts0), ("pumped_loop", pl0)):
        fixed = {} if (arch == "pumped_loop" or key in HUB_KEYS) else {"ts.hub_radius_float": 0, "ts.hub_radius_m": hub}
        out = []
        for x in (p.low, p.high):
            r = ARCHS[arch](c, {**v, **fixed, key: x}, "direct", L)
            out.append(float("nan") if r is None else r["usd_per_kw"])
        rows.append(dict(arch=arch, input=key, unit=p.unit, low=p.low, high=p.high, base=round(base["usd_per_kw"], 1),
                         at_low=round(out[0], 1), at_high=round(out[1], 1), swing=round(abs(out[1] - out[0]), 1)))
out = Path(__file__).with_name(f"tornado_{CK}.csv")
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
print(out, len(rows), f"{time.time() - t0:.0f}s", round(ts0["usd_per_kw"]), round(pl0["usd_per_kw"]))
