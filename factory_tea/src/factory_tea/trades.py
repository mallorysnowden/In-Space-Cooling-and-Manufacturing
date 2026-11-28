"""The six process trade studies across the five applications.

1 common vs unique   2 material selection   3 extrusion make vs buy   4 NH3 vs CO2
5 factory vs field   6 manufacturing technique per step (field welds: orbital TIG / FSW / laser only)

Each function returns a list of row dicts (written to outputs/ by run.py) plus a recommendation.
"""
from __future__ import annotations

import math

from . import extrusion as X
from . import factory as F
from . import prices as P
from . import welding as W
from .fluids import CO2, NH3, c2k
from .materials import ALLOYS
from .mechanics import G, required_wall
from .products import APPS, LINES

# ---------------------------------------------------------------------------------- application conditions
# t_op_max: warmest temperature at which the unit must still hold liquid (sets the minimum fill);
# t_max: hottest uniform temperature a charged unit can see (storage, sun, shut-in) -> sealed pressure;
# dp_ext: net external pressure on the tube; liq_frac: liquid inventory as a share of tube volume.
APP = {
    "icebank": dict(name="Seasonal cold storage", od=0.080, length=12.0, t_op_max=10.0, t_max=60.0,
                    dp_ext=1000 * G * 10, joint="fsw", field_joints=0, liq_frac=0.0098, logistics=0.3,
                    t_floor_al=0.0015, t_floor_steel=0.0020, corrosion="fresh pit water; fins in winter air",
                    note="t_max 60 degC: sun-heated condenser in summer (icebank_tea design_pressure_mpa=2.6)"),
    "wells": dict(name="Geothermal heating (idle wells)", od=0.136, length=3000.0, t_op_max=50.0, t_max=110.0,
                  dp_ext=1000 * G * 3000 - 0.3e6, joint="fusion", field_joints=249, liq_frac=0.021, logistics=0.2,
                  t_floor_al=0.003, t_floor_steel=0.0055, corrosion="brine annulus against steel casing; 110 degC at depth",
                  note="geowell Case B: water-filled annulus, shut-in pressure = Psat at bottom-hole temperature"),
    "permafrost": dict(name="Permafrost stabilization", od=0.080, length=15.0, t_op_max=0.0, t_max=50.0,
                       dp_ext=0.2e6, joint="fsw", field_joints=1, liq_frac=0.0098, logistics=2.0,
                       t_floor_al=0.003, t_floor_steel=0.003, corrosion="buried in wet/saline frozen soil (coating)",
                       note="3 mm floor per permafrost_tea (code wall 2.4 mm + corrosion/handling)"),
    "glacier": dict(name="Glacier stabilization", od=0.080, length=1000.0, t_op_max=-2.0, t_max=30.0,
                    dp_ext=917 * G * 1000, joint="fsw", field_joints=83, liq_frac=0.011, logistics=10.0,
                    t_floor_al=0.002, t_floor_steel=0.002, corrosion="glacial ice/meltwater (benign); decades of shear",
                    note="dp = ice overburden at 1 km (borehole closure); charged in the field, so no tropical transit"),
    "space": dict(name="In-space cooling", od=0.01905, length=11.9, t_op_max=60.0, t_max=80.0, dp_ext=0.0,
                  joint="fsw", field_joints=0, liq_frac=0.0157, logistics=1000.0,
                  t_floor_al=0.00125, t_floor_steel=0.0005, corrosion="LEO: atomic oxygen, thermal cycling, MMOD",
                  note="logistics = launch at $1,000/kg (range $100-3,600); flight burst factor 2.5 x MDP"),
}

CANDIDATES = {
    "icebank": ["6061-T6", "L80", "6063-T6", "6005A-T61", "A333-6", "304L"],
    "wells": ["L80", "6061-T6", "J55", "2205", "6063-T6"],
    "permafrost": ["6061-T6", "L80", "6063-T6", "A333-6", "304L"],
    "glacier": ["6061-T6", "L80", "6063-T6", "6005A-T61", "A333-6", "304L"],
    "space": ["6061-T6", "L80", "6063-T6", "304L"],
}


