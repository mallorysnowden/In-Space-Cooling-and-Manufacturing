"""Field (orbital) welding processes, limited to orbital TIG, orbital friction stir and orbital laser beam.

Per joint type: weld + set-up time, joint efficiency, fit-up, capex, environment and inspection.
Sources:
- Steel orbital FSW feasibility: Hereon portal FSW on API X65/Inconel 625 clad pipe, 310.5 mm x 9 mm, 2 mm/s,
  45-50 kN axial force, pcBN tool, exit hole unresolved, machine overheating after 327 s (Sci. Rep. 2023;
  https://pmc.ncbi.nlm.nih.gov/articles/PMC10314897/).
- Laser-hybrid girth welds: Yb fibre/MAG hybrid 7 kW, 9 mm single pass at 1.8 m/min; Nd:YAG hybrid 1.0 m/min
  (TWI, 2005; https://www.twi-global.com/technical-knowledge/published-papers/yb-fibre-laser-mag-hybrid-processing-for-welding-of-pipelines-july-2005).
- In-space laser welding: NASA-OSU reduced-gravity laser beam welding flight experiment (AWS Welding Journal,
  Apr 2025; https://www.aws.org/magazines-and-media/welding-journal/wj-apr-25-feature-01-sowards-nasa/).
- Al joint efficiencies: ADM welded minimums (6061-T6 welded Ftu 24 ksi vs 42 ksi parent = 57%); FSW 6061-T6
  ~70-80% (e.g. https://pmc.ncbi.nlm.nih.gov/articles/PMC8538613/).
- geowell_tea: single automated weld station, ~25 min weld + PAUT + lower per 12 m steel segment, $150/weld.
Times, capex and fit-up figures are otherwise assumptions (README).
"""
from __future__ import annotations

PROCESSES = ("orbital TIG", "orbital FSW", "orbital laser")

# Generic process attributes
ATTRIBUTES = [
    {"criterion": "Joint efficiency, 6xxx Al (% parent UTS)", "orbital TIG": "~55-60% (ADM welded minimum 57%)",
     "orbital FSW": "~70-80% (solid state, no porosity)", "orbital laser": "~60-65% (narrower HAZ; porosity risk)"},
    {"criterion": "Joint efficiency, carbon steel", "orbital TIG": "~100% (overmatched filler); multi-pass",
     "orbital FSW": "Feasibility only: pcBN tools, 45-50 kN, exit hole unsolved", "orbital laser": "~100%; 6-9 mm in one pass (hybrid)"},
    {"criterion": "Fit-up tolerance", "orbital TIG": "Tolerant (~1 mm gap with filler)",
     "orbital FSW": "Flush ends, rigid clamps, internal backing mandrel", "orbital laser": "Tight: <0.1-0.2 mm (autogenous); ~1 mm with hybrid arc"},
    {"criterion": "Equipment capex per station", "orbital TIG": "$80-150k", "orbital FSW": "$0.6-1.5M (Al)",
     "orbital laser": "$0.8-2M (6-10 kW fibre source, chiller, enclosure)"},
    {"criterion": "Wind / cold field use", "orbital TIG": "Needs gas-shield enclosure; steel preheat in cold",
     "orbital FSW": "Insensitive (no gas, no arc)", "orbital laser": "Enclosure for gas and laser safety"},
    {"criterion": "In vacuum (on orbit)", "orbital TIG": "No: needs shielding gas",
     "orbital FSW": "Process works, but reaction frame + internal mandrel impractical on sealed tubes",
     "orbital laser": "Yes: flown in reduced-gravity tests; metal vapour fouls optics"},
    {"criterion": "Inspection", "orbital TIG": "PAUT / RT", "orbital FSW": "PAUT (kissing bonds hard to see on RT)",
     "orbital laser": "PAUT / RT"},
    {"criterion": "Maturity for pipe girth welds", "orbital TIG": "Mature (steel and Al)",
     "orbital FSW": "Mature in factories for Al; field orbital is niche", "orbital laser": "Field-trialled on steel pipelines"},
]

# Minutes per joint: weld + set-up/clamp + PAUT (lowering of the string not included)
JOINT_TYPES = {
    "wells": {"desc": "L80 136 x 6 mm girth weld at the wellhead (250/well)",
              "orbital TIG": 25.0, "orbital FSW": None, "orbital laser": 12.0, "recommend": "orbital TIG now; laser-hybrid at NOAK",
              "why": "Steel: TIG is proven and fit-up tolerant (geowell base: ~25 min incl. PAUT). Laser-hybrid halves the cycle if factory bevels hold fit-up. Steel FSW is not field-ready."},
    "glacier": {"desc": "6061-T6 80 x 3.5 mm at the borehole head, -30 degC, wind (83/unit)",
                "orbital TIG": 14.0, "orbital FSW": 12.0, "orbital laser": 11.0, "recommend": "orbital FSW",
                "why": "Best Al joint efficiency, so the collapse-governed wall is thinnest (3.5 vs 5.1 mm fusion); no gas or arc in wind; matches the repo's friction-stir field joint."},
    "permafrost": {"desc": "6063/6061 80 x 3 mm joint on long units (1-2/unit)",
                   "orbital TIG": 13.0, "orbital FSW": 12.0, "orbital laser": 11.0, "recommend": "orbital FSW (shared kit with glacier)",
                   "why": "Few joints, so share the glacier FSW kit; repo prices it at $150/joint incl. local charge and test."},
    "space": {"desc": "6063-T6 19 x 1.25 mm on orbit (default: none)",
              "orbital TIG": None, "orbital FSW": None, "orbital laser": 8.0, "recommend": "none by design; orbital laser only if forced",
              "why": "Sealed tubes sized to the fairing need no joints. On orbit TIG cannot shield and FSW needs a mandrel; laser is the only candidate, and it then needs on-orbit leak test + charge."},
    "icebank": {"desc": "none (factory-sealed 12 m units)", "orbital TIG": None, "orbital FSW": None,
                "orbital laser": None, "recommend": "none", "why": "Sealed, charged and tested in the factory."},
}


DEFAULT_PROCESS = {"wells": "orbital TIG", "glacier": "orbital FSW", "permafrost": "orbital FSW",
                   "space": "orbital laser", "icebank": None}


def joint_hours_per_unit(app: str, joints: int, process: str | None = None) -> float | None:
    """Station hours of field welding per unit (weld + set-up + PAUT; lowering excluded)."""
    proc = process or DEFAULT_PROCESS[app]
    if proc is None or JOINT_TYPES[app].get(proc) is None:
        return None
    return joints * JOINT_TYPES[app][proc] / 60
