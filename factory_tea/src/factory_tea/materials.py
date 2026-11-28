"""Candidate tube and fin alloys: properties, code-level allowables, price and qualitative ratings.

Property sources (typical / minimum values; screening only):
- Aluminium: Aluminum Association "Aluminum Standards and Data"; Aluminum Design Manual (ADM 2020) Table A.3.4
  welded strengths (6061-T6 / 6005A-T61 welded Ftu 24 ksi, Fty 15 ksi; 6063-T6 welded Ftu 17 ksi, Fty 8 ksi);
  MatWeb typical values. Welded allowable stresses follow ASME B31.3-style S = min(Ftu,w/3, 2/3 Fty,w) and are
  approximate; moonshot icebank_tea uses 43 MPa for welded 6000-series.
- FSW: AA6061-T6 friction-stir joints reach ~70-80% of parent UTS (e.g. PMC8538613, Materials 2021) vs
  ~55-60% for GTAW/GMAW (ADM welded minimums); FSW HAZ yield is taken as 0.55 x parent (assumption from
  hardness profiles), fusion HAZ = ADM welded Fty.
- Steels: API 5CT (J55 379 MPa, L80 552 MPa min yield); ASTM A333 Gr 6 (241 MPa yield, impact-tested to
  -45 degC); ASME B31.3 Table A-1 allowables (A333-6 ~138 MPa; 304L ~115 MPa; 2205 ~207 MPa, approximate).
- Prices: Al = metal (shared_assumptions) + billet/strip upcharge; OCTG $3.03/kg (GMK Center Sep 2026);
  A333-6 seamless ~OCTG-level (assumption); 304L ~$5.5/kg, 316L ~$6.5/kg, 2205 ~$9/kg welded/seamless tube
  (assumption from the moonshot geowell 304 basis of $3-4/kg strip/tube plus 2026 nickel and duplex premiums).
Ratings are 1 (poor) - 5 (excellent) judgments, stated in the README.
"""
from __future__ import annotations

from dataclasses import dataclass

from . import prices as P


@dataclass(frozen=True)
class Alloy:
    name: str
    family: str           # "Al" or "steel"
    yield_mpa: float      # parent, min/typical
    uts_mpa: float
    weld_yield_fusion: float  # HAZ/weld yield after GTAW/laser (fusion)
    weld_yield_fsw: float     # after friction stir / friction (solid state)
    allow_welded_mpa: float   # code-level allowable for welded tube under internal pressure (approx.)
    e_gpa: float
    nu: float
    rho: float
    k_w_mk: float
    usd_kg_raw: float     # raw-material price used for the index (metal basis)
    usd_kg_tube: float    # purchased finished tube, $/kg (for "buy" comparisons)
    nh3_ok: bool
    co2_ok: bool
    low_t_toughness: int  # 1-5: behaviour at -40..-50 degC (Al: no ductile-brittle transition)
    corrosion_soil_water: int
    corrosion_brine: int
    extrudability: int    # 1-5 (grooves, thin walls, stepped internals); steels = 1 (rolled/pierced, not extruded)
    weldability: int
    note: str


AL_TUBE_BUY = P.AL_US + P.BILLET_UPCHARGE + P.TOLL_CONVERSION   # bought extruded tube, $/kg

ALLOYS = {
    "6063-T6": Alloy("6063-T6", "Al", 214, 241, 55, 118, 41, 68.9, 0.33, 2700, 200, P.AL_US, AL_TUBE_BUY,
                     True, True, 5, 3, 1, 5, 4,
                     "Best extrudability (thin walls, grooves, stepped reflux); lowest strength; welded allowable ~6 ksi"),
    "6063-T5": Alloy("6063-T5", "Al", 145, 186, 55, 80, 41, 68.9, 0.33, 2700, 209, P.AL_US, AL_TUBE_BUY,
                     True, True, 5, 3, 1, 5, 4, "Press-quenched; cheapest temper; same welded strength as T6"),
    "6005A-T61": Alloy("6005A-T61", "Al", 225, 260, 103, 124, 55, 70.0, 0.33, 2700, 190, P.AL_US,
                       AL_TUBE_BUY + 0.15, True, True, 5, 3, 1, 4, 4,
                       "Middle ground: near-6061 welded strength, extrudes ~1.5x faster than 6061"),
    "6061-T6": Alloy("6061-T6", "Al", 276, 310, 103, 152, 55, 68.9, 0.33, 2700, 167, P.AL_US,
                     AL_TUBE_BUY + 0.30, True, True, 5, 3, 1, 3, 4,
                     "Strongest common 6xxx; slower to extrude (~half 6063 speed); best for FSW joints"),
    "3003-H14": Alloy("3003-H14", "Al", 145, 150, 41, 41, 28, 68.9, 0.33, 2730, 160, P.AL_US,
                      P.AL_US + P.STRIP_CONVERSION, True, True, 5, 4, 2, 4, 5, "Fin strip; more corrosion-resistant than 1100"),
    "1100-H14": Alloy("1100-H14", "Al", 117, 124, 34, 34, 23, 68.9, 0.33, 2710, 222, P.AL_US,
                      P.AL_US + P.STRIP_CONVERSION, True, True, 5, 3, 1, 5, 5, "Fin strip (icebank_tea fins); highest k"),
    "5052-H32": Alloy("5052-H32", "Al", 193, 228, 90, 130, 48, 70.3, 0.33, 2680, 138, P.AL_US,
                      P.AL_US + P.STRIP_CONVERSION, True, True, 5, 5, 3, 1, 4,
                      "Marine-grade sheet/fins; poor extrudability; good for fins in salt/brine air"),
    "J55": Alloy("API 5CT J55", "steel", 379, 517, 379, 379, 140, 207, 0.30, 7850, 50, P.HRC_US, P.OCTG_US * 0.95,
                 True, True, 2, 2, 2, 1, 4, "Cheapest OCTG grade; no impact requirement; thicker wall than L80"),
    "L80": Alloy("API 5CT L80-1", "steel", 552, 655, 552, 552, 172, 207, 0.30, 7850, 45, P.HRC_US, P.OCTG_US,
                 True, True, 3, 2, 3, 1, 3,
                 "geowell_tea string; controlled hardness (sour service); weld procedure needs pre/post-heat control"),
    "A333-6": Alloy("ASTM A333 Gr 6", "steel", 241, 414, 241, 241, 138, 203, 0.30, 7850, 50, P.HRC_US, P.OCTG_US,
                    True, True, 4, 2, 2, 1, 5, "Low-temperature carbon steel pipe, Charpy-tested at -45 degC"),
    "304L": Alloy("304L", "steel", 170, 485, 170, 170, 115, 193, 0.29, 8000, 16, P.SS_RAW, 5.5,
                  True, True, 5, 5, 3, 1, 5, "Austenitic; tough to cryogenic T; chloride SCC risk in hot brine"),
    "316L": Alloy("316L", "steel", 170, 485, 170, 170, 115, 193, 0.29, 8000, 16, P.SS_RAW * 1.25, 6.5,
                  True, True, 5, 5, 4, 1, 5, "Better pitting resistance than 304L"),
    "2205": Alloy("Duplex 2205", "steel", 450, 620, 450, 450, 207, 200, 0.30, 7800, 19, P.SS_RAW * 1.6, 9.0,
                  True, True, 3, 5, 5, 1, 3, "Brine/CO2 corrosion and strength; costly; toughness limited below ~-50 degC"),
}