def fill_rho(app: str, fluid) -> float:
    """Fill density [kg/m3] that keeps liquid at the warmest operating temperature."""
    a = APP[app]
    t = c2k(a["t_op_max"])
    if t >= fluid.tc:
        return float("inf")
    rho_l, rho_v = fluid.sat_densities(t)
    return rho_v + a["liq_frac"] * rho_l


def design_pressure(app: str, fluid, basis: str = "code") -> float | None:
    """Internal design pressure [Pa]. 'code' = saturation pressure at t_max (or sealed supercritical
    pressure if t_max > Tc); 'charge' = sealed pressure at the minimum fill (charge-limited design)."""
    a = APP[app]
    rho = fill_rho(app, fluid)
    if math.isinf(rho):
        return None
    t = c2k(a["t_max"])
    if basis == "code" and t < fluid.tc:
        p = fluid.psat(t)
    else:
        p = fluid.sealed_pressure(t, rho)
    return p


# Welded (as-welded HAZ) UTS, MPa (Aluminum Design Manual minimums; steels: parent UTS)
WELD_UTS = {"6063-T6": 117, "6063-T5": 117, "6005A-T61": 165, "6061-T6": 165, "3003-H14": 97,
            "1100-H14": 76, "5052-H32": 172}
FLIGHT_BURST = 2.5   # burst >= 2.5 x MDP (IN-SPACE spec; typical for pressurised flight lines)


def _space_wall(od: float, mdp: float, al) -> float:
    """Flight sizing: burst at the welded end-cap zone >= 2.5 x MDP (thin-wall Barlow)."""
    uts = WELD_UTS.get(al.name, al.uts_mpa) * 1e6
    return FLIGHT_BURST * mdp * od / (2 * uts)


# --------------------------------------------------------------------------------------- 2. materials
FACTORY_ALLOYS = ("6061-T6", "API 5CT L80-1")


def material_trade(app: str, al_price: float = P.AL_US) -> list[dict]:
    a = APP[app]
    p_int = design_pressure(app, NH3) or 0.0
    rows = []
    for key in CANDIDATES[app]:
        al = ALLOYS[key]
        joint = a["joint"] if a["field_joints"] > 0 else "parent"
        if al.family == "steel":
            joint = "parent"   # steel welds are overmatched
        floor = a["t_floor_al"] if al.family == "Al" else a["t_floor_steel"]
        if app == "space":
            floor = max(floor, _space_wall(a["od"], p_int, al))
            w = required_wall(a["od"], 0.0, 0.0, al, "parent", floor)
            w["governs"] = "flight burst" if floor > a["t_floor_al"] else "handling minimum"
        else:
            w = required_wall(a["od"], p_int, a["dp_ext"], al, joint, floor)
        kgm = w["kg_per_m"]
        raw_m = kgm * (al_price if al.family == "Al" else al.usd_kg_raw)
        tube_m = kgm * (al_price + X.toll_usd_kg() + (al.usd_kg_tube - ALLOYS["6063-T6"].usd_kg_tube)
                        if al.family == "Al" else al.usd_kg_tube)
        logistics_m = kgm * a["logistics"]
        ok_fluid = al.nh3_ok
        ok_tough = al.low_t_toughness >= (4 if app in ("glacier", "permafrost") else 2)
        ok_corr = (al.corrosion_brine >= 3) if app == "wells" else (al.corrosion_soil_water >= 2)
        ok_mass = not (app == "space" and al.family == "steel")
        feasible = w["feasible"] and w["t_m"] <= 0.15 * a["od"]
        rows.append({
            "app": app, "alloy": al.name, "family": al.family, "joint basis": joint,
            "wall_mm": round(w["t_m"] * 1e3, 2), "governs": w["governs"], "id_mm": round(w["id_m"] * 1e3, 1),
            "kg_per_m": round(kgm, 2), "raw_usd_per_m": round(raw_m, 2), "tube_usd_per_m": round(tube_m, 2),
            "logistics_usd_per_m": round(logistics_m, 2), "delivered_usd_per_m": round(tube_m + logistics_m, 2),
            "k_w_mk": al.k_w_mk, "extrudability": al.extrudability, "weldability": al.weldability,
            "low_t_toughness": al.low_t_toughness, "corrosion": al.corrosion_brine if app == "wells" else al.corrosion_soil_water,
            "passes_screens": bool(feasible and ok_fluid and ok_tough and ok_corr and ok_mass),
            "screen_notes": "; ".join(n for n, ok in (("wall > 15% OD", feasible), ("NH3", ok_fluid),
                                                       ("low-T toughness", ok_tough), ("corrosion", ok_corr),
                                                       ("mass (space)", ok_mass)) if not ok),
            "design_pressure_mpa": round(p_int / 1e6, 2), "dp_ext_mpa": round(a["dp_ext"] / 1e6, 2),
        })
    # Recommendation: the cheaper passing one of the two factory alloys (decision 2026-11-28: 6061-T6 for every
    # aluminium product, L80 for wells). The other candidates stay in the table as screened alternatives.
    passing = [r for r in rows if r["passes_screens"] and r["alloy"] in FACTORY_ALLOYS]
    best = min(passing, key=lambda r: r["delivered_usd_per_m"]) if passing else None
    for r in rows:
        r["recommended"] = bool(best and r["alloy"] == best["alloy"])
    return rows


