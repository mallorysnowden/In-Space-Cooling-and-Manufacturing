"""Bottom-up factory cost model: finished / raw-material index per product line, alone or pooled.

index = manufactured cost at the factory gate / raw-material cost, where
  manufactured cost = raw materials
                    + semi-finished conversion (extruded tube, fin strip, purchased steel tube premium)
                    + station costs (capital charge, maintenance, floor space - allocated by machine minutes)
                    + direct + indirect labour + energy + consumables
                    + scrap (net of metal credit) + plant overhead.
It excludes SG&A and margin (reported separately), freight, installation and field work - the same scope the
moonshot TEAs give "raw x index". Stations are discrete: the number of stations of a type is
ceil(machine minutes / available minutes), so low volumes carry idle capital. Pooling lets lines that share a
station family (al80: icebank, permafrost, glacier) share stations and the extrusion press.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

from . import extrusion as X
from . import prices as P
from .materials import ALLOYS
from .products import LINES, Line


@dataclass(frozen=True)
class Station:
    capex: float
    m2: float
    cleanroom: bool = False


# Automated NOAK stations (assumptions; analogs in README). Cleanroom floor costs 3x.
STATIONS = {
    "cut_prep": Station(300e3, 40), "clean": Station(1.5e6, 300), "end_close": Station(0.9e6, 60),
    "fin_wind": Station(0.7e6, 80), "coat_buried": Station(1.2e6, 250), "leak_he": Station(1.4e6, 120),
    "bake_charge": Station(1.8e6, 250), "func_test": Station(0.6e6, 150), "mark_pack": Station(0.5e6, 300),
    "cut_bevel_steel": Station(0.4e6, 60), "clean_steel": Station(0.6e6, 200), "internals": Station(0.5e6, 150),
    "insulate": Station(1.0e6, 200), "mark_pack_steel": Station(0.5e6, 400),
    "clean_flight": Station(1.0e6, 80, True), "end_close_flight": Station(1.2e6, 40, True),
    "fsw_panel": Station(2.5e6, 120, True), "leak_flight": Station(1.2e6, 60, True),
    "bake_charge_flight": Station(1.5e6, 80, True), "coat_flight": Station(1.5e6, 150, True),
    "flight_qa": Station(3.5e6, 150, True), "mark_pack_flight": Station(0.3e6, 60, True),
    # industrial-grade versions of the space element (same hardware, no cleanroom or flight QA)
    "fsw_panel_ind": Station(2.0e6, 120), "coat_ind": Station(0.8e6, 150),
    # scenario B only (scenarios.py): shrink-fit steel tool joints on threaded aluminium well segments
    "tool_joint_al": Station(0.8e6, 120),
}

FOAK_MODS = dict(capex=0.4, cycle=3.0, ops=3.0, yield_pow=3.0, hours=4000.0, oee=0.6)
JOBSHOP_UTIL = 0.60    # a contract shop keeps shared equipment ~60% busy across customers (assumption)
JOBSHOP_MARKUP = 1.25  # shop overhead and profit on machine time (assumption)
JOBSHOP_SETUP_YR = 25_000.0  # per outsourced step per year: set-ups, fixtures, first-article, lot charges (assumption)


@dataclass
class Result:
    line: str
    volume: float
    raw: float
    semis: float
    capital: float
    labor: float
    energy: float
    consumables: float
    scrap: float
    overhead: float
    extrusion_mode: str
    extrusion_usd_kg: float
    stations: dict

    @property
    def total(self) -> float:
        return (self.raw + self.semis + self.capital + self.labor + self.energy + self.consumables
                + self.scrap + self.overhead)

    @property
    def index(self) -> float:
        return self.total / self.raw

    def breakdown(self) -> dict:
        return {k: getattr(self, k) for k in ("raw", "semis", "capital", "labor", "energy", "consumables",
                                               "scrap", "overhead")}


def _avail_min(plant: P.Plant, foak: bool) -> float:
    hours = FOAK_MODS["hours"] if foak else plant.hours_per_year
    oee = FOAK_MODS["oee"] if foak else plant.oee
    return hours * 60 * oee


def _step_mods(foak: bool):
    m = FOAK_MODS
    return (m["cycle"], m["ops"], m["capex"], m["yield_pow"]) if foak else (1.0, 1.0, 1.0, 1.0)


def station_minutes(volumes: dict, foak: bool = False, lines: dict | None = None) -> dict:
    """Total machine minutes per station type for a {line: units/yr} mix."""
    lines = lines or LINES
    cyc, *_ = _step_mods(foak)
    out: dict[str, float] = {}
    for key, v in volumes.items():
        for s in lines[key].steps:
            out[s.station] = out.get(s.station, 0.0) + s.cycle * cyc * v
    return out


def station_annual_cost(minutes: dict, plant: P.Plant, foak: bool) -> dict:
    """{station: (n stations, annual fixed $)} for a pool of machine minutes."""
    _, _, capex_mod, _ = _step_mods(foak)
    avail = _avail_min(plant, foak)
    crf_e, crf_b = P.crf(plant.rate, plant.equip_life), P.crf(plant.rate, plant.building_life)
    out = {}
    for st, mins in minutes.items():
        s = STATIONS[st]
        n = max(1, math.ceil(mins / avail)) if mins > 0 else 0
        floor = n * s.m2 * plant.building_usd_m2 * (3.0 if s.cleanroom else 1.0)
        out[st] = (n, n * s.capex * capex_mod * (crf_e + plant.maint_frac) + floor * crf_b)
    return out


def al_tube_tonnes(volumes: dict, lines: dict | None = None) -> float:
    lines = lines or LINES
    return sum(lines[k].al_tube_kg * v for k, v in volumes.items()) / 1000


# FOAK non-recurring cost (tooling, dies, fixtures, process qualification, first-article and certification)
# amortised over the FOAK volume (assumptions; reported separately from the production index).
FOAK_NRE = {"icebank": (3.0e6, 21_518), "wells": (2.0e6, 10), "permafrost": (1.0e6, 1_000),
            "glacier": (1.5e6, 50), "space": (8.0e6, 5_000), "space_ind": (3.0e6, 5_000)}


# 6061-T6 extrudes at about half the speed of 6063-T6; the factory alloy is 6061-T6, so every extruded tube carries
# this conversion premium unless a scenario passes its own `ext_premium`.
AL_EXT_PREMIUM = ALLOYS["6061-T6"].usd_kg_tube - ALLOYS["6063-T6"].usd_kg_tube   # +$0.30/kg


def evaluate(key: str, volume: float, *, pool: dict | None = None, extrusion: str = "auto",
             plant: P.Plant = P.Plant(), foak: bool = False, al_price: float = P.AL_US,
             jobshop: bool = True, lines: dict | None = None, toll_only: tuple = (),
             ext_premium: dict | None = None) -> Result:
    """Index of one line at `volume` units/yr. `pool` = {line: units/yr} sharing stations and the press
    (must include this line); default = this line alone.
    Scenario options (scenarios.py): `lines` replaces the product-line table; lines in `toll_only` always buy
    toll tube and are left out of the pooled press tonnage (a section the in-house press cannot make);
    `ext_premium` = {line: extra $/kg of extruded tube}; None = AL_EXT_PREMIUM on every Al line (6061-T6)."""
    lines = lines or LINES
    line: Line = lines[key]
    pool = dict(pool) if pool else {key: volume}
    pool[key] = volume
    cyc, ops_mod, _, ypow = _step_mods(foak)
    # stations shared within the pool (only lines of the same family share a station type)
    fam_pool = {k: v for k, v in pool.items() if lines[k].family == line.family}
    minutes = station_minutes(fam_pool, foak, lines)
    costs = station_annual_cost(minutes, plant, foak)
    capital = 0.0
    jobshop_steps = []
    avail = _avail_min(plant, foak)
    one = station_annual_cost({st: 1.0 for st in minutes}, plant, foak)   # cost of a single station
    for s in line.steps:
        own = s.cycle * cyc * volume
        n, annual = costs[s.station]
        dedicated = annual * own / minutes[s.station] / volume
        js = one[s.station][1] / (avail / (FOAK_MODS["oee"] if foak else plant.oee) * JOBSHOP_UTIL) \
            * s.cycle * cyc * JOBSHOP_MARKUP
        js += JOBSHOP_SETUP_YR / volume
        if jobshop_ok := (jobshop and js < dedicated):
            jobshop_steps.append(s.station)
        capital += js if jobshop_ok else dedicated
    labor = sum(s.ops * ops_mod * s.cycle * cyc for s in line.steps) / 60 * plant.labor_usd_h * (1 + plant.indirect_frac)
    energy = sum(s.kwh for s in line.steps) * plant.elec_usd_kwh
    cons = sum(s.cons for s in line.steps)
    # semi-finished conversion
    al_pool_t = al_tube_tonnes({k: v for k, v in pool.items() if lines[k].al_tube_kg > 0 and k not in toll_only},
                               lines)
    if line.al_tube_kg > 0:
        if foak:
            ext_usd, mode = X.toll_usd_kg(small_lot=True), "toll (small lot)"
        elif key in toll_only:
            ext_usd, mode = X.toll_usd_kg(), "toll (section beyond in-house press)"
        else:
            ext_usd, mode = X.best_usd_kg(al_pool_t, extrusion, plant=plant, al_price=al_price)
        ext_usd += AL_EXT_PREMIUM if ext_premium is None else ext_premium.get(key, 0.0)
    else:
        ext_usd, mode = 0.0, "n/a"
    semis = (line.al_tube_kg * ext_usd + line.al_misc_kg * X.toll_usd_kg()
             + line.al_strip_kg * P.STRIP_CONVERSION
             + line.steel_tube_kg * (P.OCTG_US - P.HRC_US) + line.ss_kg * (4.0 - P.SS_RAW))
    raw = line.raw_usd(al_price)
    y = 1.0
    for s in line.steps:
        y *= s.y ** ypow
    scrap_credit = (line.al_kg * al_price * 0.85 + line.steel_tube_kg * P.HRC_US * 0.3)
    process = semis + capital + labor + energy + cons
    scrap = (1 / y - 1) * (raw + process) - (1 / y - 1) * scrap_credit
    overhead = plant.plant_overhead_frac * (process + scrap)
    stations = {st: (0 if st in jobshop_steps else costs[st][0]) for st in {s.station for s in line.steps}}
    return Result(key, volume, raw, semis, capital, labor, energy, cons, scrap, overhead, mode, ext_usd, stations)


def scenario(volumes: dict, pooled: bool, extrusion: str = "auto", foak: bool = False,
             plant: P.Plant = P.Plant(), jobshop: bool = True, **kw) -> dict[str, Result]:
    out = {}
    for k, v in volumes.items():
        if v <= 0:
            continue
        out[k] = evaluate(k, v, pool=volumes if pooled else None, extrusion=extrusion, plant=plant, foak=foak,
                          jobshop=jobshop, **kw)
    return out


def foak_index_with_nre(key: str, volume: float | None = None, **kw) -> tuple[float, float]:
    """(FOAK production index, FOAK index incl. amortised NRE)."""
    nre, n = FOAK_NRE[key]
    v = volume if volume is not None else LINES[key].volume["foak"]
    r = evaluate(key, v, foak=True, **kw)
    return r.index, (r.total + nre / n) / r.raw


def index_curve(key: str, volumes: list[float], **kw) -> list[float]:
    return [evaluate(key, v, **kw).index for v in volumes]


def with_plant(**kw) -> P.Plant:
    return replace(P.Plant(), **kw)
