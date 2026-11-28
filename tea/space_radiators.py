"""Spun-thermosiphon radiators for orbital data centers: business TEA on the standard framework.

Built on the radiator trade in space_tea/ (per-kW product cost, mass and customer-side
penalties for each architecture and vehicle class). Three vehicle classes follow the three
reference cases: 1 MW (upper-stage class, e.g. Cowboy Space Stampede), 500 kW (next-generation satellite, beyond SpaceX
Starmind AI1's 250 kW peak) and 100 kW (early demo class, e.g. Google Suncatcher).

Pricing is value-based, extending the moonshot convention (incumbent less a discount) to the
whole installed thermal subsystem, because spinning moves cost onto the customer (despun
optics, spin control, propellant) and launch mass dominates cost:

    price/kW = best non-spun installed cost x (1 - discount) - (our customer-side extras + our kg x launch $/kg)

A class is served only when that price exceeds our NOAK product cost. Launch price falls
year by year, so classes open up over time. Our cost follows Wright's law per component
(hardware, flight QA, integration) from FOAK (1 MW cumulative) to NOAK.
"""
from __future__ import annotations

from .finance import crf, irr, npv
from .framework.learning import cost_multiplier
from .framework.result import FunctionalUnit, KillMetric, StandardResult, YearRow
from .framework.uncertainty import breakeven

COMPONENTS = ("hardware", "qa", "integration")
CLASSES = ("mw", "mid", "rack")
CLASS_NAMES = {"mw": "MW class (Stampede-like)", "mid": "500 kW class (next-generation satellite)", "rack": "Rack class (Suncatcher-like)"}
FIRST_YEAR = 2027


def launch_price(v, calendar_year: int) -> float:
    years = max(0, calendar_year - 2030)
    return max(v["launch.floor"], v["launch.usd_per_kg_2030"] * (1 - v["launch.decline"]) ** years)


def installed(v, cls: str, L: float) -> dict[str, float]:
    """Customer's installed $/kW of the heat-rejection subsystem for each option (launch at L $/kg)."""
    ics = v["company.incumbent_cost_share"]
    pl = v[f"trade.pl_cost_{cls}"] / ics + v["trade.pl_extra"] + v[f"trade.pl_kg_{cls}"] * L
    lhp = v["trade.lhp_cost"] / ics + v[f"trade.lhp_kg_{cls}"] * L
    ours_non_product = v[f"trade.ours_extra_{cls}"] + v[f"trade.ours_kg_{cls}"] * L
    best = min(pl, lhp)
    price = best * (1 - v["company.price_discount"]) - ours_non_product
    return {"ours_at_price": price + ours_non_product, "pumped_loop": pl, "lhp": lhp,
            "ours_at_noak_cost": v[f"trade.ours_cost_{cls}"] + ours_non_product, "price": price, "best_alternative": best}


def class_kw(v, mw_total: float) -> dict[str, float]:
    mw_s, mid_s = v["odc.share_mw_class"], v["odc.share_mid_class"]
    rack_s = max(0.0, 1 - mw_s - mid_s)
    kw = mw_total * 1000
    return {"mw": kw * mw_s, "mid": kw * mid_s, "rack": kw * rack_s}


def spin_compatible_share(v) -> float:
    shares = class_kw(v, 1e-3)
    return sum(shares[c] * v[f"spin.compat_{c}"] for c in CLASSES) / sum(shares.values())


def multipliers(v, experience_mw: float) -> dict[str, float]:
    return {c: cost_multiplier(experience_mw, v["learning.noak_experience"], 1.0, v[f"learning.rate_{c}"]) for c in COMPONENTS}


def unit_cost(v, cls: str, mults: dict[str, float]) -> float:
    return v[f"trade.ours_cost_{cls}"] * sum(v[f"cost.share_{c}"] * mults[c] for c in COMPONENTS)


def functional_units(v) -> list[FunctionalUnit]:
    a = crf(v["finance.customer_discount_rate"], v["fu.life"])
    out = []
    for cls in ("mw", "mid"):
        i = installed(v, cls, v["fu.launch_usd_per_kg"])
        served = i["price"] > v[f"trade.ours_cost_{cls}"]
        out.append(FunctionalUnit(
            CLASS_NAMES[cls], "$ per kW rejected per yr",
            {"Spun thermosiphon at our price": i["ours_at_price"] * a,
             "Pumped NH3 loop (incumbent)": i["pumped_loop"] * a,
             "Loop heat pipes": i["lhp"] * a,
             "Spun thermosiphon if priced at NOAK cost": i["ours_at_noak_cost"] * a},
            (f"Installed cost incl. launch at ${v['fu.launch_usd_per_kg']:,.0f}/kg, annualized over {v['fu.life']:g} years. "
             + ("" if served else "At this launch price the value-based price is below our NOAK cost, so this class is NOT served."))))
    return out


