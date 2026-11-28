"""Prices and finance shared by every module. Real 2026 USD.

Raw-material prices are the same basis as thermosyphon-moonshot b7a3baa (icebank_tea/costs.py,
permafrost_tea/model.py, geowell_tea/configs/assumptions.yaml) and are recorded for both Project Siphon
workers in siphon-shared/shared_assumptions.json.
"""
from __future__ import annotations

from dataclasses import dataclass

# --- raw materials, $/kg --------------------------------------------------------------------------------
AL_US = 5.3          # LME cash + US Midwest premium (~$1.10/lb, Sep 2026, S&P Global Platts); moonshot icebank_tea AL_US
AL_WORLD = 2.85      # LME-level price, no US tariff premium (moonshot icebank_tea AL_WORLD)
HRC_US = 1375 / 907.2  # US hot-rolled coil ~$1,375/short ton, mid-Nov 2026 (moonshot geowell steel_raw_per_kg)
OCTG_US = 3.03       # US OCTG average $3,031/t, Sep 2026 (GMK Center; moonshot geowell steel_per_kg) - finished tubing
SS_RAW = 3.0         # 304 stainless strip (moonshot geowell ss_raw_per_kg; "MBM Tubes ~$4/kg for 304 tube")
NH3 = 0.6            # anhydrous ammonia, $/kg (moonshot icebank/permafrost NH3)
CO2 = 0.5            # bulk liquid CO2, $/kg (assumption; merchant CO2 ~$0.1-0.3/kg bulk, higher in small lots)
RHO_AL = 2700.0
RHO_STEEL = 7850.0
RHO_SS = 8000.0

# Value-added aluminium semis, $/kg ABOVE the metal price (sources in factory_tea/README.md)
BILLET_UPCHARGE = 0.20 / 0.4536     # 6063 billet over Midwest, ~$0.20/lb for 2026 (CRU Aluminum Market Update, 2026 contracts)
TOLL_CONVERSION = 0.925 / 0.4536    # NA extrusion conversion fees "held flat at $0.90-0.95/lb" (CRU NA Extrusions, 2025)
STRIP_CONVERSION = 1.10 / 0.4536    # 1100/3003 fin strip and 6061 sheet over metal, ~$1.10/lb (assumption: rolled-strip
                                    # adders are similar to extrusion conversion; flagged in MODEL_LIMITATIONS)


@dataclass(frozen=True)
class Plant:
    """Factory operating and finance assumptions (NOAK)."""
    labor_usd_h: float = 48.0        # loaded US manufacturing labor: BLS ~$36/h earnings + ~33% benefits (BLS CES/ECEC 2026)
    indirect_frac: float = 0.35      # supervision, QA, maintenance techs as a share of direct labor (assumption)
    hours_per_year: float = 6000.0   # 3 shifts x 250 days x 8 h (assumption, NOAK)
    oee: float = 0.75                # overall equipment effectiveness (assumption; good discrete manufacturing 0.65-0.85)
    rate: float = 0.10               # company discount rate, real (moonshot inputs/conventions.toml)
    equip_life: float = 12.0         # years
    building_life: float = 30.0
    maint_frac: float = 0.04         # equipment maintenance, fraction of capex per year
    building_usd_m2: float = 2200.0  # industrial building incl. services, ~$200/ft2 (assumption)
    elec_usd_kwh: float = 0.085      # US industrial average ~8.5 c/kWh (EIA Electric Power Monthly 2026)
    plant_overhead_frac: float = 0.05  # factory admin, QA lab, process engineering, % of manufacturing cost
    sga_margin_frac: float = 0.25    # NOT in the index: SG&A + margin, reported separately (permafrost_tea uses 25%)


def crf(rate: float, years: float) -> float:
    """Capital recovery factor (same as moonshot tea/finance.py)."""
    if rate == 0:
        return 1.0 / years
    g = (1 + rate) ** years
    return rate * g / (g - 1)
