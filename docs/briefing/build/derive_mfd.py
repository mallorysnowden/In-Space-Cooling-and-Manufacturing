"""Re-derive numbers for the manufacturing deep-dive slides from factory_tea (read-only import, no repo writes).
Run: python3 derive_mfd.py  -> prints JSON and writes derived_mfd.json next to this script."""
import json, sys
from dataclasses import replace
sys.path.insert(0, "/home/claude/in-space-cooling-and-manufacturing/factory_tea/src")
sys.dont_write_bytecode = True
from factory_tea import factory as F, prices as P
from factory_tea.products import LINES

out = {}
def dollars(key):
    v = LINES[key].volume["base"]
    base = F.evaluate(key, v)
    rows = []
    cases = [("Aluminium price ($2.85 / $6.36 per kg)", dict(al_price=P.AL_WORLD), dict(al_price=P.AL_US * 1.2)),
             ("Volume (low / high)", dict(volume=LINES[key].volume["low"]), dict(volume=LINES[key].volume["high"])),
             ("Labour ($35 / $65 per h)", dict(plant=replace(P.Plant(), labor_usd_h=35)), dict(plant=replace(P.Plant(), labor_usd_h=65))),
             ("OEE (0.85 / 0.60)", dict(plant=replace(P.Plant(), oee=0.85)), dict(plant=replace(P.Plant(), oee=0.60))),
             ("Plant overhead (2% / 10%)", dict(plant=replace(P.Plant(), plant_overhead_frac=0.02)), dict(plant=replace(P.Plant(), plant_overhead_frac=0.10))),
             ("No job shops (own stations only)", dict(), dict(jobshop=False))]
    for label, lo, hi in cases:
        def tot(kw):
            kw = dict(kw); vol = kw.pop("volume", v)
            return F.evaluate(key, vol, **kw).total
        rows.append((label, tot(lo), tot(hi)))
    for label, attr, lo, hi in (("Toll conversion ($0.65 / $1.20 per lb)", "TOLL_CONVERSION", 0.65 / 0.4536, 1.20 / 0.4536),
                                ("Fin strip adder ($0.70 / $1.60 per lb)", "STRIP_CONVERSION", 0.70 / 0.4536, 1.60 / 0.4536)):
        orig = getattr(P, attr); vals = []
        for val in (lo, hi):
            setattr(P, attr, val); vals.append(F.evaluate(key, v).total)
        setattr(P, attr, orig)
        rows.append((label, *vals))
    orig = dict(F.STATIONS); vals = []
    for m in (0.5, 2.0):
        F.STATIONS.update({k: replace(s, capex=s.capex * m) for k, s in orig.items()})
        vals.append(F.evaluate(key, v).total); F.STATIONS.update(orig)
    rows.append(("Station capex (x0.5 / x2)", *vals))
    rows.sort(key=lambda r: -abs(r[2] - r[1]))
    return {"base_total": base.total, "base_index": base.index, "rows": [dict(input=a, at_low=b, at_high=c) for a, b, c in rows]}

for k in ("icebank", "glacier", "space"):
    out[f"sens_usd_{k}"] = dollars(k)
# ice-bank station count / steps at base volume
r = F.evaluate("icebank", LINES["icebank"].volume["base"])
out["icebank_stations"] = {k: v for k, v in r.stations.items()} if isinstance(r.stations, dict) else str(r.stations)
out["icebank_steps"] = [dict(station=s.station, cycle=s.cycle, ops=s.ops, cons=s.cons, kwh=s.kwh, y=s.y, capex=F.STATIONS[s.station].capex) for s in LINES["icebank"].steps]
out["space_steps"] = [dict(station=s.station, cycle=s.cycle, ops=s.ops, cons=s.cons, y=s.y, capex=F.STATIONS[s.station].capex) for s in LINES["space"].steps]
out["wells_steps"] = [dict(station=s.station, cycle=s.cycle, ops=s.ops, cons=s.cons, y=s.y, capex=F.STATIONS[s.station].capex) for s in LINES["wells"].steps]
out["glacier_steps"] = [dict(station=s.station, cycle=s.cycle, ops=s.ops, cons=s.cons, y=s.y, capex=F.STATIONS[s.station].capex) for s in LINES["glacier"].steps]
out["yield_icebank"] = 1.0
for s in LINES["icebank"].steps: out["yield_icebank"] *= s.y
out["lines"] = {k: dict(al_tube_kg=l.al_tube_kg, al_strip_kg=l.al_strip_kg, al_misc_kg=l.al_misc_kg, steel_kg=l.steel_tube_kg, ss_kg=l.ss_kg,
                        fluid_factory=l.fluid_kg_factory, fluid_field=l.fluid_kg_field, vol=l.volume, raw=l.raw_usd()) for k, l in LINES.items()}
out["foak_mods"] = F.FOAK_MODS
out["jobshop"] = [F.JOBSHOP_UTIL, F.JOBSHOP_MARKUP, F.JOBSHOP_SETUP_YR]
out["crf_equip"] = P.crf(0.10, 12)
json.dump(out, open("/home/claude/slides/briefing/derived_mfd.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