def run(v) -> StandardResult:
    horizon = int(v["finance.horizon"])
    rd_years = int(round(v["company.rd_years"]))
    ramp = v["company.ramp"]
    experience = v["learning.first_year_experience"]
    rows: list[YearRow] = []
    learning_investment = 0.0
    noak_year = None
    cumulative = 0.0
    noak = {c: 1.0 for c in COMPONENTS}
    for t in range(1, horizon + 1):
        cal = FIRST_YEAR + t - 1
        k = t - rd_years
        streams = {c: 0.0 for c in CLASSES}
        cos = 0.0
        delivered_mw = 0.0
        mults = multipliers(v, experience)
        if k >= 1:
            phase = "commercial"
            mw_total = min(v["odc.mw_cap"], v["odc.mw_first_year"] * (1 + v["odc.growth"]) ** (k - 1))
            share = ramp[min(k, len(ramp)) - 1]
            L = launch_price(v, cal)
            for cls, kw in class_kw(v, mw_total).items():
                i = installed(v, cls, L)
                if i["price"] <= v[f"trade.ours_cost_{cls}"]:
                    continue
                ours_kw = kw * v[f"spin.compat_{cls}"] * share
                streams[cls] = ours_kw * i["price"]
                cos += ours_kw * unit_cost(v, cls, mults)
                learning_investment += ours_kw * (unit_cost(v, cls, mults) - unit_cost(v, cls, noak))
                delivered_mw += ours_kw / 1000
        else:
            phase = "R&D"
        revenue = sum(streams.values())
        opex = v["company.rd_opex"] if phase == "R&D" else v["company.commercial_opex"]
        if t == rd_years:
            opex += v["company.nre"]
        gross = revenue - cos
        ebit = gross - opex
        cumulative += ebit
        mult_vs_incumbent = unit_cost(v, "mw", mults) / v["trade.pl_cost_mw"]
        rows.append(YearRow(t, phase, revenue, cos, gross, opex, ebit, cumulative, mult_vs_incumbent,
                            {CLASS_NAMES[c]: s for c, s in streams.items()}))
        experience += delivered_mw
        if noak_year is None and experience >= v["learning.noak_experience"]:
            noak_year = t

    cash = [r.ebit for r in rows]
    went_negative, breakeven_year = False, None
    for r in rows:
        if r.cumulative_cash < 0:
            went_negative = True
        elif went_negative and breakeven_year is None:
            breakeven_year = r.year

    fus = functional_units(v)
    ratio = v["trade.ours_cost_mw"] / v["trade.pl_cost_mw"]
    foak = multipliers(v, v["learning.first_year_experience"])
    mw_fu = installed(v, "mw", v["fu.launch_usd_per_kg"])
    value_ratio = mw_fu["ours_at_noak_cost"] / mw_fu["best_alternative"]
    compat = spin_compatible_share(v)
    big = v["scale.big_enough_revenue"]
    kills = [
        KillMetric("MW class: our installed cost at NOAK / best non-spun alternative", value_ratio, 0.85, "x (<=0.85 to pass)",
                   value_ratio <= 0.85, "Installed incl. launch at the comparison launch price; 15% value created is a judgment line"),
        KillMetric("MW class: NOAK product cost / pumped-loop cost", ratio, 0.70, "x (<=0.70 to pass)", ratio <= 0.70,
                   "Same 30% cost-reduction line as the thermosyphon platform"),
        KillMetric("Spin-compatible share of orbital compute (kW-weighted)", compat, 0.25, "fraction", compat >= 0.25,
                   "Judgment: below a quarter of the market, spinning stays a niche"),
        KillMetric("Revenue at full scale vs big-enough line", rows[-1].revenue / big, 1.0, "x", rows[-1].revenue >= big),
    ]
    return StandardResult(
        project="Spun-thermosiphon radiators for orbital data centers",
        years=rows,
        npv=npv(v["finance.company_discount_rate"], cash),
        irr=irr(cash),
        peak_cash_need=-min(0.0, min(r.cumulative_cash for r in rows)),
        breakeven_year=breakeven_year,
        full_scale_revenue=rows[-1].revenue,
        functional_units=fus,
        learning={c: (ratio * foak[c], ratio) for c in COMPONENTS},
        noak_year=noak_year,
        learning_investment=learning_investment,
        kill_metrics=kills,
        notes=[
            "Cash flow is EBIT: no taxes, working capital, capital equipment or terminal value (as the other moonshot TEAs).",
            "Price is value-based on the customer's installed thermal-subsystem cost (hardware + customer-side extras + launch), "
            "so falling launch prices change which vehicle classes we can serve.",
            "Per-kW costs and masses come from space_tea at the base IT boundary (70/60 degC coolant); see space_tea/RESULTS.md.",
            "Year 1 = 2027. Rack-class (Suncatcher-like) clusters rarely pay off: four despun optical terminals cost more than the radiator saves.",
        ],
    )


def breakevens(v) -> list[dict]:
    npv_of = lambda x: run(x).npv  # noqa: E731
    out = []
    for key, lo, hi, label in [
        ("company.price_discount", 0.0, 0.9, "Price discount at which NPV = 0"),
        ("odc.mw_first_year", 1.0, 5_000.0, "Orbital compute deployed in 2030 (MW) for NPV = 0"),
        ("spin.compat_mw", 0.0, 1.0, "Spin-compatible share of MW-class vehicles for NPV = 0"),
        ("launch.usd_per_kg_2030", 50.0, 10_000.0, "2030 launch price ($/kg) at which NPV = 0"),
    ]:
        out.append({"question": label, "input": key, "answer": breakeven(v, key, npv_of, 0.0, lo, hi), "base": v[key]})

    def gap(x):
        i = installed(x, "mw", x["fu.launch_usd_per_kg"])
        return i["ours_at_noak_cost"] - i["best_alternative"]

    out.append({"question": "Launch price ($/kg) above which the MW-class spun thermosiphon (at NOAK cost) stops beating the best alternative",
                "input": "fu.launch_usd_per_kg", "answer": breakeven(v, "fu.launch_usd_per_kg", gap, 0.0, 10.0, 20_000.0),
                "base": v["fu.launch_usd_per_kg"]})
    return out