RECOMMENDED_MATERIAL = {
    "icebank": ("6061-T6 tube, 1100/3003 wound fins", "The higher welded allowable cuts the pressure-set wall from 2.5 to 1.9 mm (-25% tube Al, ~-$35/unit vs 6063-T6), and it is the same alloy the glacier line needs, so the 80 mm family runs on one alloy and one die set; an all-Al unit avoids a galvanic couple in pit water. Keep 6063-T6 if grooved or stepped internals are needed."),
    "wells": ("API 5CT L80 steel string (keep geowell's choice)", "Collapse under a 3 km water-filled annulus governs: aluminium needs 11 mm (no weld softening) to 22-27 mm at welded joints vs 6 mm L80, and costs more per metre; Al is also anodic to the steel casing in brine."),
    "permafrost": ("6061-T6 tube (common 80 mm alloy; 6063-T6 is 4% cheaper alone) + 1100/3003 radiator fins, coated buried section", "The 3 mm handling/corrosion floor sets the wall, so alloy barely matters; using the common 80 mm alloy costs ~4% on tube and keeps one die and one weld procedure. Al toughness at -40 degC is not an issue."),
    "glacier": ("6061-T6 tube with orbital-FSW field joints (6005A-T61 as the faster-extruding alternative)", "Ice overburden (~9 MPa) governs; FSW joint strength keeps the wall at ~3.5 mm. Steel is cheaper per metre, but at ~$10/kg deep-field logistics aluminium delivers cheaper."),
    "space": ("6061-T6 tube 19.05 x 1.25 mm + 6061-T6 fin sheet (one factory alloy; 6063-T6 is the fallback)", "Aluminium beats steel at any launch price (L80 fails the mass screen). 6061 costs ~$0.6 more per tube than 6063 and conducts 167 vs 200 W/mK (~0.02 K more across the wall), negligible; it matches the fin sheet at the laser seam weld. Check the integral-saddle extrusion and seam-weld hot cracking (filler may be needed). 1.25 mm is a handling floor: burst at the welded cap zone needs only ~0.85 mm for 2.5 x MDP (NH3 at 80 degC, 4.2 MPa). 6063 extrudes the thin tube best; NH3-Al is the flight-heritage pair."),
}


