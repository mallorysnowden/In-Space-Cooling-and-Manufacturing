"""The five Project Siphon product lines: unit definition, bill of materials, volumes and factory steps.

Unit designs come from thermosyphon-moonshot b7a3baa wherever a TEA exists:
- icebank: icebank_tea/costs.py + store.py (80 mm OD, 9 m evaporator + 3 m condenser, 25 m2 1100 fins at
  0.474 kg/m2, 1 kg caps/fill port/insert, 0.033 kg NH3 per m of evaporator; 21,518 units per 100 MW site).
- wells: geowell_tea outputs/case_b_nd (L80 string 136 mm x 6 mm x 3,000 m, 57.7 t steel, ~0.8-1.0 km factory
  aerogel, stepped reflux 1.4 kg/m stainless, ~770 kg NH3, 12 m segments).
- permafrost: permafrost_tea model.py/cases.py (80 mm x 3 mm; built here in 6061-T6, the common factory alloy, 12 m evaporator + 3 m riser -> one field
  joint, 6 m2 radiator for a thermopile, coated buried section).
- glacier: deck slides 23-25 (~1 km units, evaporator ~20 m above the bed, 170-300 W/unit, ~19,000 units for
  Thwaites). No TEA in the repo; the wall comes from mechanics (ice overburden) in trades.py.
- space: siphon-shared/space_product_spec.json (IN-SPACE worker): 19.05 x 1.25 mm x 11.9 m tube (6061-T6 since v1.1),
  6061-T6 0.6 mm fin at 0.15 m pitch, white coating, 40 g NH3.

Factory aluminium is 6061-T6 for every product (one alloy, one billet stock; decision 2026-11-28); its
slower press speed is priced as AL_EXT_PREMIUM on extruded tube (factory.evaluate). Wells are L80 steel.

Factory steps are per unit at NOAK (automated stations). Cycle = machine minutes per unit; ops = operators
attending the station while it runs; cons = consumables $/unit (incl. bought-in coating material, caps
machining, gases, packaging); kwh per unit; y = step yield. Station capex/footprint are in factory.STATIONS.
All step numbers are assumptions (analogs: HVAC coil and heat-exchanger lines, OCTG finishing, heat-pipe
manufacture), listed in the README with their reasoning.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from . import prices as P


@dataclass(frozen=True)
class Step:
    station: str
    cycle: float    # machine minutes per unit
    ops: float = 0.5
    cons: float = 0.0
    kwh: float = 0.0
    y: float = 1.0


@dataclass
class Line:
    key: str
    name: str
    unit: str
    al_tube_kg: float = 0.0        # extruded tube (6xxx)
    al_strip_kg: float = 0.0       # fin strip / sheet (rolled)
    al_misc_kg: float = 0.0        # caps, fill ports, inserts (machined from bar/extrusion)
    steel_tube_kg: float = 0.0     # purchased OCTG / seamless tube
    ss_kg: float = 0.0             # stainless internals
    fluid: str = "NH3"
    fluid_kg_factory: float = 0.0  # charged in the factory
    fluid_kg_field: float = 0.0    # charged in the field (not in the factory index)
    steps: list[Step] = field(default_factory=list)
    family: str = "al80"           # station-sharing family
    volume: dict = field(default_factory=dict)   # units/yr: low / base / high / foak
    flight: bool = False
    note: str = ""

    def raw_usd(self, al_price: float = P.AL_US) -> float:
        """Raw-material cost (metal basis, as in the moonshot TEAs)."""
        fluid = P.NH3 if self.fluid == "NH3" else P.CO2
        return ((self.al_tube_kg + self.al_strip_kg + self.al_misc_kg) * al_price
                + self.steel_tube_kg * P.HRC_US + self.ss_kg * P.SS_RAW + self.fluid_kg_factory * fluid)

    @property
    def al_kg(self) -> float:
        return self.al_tube_kg + self.al_strip_kg + self.al_misc_kg


def _tube_kg(od, t, length, rho=P.RHO_AL):
    import math
    return rho * math.pi / 4 * (od ** 2 - (od - 2 * t) ** 2) * length


# ------------------------------------------------------------------------------------------------ icebank
ICE_WALL = 2.6 * 0.040 / 55.0   # icebank_tea wall_m() with the 6061-T6 welded allowable: 2.6 MPa x 0.04 m / 55 MPa = 1.89 mm
ICEBANK = Line(
    "icebank", "Seasonal cold storage (ice bank)", "sealed unit (80 x 1.9 mm 6061-T6 x 12 m, 25 m2 wound fins)",
    al_tube_kg=_tube_kg(0.080, ICE_WALL, 12.0), al_strip_kg=25 * 0.474, al_misc_kg=1.0,
    fluid_kg_factory=0.033 * 9.0,
    steps=[Step("cut_prep", 0.8, 0.5, 0.3, 0.2, 0.998), Step("clean", 0.6, 0.5, 0.8, 2.5, 0.999),
           Step("end_close", 1.5, 0.5, 2.5, 0.8, 0.995), Step("fin_wind", 2.5, 0.5, 0.5, 1.5, 0.995),
           Step("leak_he", 1.5, 0.5, 0.8, 0.5, 0.99), Step("bake_charge", 2.0, 0.5, 1.0, 3.0, 0.995),
           Step("func_test", 0.8, 0.25, 0.2, 2.0, 0.99), Step("mark_pack", 0.8, 0.5, 2.0, 0.2, 1.0)],
    volume={"foak": 2_000, "low": 21_518, "base": 64_554, "high": 215_180},
    note="Volumes: 1 / 3 / 10 sites of 100 MW per year at 21,518 units each (icebank_tea case A).")

# ------------------------------------------------------------------------------------------------- wells
N_SEG_WELL = 250       # 3,000 m / 12 m
INS_SEG = 80           # ~950 m factory-insulated (geowell Case B best TS designs: 816-1,049 m)
WELLS = Line(
    "wells", "Geothermal heating from idle wells", "well string (3,000 m L80 136 x 6 mm in 250 x 12 m segments)",
    steel_tube_kg=57_708, ss_kg=1.4 * 3000, fluid_kg_field=770,
    steps=[Step("cut_bevel_steel", 2.0 * N_SEG_WELL, 0.5, 1.0 * N_SEG_WELL, 0.5 * N_SEG_WELL, 0.998),
           Step("clean_steel", 1.0 * N_SEG_WELL, 0.5, 0.8 * N_SEG_WELL, 1.0 * N_SEG_WELL, 1.0),
           Step("internals", 3.0 * N_SEG_WELL, 1.0, 1.0 * N_SEG_WELL, 0.5 * N_SEG_WELL, 0.998),
           Step("insulate", 6.0 * INS_SEG, 1.0, 2.0 * INS_SEG, 1.0 * INS_SEG, 0.998),
           Step("mark_pack_steel", 1.0 * N_SEG_WELL, 0.5, 4.0 * N_SEG_WELL, 0.2 * N_SEG_WELL, 1.0)],
    family="steel", volume={"foak": 3, "low": 10, "base": 50, "high": 200},
    note=("Steel string bought as plain-end OCTG at $3.03/kg (vs HRC $1.52/kg); aerogel material is priced "
          "separately in geowell_tea (insulation is not raw metal) and excluded here; NH3 charged in the field."))

# -------------------------------------------------------------------------------------------- permafrost
PERMAFROST = Line(
    "permafrost", "Permafrost stabilization", "thermopile unit (6061-T6 80 x 3 mm, 12 m evaporator + 3 m riser, 6 m2 radiator, 2 segments)",
    al_tube_kg=_tube_kg(0.080, 0.003, 15.0), al_strip_kg=6 * 0.474, al_misc_kg=1.5, fluid_kg_field=0.033 * 12,
    steps=[Step("cut_prep", 1.2, 0.5, 0.5, 0.3, 0.998), Step("clean", 0.9, 0.5, 1.0, 3.0, 0.999),
           Step("end_close", 1.5, 0.5, 3.0, 0.8, 0.995), Step("fin_wind", 1.0, 0.5, 0.2, 0.6, 0.995),
           Step("coat_buried", 2.0, 0.5, 30.0, 6.0, 0.995), Step("leak_he", 1.5, 0.5, 0.8, 0.5, 0.99),
           Step("mark_pack", 1.0, 0.5, 3.0, 0.2, 1.0)],
    volume={"foak": 100, "low": 300, "base": 1_000, "high": 3_000},
    note=("Volume from moonshot inputs/thermosyphon_platform.toml at full ramp: foundations ~24,000 m2/yr "
          "(~520 units), roads ~1.2 km/yr (~170 units), remote sites ~24/yr (~240 units) = ~930 units/yr. "
          "Field joint + charge priced in permafrost_tea ($150), not here."))

# ------------------------------------------------------------------------------------------------ glacier
N_SEG_GL = 84          # 1,000 m / 12 m
GL_WALL = 0.0035       # 6061-T6, 80 mm OD, collapse under ~9 MPa ice overburden with FSW joints (trades.py)
GLACIER = Line(
    "glacier", "Glacier stabilization", "1 km unit (84 x 12 m 6061-T6 80 x 3.5 mm segments + 10 m2 condenser)",
    al_tube_kg=_tube_kg(0.080, GL_WALL, 1000.0), al_strip_kg=10 * 0.474, al_misc_kg=3.0, fluid_kg_field=0.05 * 1000,
    steps=[Step("cut_prep", 0.8 * N_SEG_GL, 0.5, 0.3 * N_SEG_GL, 0.2 * N_SEG_GL, 0.999),
           Step("clean", 0.6 * N_SEG_GL, 0.5, 0.8 * N_SEG_GL, 2.5 * N_SEG_GL, 1.0),
           Step("end_close", 1.5, 0.5, 3.0, 0.8, 0.995), Step("fin_wind", 1.5, 0.5, 0.4, 1.0, 0.995),
           Step("mark_pack", 0.6 * N_SEG_GL, 0.5, 2.0 * N_SEG_GL, 0.2 * N_SEG_GL, 1.0)],
    volume={"foak": 5, "low": 20, "base": 1_000, "high": 2_000},
    note=("Base = full-scale programme (~19,000 units over ~10-20 yr); low = cold-glacier pilot. 83 field "
          "joints per unit; leak test and charge in the field."))

# -------------------------------------------------------------------------------------------------- space
SPACE_FIN_AREA = 1.28          # m2 planform per tube (space_tea 28 Nov 2026 layout, floating hub, 1 MW high spin: 0.12 m pitch x 10.7 m condenser; was 1.07 at 0.10 m)
SPACE_FIN_T = 0.0003           # 0.3 mm 6061-T6 fin sheet (v1.0; was 0.6 mm in v0.1)
SPACE = Line(
    "space", "In-space cooling (spun thermosiphon radiator)", "tube-fin element (6061-T6 19.05 x 1.25 mm x 11.9 m + 1.3 m2 x 0.3 mm fin)",
    al_tube_kg=0.189 * 11.9, al_strip_kg=SPACE_FIN_T * SPACE_FIN_AREA * 2700, al_misc_kg=0.1, fluid_kg_factory=0.1028,
    steps=[Step("clean_flight", 2.0, 1.0, 2.0, 1.0, 0.999), Step("end_close_flight", 3.0, 1.0, 3.0, 1.0, 0.99),
           Step("fsw_panel", 15.0, 0.5, 4.0, 6.0, 0.99),   # tube-to-fin seam join (laser seam weld on a 0.3 mm sheet)
           Step("leak_flight", 6.0, 0.5, 3.0, 1.0, 0.99),
           Step("bake_charge_flight", 4.0, 0.5, 5.0, 3.0, 0.995),
           Step("coat_flight", 6.0, 1.0, 30.0 * 2 * SPACE_FIN_AREA, 4.0, 0.98),
           Step("flight_qa", 12.0, 1.0, 20.0, 3.0, 0.98), Step("mark_pack_flight", 2.0, 1.0, 5.0, 0.2, 1.0)],
    family="flight", flight=True,
    volume={"foak": 500, "low": 6_200, "base": 50_000, "high": 308_000},
    note=("space_tea 29 Nov 2026 layout (compute on the rim, spokes only; 1,448 tubes/MW at 1 MW high spin, 772 at 500 kW). Volumes from space_tea (siphon-shared/space_tube_volumes.json): "
          "no sales before 2032 (value price clears NOAK cost only below ~$600/kg launch); ~6.2k tubes in 2032, ~44k in "
          "2035, ~308k in 2041; base 50k/yr ~ 2035-36. "
          "Coating material ~$30/m2 of radiating area, both faces (white silicate class; AZ-93 in small lots costs more). "
          "A 0.3 mm fin is too thin to friction-stir: the tube-to-fin join is costed as a laser seam weld to an "
          "extruded tube saddle (same station time)."))

# Same space element built to industrial (non-flight) standards: used only to split out the flight-QA premium.
SPACE_IND = Line(
    "space_ind", "In-space element, industrial grade (reference)", SPACE.unit,
    al_tube_kg=SPACE.al_tube_kg, al_strip_kg=SPACE.al_strip_kg, al_misc_kg=SPACE.al_misc_kg,
    fluid_kg_factory=SPACE.fluid_kg_factory,
    steps=[Step("clean", 0.5, 0.5, 0.3, 0.5, 0.999), Step("end_close", 1.5, 0.5, 1.5, 0.5, 0.995),
           Step("fsw_panel_ind", 12.0, 0.5, 3.0, 5.0, 0.995), Step("leak_he", 1.0, 0.5, 0.5, 0.3, 0.995),
           Step("bake_charge", 1.5, 0.5, 0.8, 1.5, 0.998),
           Step("coat_ind", 4.0, 0.5, 30.0 * 2 * SPACE_FIN_AREA, 3.0, 0.99),
           Step("func_test", 0.8, 0.25, 0.2, 1.5, 0.995), Step("mark_pack", 0.8, 0.5, 2.0, 0.2, 1.0)],
    family="small", volume=dict(SPACE.volume), note="Reference only (not a product line).")

LINES = {ln.key: ln for ln in (ICEBANK, WELLS, PERMAFROST, GLACIER, SPACE, SPACE_IND)}
APPS = ("icebank", "wells", "permafrost", "glacier", "space")