# ------------------------------------------------------------------------------------------ 4. NH3 vs CO2
def fluid_trade() -> list[dict]:
    rows = []
    for app in APPS:
        a = APP[app]
        al = ALLOYS["6061-T6"]   # factory alloy for every aluminium product
        st = ALLOYS["L80" if app == "wells" else "A333-6"]
        for name, fl in (("NH3", NH3), ("CO2", CO2)):
            cond_ok = c2k(a["t_op_max"]) < fl.tc - 3
            p_code = design_pressure(app, fl, "code")
            p_charge = design_pressure(app, fl, "charge")
            row = {"app": app, "fluid": name, "condenses at t_op_max": cond_ok,
                   "t_op_max_c": a["t_op_max"], "t_max_c": a["t_max"],
                   "psat_at_t_op_max_mpa": round(fl.psat(c2k(a["t_op_max"])) / 1e6, 2) if cond_ok else None,
                   "design_p_code_mpa": round(p_code / 1e6, 2) if p_code else None,
                   "design_p_charge_limited_mpa": round(p_charge / 1e6, 2) if p_charge else None}
            if p_code:
                joint = a["joint"] if a["field_joints"] else "parent"
                if app == "space":
                    wa = required_wall(a["od"], 0.0, 0.0, al, "parent", max(a["t_floor_al"], _space_wall(a["od"], p_code, al)))
                    ws = required_wall(a["od"], 0.0, 0.0, st, "parent", max(a["t_floor_steel"], _space_wall(a["od"], p_code, st)))
                else:
                    wa = required_wall(a["od"], p_code, a["dp_ext"], al, joint, a["t_floor_al"])
                    ws = required_wall(a["od"], p_code, a["dp_ext"], st, "parent", a["t_floor_steel"])
                row.update({"al_alloy": al.name, "al_wall_mm": round(wa["t_m"] * 1e3, 2), "al_kg_per_m": round(wa["kg_per_m"], 2),
                            "steel_alloy": st.name, "steel_wall_mm": round(ws["t_m"] * 1e3, 2),
                            "steel_kg_per_m": round(ws["kg_per_m"], 2)})
                vol = math.pi / 4 * (a["od"] - 2 * wa["t_m"]) ** 2 * a["length"]
                row["charge_kg_per_unit"] = round(fill_rho(app, fl) * vol, 2)
            rows.append(row)
    return rows


FLUID_VERDICT = {
    "icebank": "NH3. CO2 works thermally (winter charging) but needs a ~8 MPa design pressure, i.e. ~2-3x the Al wall or steel. A 3-site plant holds ~6.5 t NH3 per site: whether independent sealed units count as one OSHA PSM / EPA RMP 'process' (10,000 lb) must be settled (deck slide 32); CO2 is the regulatory fallback.",
    "wells": "NH3 only. CO2 cannot condense at the 25-50 degC tops a heat pump needs (Tc 31 degC). ~770 kg/well stays under the 10,000 lb threshold.",
    "permafrost": "NH3 for the platform (thin Al wall, shared charging); CO2 is the incumbent's choice in steel and remains a customer-preference option.",
    "glacier": "NH3 base (thin wall, shared kit) but CO2 is a strong option: cold operation, non-toxic and inert if a unit breaks in the ice (environmental permitting under the Antarctic Treaty protocol); wall rises ~2x.",
    "space": "NH3 only (flight heritage with Al; CO2 is supercritical above 31 degC at radiator temperatures).",
}


# ------------------------------------------------------------------------------- 3. extrusion make vs buy
def extrusion_trade() -> dict:
    vols = [250, 500, 1000, 2000, 3000, 4000, 5000, 6000, 8000, 12000, 16000]
    curve = [{"tonnes_per_yr": v, "toll_usd_kg": round(X.toll_usd_kg(), 3), "inhouse_usd_kg": round(X.inhouse_usd_kg(v), 3)}
             for v in vols]
    mixes = {
        "near-term (1 ice-bank site, permafrost, glacier pilot, 5k space tubes)":
            {"icebank": 21_518, "permafrost": 300, "glacier": 20, "space": 5_000},
        "base (3 ice-bank sites, permafrost, glacier programme, 50k space tubes)":
            {k: LINES[k].volume["base"] for k in ("icebank", "permafrost", "glacier", "space")},
        "high (10 ice-bank sites, 2,000 glacier units, 500k space tubes)":
            {k: LINES[k].volume["high"] for k in ("icebank", "permafrost", "glacier", "space")},
    }
    pooled = []
    for label, mix in mixes.items():
        t = F.al_tube_tonnes(mix)
        cost, mode = X.best_usd_kg(t)
        pooled.append({"mix": label, "al_tube_tonnes_per_yr": round(t), "choice": mode,
                       "usd_kg_above_metal": round(cost, 2), "saving_vs_toll_usd_per_yr": round((X.toll_usd_kg() - cost) * t * 1000)})
    return {"curve": curve, "breakeven_t": round(X.breakeven_t()), "pooled": pooled,
            "toll_usd_kg": round(X.toll_usd_kg(), 2)}


# ------------------------------------------------------------------------------------ 1. common vs unique
COMMONALITY = [
    # element, icebank, wells, permafrost, glacier, space, verdict
    ("Tube alloy", "6061-T6", "L80 steel", "6061-T6", "6061-T6", "6061-T6", "One alloy (6061-T6) for 4 of 5; wells unique (L80 steel)"),
    ("Tube OD", "80 mm", "136 mm", "80 mm", "80 mm", "19 mm", "Common 80 mm die for 3; space and wells unique"),
    ("Wall set by", "pressure / floor", "collapse (3 km water)", "floor (3 mm)", "collapse (ice, 9 MPa)", "flight burst", "Unique per app"),
    ("Segment length", "12 m", "12 m", "12 m", "12 m", "11.9 m", "Common: 40 ft container / fairing"),
    ("Working fluid", "NH3", "NH3", "NH3", "NH3 (CO2 option)", "NH3", "Common"),
    ("End closure", "friction-welded caps", "bottom plug + top header", "friction-welded caps", "bottom cap only", "friction/EB caps", "Common friction welder (4 of 5)"),
    ("Internal features", "plain / grooves", "stepped reflux (SS)", "plain", "plain (reflux TBD)", "plain bore", "Mostly common; wells unique"),
    ("Condenser", "25 m2 wound fins", "heat-pump evaporator", "6-20 m2 wound fins", "~10 m2 wound fins", "0.3 mm fin sheet, laser seam-welded", "Common fin winder (3); space panel unique"),
    ("Coating / insulation", "none", "factory aerogel", "buried-section coat", "none", "white AZ-93 class", "Unique per app"),
    ("Leak test", "He, factory", "gas decay, field", "He, factory", "gas decay, field", "He 1e-9, flight", "Two classes: factory He / field decay"),
    ("Charging", "factory", "field", "field (long units)", "field", "factory (flight purity)", "Common station design; location differs"),
    ("Field joints per unit", "0", "249", "1", "83", "0", "Common orbital kit for 3 (steel TIG vs Al FSW heads)"),
    ("QA level", "industrial", "industrial + PAUT", "industrial", "industrial + PAUT", "flight", "Space unique (cleanroom cell)"),
]


def commonality_rows() -> list[dict]:
    keys = ("element",) + APPS + ("verdict",)
    return [dict(zip(keys, r)) for r in COMMONALITY]


# ------------------------------------------------------------------------------------- 5. factory vs field
def factory_field_rows() -> list[dict]:
    rows = [
        {"app": "icebank", "factory": "extrude, cut, clean, caps, fins, He leak, bake, charge, seal, NCG test, racks of 36",
         "field": "crane racks into the pit (no welds)", "field_joints_per_unit": 0, "charged": "factory"},
        {"app": "wells", "factory": "buy OCTG, trim/bevel, reflux internals, aerogel ending before each weld seam, clean, cap/purge",
         "field": "orbital weld + PAUT at the wellhead, lower, gas strength/decay test (no He), evacuate, charge ~770 kg NH3",
         "field_joints_per_unit": 249, "charged": "field"},
        {"app": "permafrost", "factory": "units <= 12 m sealed and charged; longer units as capped segments with coated buried section",
         "field": "drill/place; long units: 1-2 orbital FSW joints + local charge/test", "field_joints_per_unit": 1, "charged": "factory (<=12 m) / field"},
        {"app": "glacier", "factory": "12 m 6061 segments, end prep, bottom cap, condenser with fins",
         "field": "hot-water drill; 83 orbital FSW joints + PAUT while lowering; leak test, evacuate, charge on site",
         "field_joints_per_unit": 83, "charged": "field"},
        {"app": "space", "factory": "everything: sealed, charged, tested tube-fin panels in a cleanroom cell",
         "field": "launch-site integration; on-orbit deployment only (no on-orbit welds)", "field_joints_per_unit": 0, "charged": "factory"},
    ]
    for r in rows:
        h = W.joint_hours_per_unit(r["app"], r["field_joints_per_unit"])
        r["field_weld_station_hours_per_unit"] = round(h, 1) if h else 0.0
    return rows


def glacier_programme(units: int = 19_000, season_days: int = 90, hours_per_day: float = 20.0) -> dict:
    """Field-welding scale of the full Thwaites programme (deck slide 25)."""
    h = W.joint_hours_per_unit("glacier", 83)
    lower_h = 1000 / 300   # lowering ~300 m/h between joints (assumption)
    unit_h = h + lower_h
    station_seasons = units * unit_h / (season_days * hours_per_day)
    return {"joints_total": units * 83, "station_hours_per_unit": round(unit_h, 1),
            "station_seasons": round(station_seasons), "stations_for_10_seasons": math.ceil(station_seasons / 10)}


# --------------------------------------------------------------------------------- 6. technique per step
TECHNIQUES = [
    ("Tube forming", "Porthole-die extrusion, 6061-T6 press-quenched + aged",
     "Seamless (drawn) tube for higher codes; steel: buy OCTG (wells)", "Lowest cost per kg; internal grooves/stepped profiles in one pass; seam welds acceptable at these pressures (code check)"),
    ("Cutting / end prep", "Cold saw + CNC end-prep (cap seat or weld bevel)", "Laser/plasma cut", "Repeatable bevels hold fit-up for orbital welds"),
    ("Cleaning / drying", "Alkaline clean + deoxidise + DI rinse + hot-air dry (precision clean for space)", "Solvent vapour degrease", "NH3 tolerates no water/oil: residues make non-condensable gas"),
    ("End closure", "Rotary friction welding of machined caps (EB or friction for flight)", "TIG cap welds", "Solid state, ~45 s, no porosity, fully automatic"),
    ("Fill port and seal", "Al fill tube: cold-weld pinch-off + TIG/laser tip seal", "Crimp + ultrasonic seal", "Heat-pipe industry standard; helium re-check after seal"),
    ("Fins / panels", "Helical tension-wound 1100/3003 strip (ice bank, permafrost, glacier); space: 0.3 mm 6061 sheet laser seam-welded to an extruded tube saddle", "Extruded integral-fin tube; brazed or adhesive-bonded panels; FSW only if the fin is >= ~1 mm", "Winding is fast and cheap; a 0.3 mm sheet is too thin to friction-stir, so laser seam welding gives the metallurgical bond"),
    ("Internal features", "Extruded grooves; SS stepped-reflux rings + guide pipe (wells)", "Inserted wick screens", "No wick needed in gravity/centrifugal thermosiphons"),
    ("Leak test", "Hard-vacuum helium (sealed units; 1e-9 mbar L/s for flight); gas strength + decay test in the field (wells, glacier)", "Accumulation He; bubble", "He is fastest/most sensitive in the factory; Mallory chose compressed gas (no He) at the wellhead"),
    ("Bake-out and charging", "Multi-port vacuum bake (80-120 degC) + gravimetric NH3 charge", "Volumetric charge", "Charge accuracy sets both performance and the sealed-tube pressure (charge-limited design)"),
    ("NCG / function test", "Hot-bath evaporator + IR camera on condenser, 100% of sealed units", "Sample testing", "Catches NCG and dry-out before shipping"),
    ("Coating / insulation", "PEO or epoxy powder on buried sections; factory aerogel + low-e film ending at weld bands (wells); white silicate/AZ-93 class spray (space)", "Field wrap", "Factory quality, less field time"),
    ("Inspection, marking, packing", "Laser serial + QR, data record per unit; racks of 36 in 40 ft containers", "Labels", "Traceability for warranty and failure analysis"),
    ("Field joints", "See field-weld comparison (orbital TIG steel; orbital FSW aluminium; none in space)", "-", "Limited to orbital TIG, orbital FSW, orbital laser"),
]


def technique_rows() -> list[dict]:
    keys = ("step", "chosen", "alternatives", "why")
    return [dict(zip(keys, r)) for r in TECHNIQUES]
