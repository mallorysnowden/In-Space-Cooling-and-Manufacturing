"""Reference cases and every input of the radiator trade (base / low / high / unit / source).

Conventions follow thermosyphon-moonshot docs/framework.md: real 2026 USD, NOAK costs,
every input has a range and a source or "Assumption". Raw-material prices are the shared
values in /home/claude/siphon-shared/shared_assumptions.json (same as moonshot b7a3baa:
AL_US 5.3 $/kg, NH3 0.6 $/kg). The spun-thermosiphon hardware cost follows the
MANUFACTURING worker's factory_tea interface: factory conversion index on raw material
plus a per-tube flight-QA adder.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class P:
    base: float
    low: float | None = None
    high: float | None = None
    unit: str = ""
    source: str = ""


@dataclass(frozen=True)
class Case:
    key: str
    name: str
    q_design_kw: float         # thermal design load = peak IT power (all IT power becomes heat)
    q_average_kw: float
    alt_km: float
    transport_m: float         # heat source to radiator root, non-spinning layouts
    fso_terminals: int         # optical terminals that would need despinning on a spun bus
    spacecraft_kg: float       # for spin-up propellant (whole vehicle spins)
    fairing: str
    note: str
    source: str


CASES = {
    "suncatcher": Case(
        "suncatcher", "100 kW (early demo, Suncatcher-class)", 100.0, 100.0, 650.0, 3.0, 4, 1_500.0, "New Glenn (first full-size mission, early 2029)",
        "Suncatcher-class 100 kW, consistent with early demo orbital data centers such as Suncatcher (Google: 'a data center rack' per satellite). ~81-satellite clusters flying "
        "within ~1 km, free-space optical links, dawn-dusk SSO ~650 km.",
        "https://research.google/blog/exploring-a-space-based-scalable-ai-infrastructure-system-design/ ; "
        "https://www.dawnliphardt.com/project-suncatcher-google-tests-its-tpus-in-space/ (New Glenn, Q1 2029)"),
    "mid500": Case(
        "mid500", "500 kW (next-generation satellite)", 500.0, 350.0, 600.0, 11.0, 4, 500.0 / 75.0 * 1000, "Starship",
        "Generic 500 kW orbital data center satellite: the step after SpaceX Starmind AI1 (announced 120 kW avg / 150 kW peak in "
        "Jul 2026, raised to 175 kW avg / 250 kW peak in Aug 2026; analysts expect 350-400 kW peak for the next generation) and "
        "below Cowboy Space's 1 MW upper stage. Assumed like Starmind: ~600 km dawn-dusk SSO, 75 kW/ton, four optical "
        "crosslink terminals, average/peak 0.7, Starship launch.",
        "https://www.notateslaapp.com/news/4537/spacex-partners-with-nvidia-for-starmind-ai-satellites ; "
        "https://www.notebookcheck.net/SpaceX-lists-AI1-satellite-cooling-specs-for-Starmind-data-center-in-space.1340218.0.html ; "
        "https://wccftech.com/elon-musk-spacexs-next-gen-space-ai-satellites-could-boost-peak-compute-to-400kw-says-analyst-with-10000-nvidia-gpu-racks-expected-for-2028-compute-capacity/"),
    "stampede": Case(
        "stampede", "1 MW (upper-stage class, Stampede-like)", 1000.0, 1000.0, 600.0, 15.0, 2, 22_500.0, "Big Iron upper stage (is the data center)",
        "~1 MW per upper stage, 20-25 t, 132 m x 73 m footprint in dawn-dusk orbit, five Vera Rubin racks, 'active thermal "
        "management'. Optical downlinks; the filing says Stampede does not use inter-satellite links.",
        "https://tech-insider.org/?p=45494 ; https://universemagazine.com/en/cowboys-chipped-in-for-a-rocket-to-launch-ai-into-orbit/ ; "
        "https://satellitetoday.com/technology/2026/05/15/cowboy-space-files-for-20000-satellite-constellation-for-data-center-services/"),
}

# SpaceX Starmind AI1 as published, kept only to calibrate the IT-coolant temperature against its 110 m2 radiator.
STARMIND_AI1 = Case(
    "starmind_ai1", "SpaceX Starmind AI1", 250.0, 175.0, 600.0, 8.0, 4, 250.0 / 75.0 * 1000, "Starship",
    "175 kW average / 250 kW peak, 75 kW/ton (Aug 2026 spec). Earlier spec (120/150 kW, 70 kW/ton): 110 m2 of liquid "
    "radiators, redundant pumped loops, ~600 km SSO.",
    "https://www.notateslaapp.com/news/4537/spacex-partners-with-nvidia-for-starmind-ai-satellites")

A = "Assumption"
PARAMS: dict[str, P] = {
    # --- environment ---------------------------------------------------------------------------------
    "env.eps": P(0.90, 0.85, 0.92, "-", "AZ-93 white paint, eps ~0.91 BOL: https://www.modusadvanced.com/resources/blog/az-93-white-thermal-control-paint"),
    "env.alpha": P(0.20, 0.15, 0.30, "-", "AZ-93 alpha ~0.15 BOL, degrades in LEO UV/AO (same source); 0.20 = mid-life"),
    "env.f_alb": P(0.10, 0.0, 0.30, "-", "Assumption: dawn-dusk SSO keeps the sub-satellite point near the terminator, so little albedo"),
    "env.view_eff_fixed": P(0.95, 0.90, 0.98, "-", "Assumption: blockage by bus and arrays for deployed wing radiators"),
    "env.view_eff_spun": P(0.95, 0.90, 0.98, "-", "Assumption: blockage by the hub bus, rim racks and arrays. Vane-to-vane blocking is computed from geometry (viewfactor.py; was a flat 0.90 before 28 Nov 2026)"),
    # --- common IT-coolant boundary -----------------------------------------------------------------
    "it.t_return_c": P(70.0, 55.0, 80.0, "degC", "Assumption: space-optimised liquid cooling. Calibration (outputs/trade_results.json): Starmind AI1's "
                       "published 110 m2 for 120 kW average implies ~80 degC radiators, so 70 degC is conservative. 55 degC = terrestrial W45-class"),
    "it.dt_glide": P(10.0, 5.0, 15.0, "K", "Assumption: IT coolant return - supply (typical liquid-cooled racks 8-12 K)"),
    "it.dt_hx": P(4.0, 2.0, 8.0, "K", "Assumption: interface heat-exchanger approach (IT coolant to radiator fluid)"),
    "it.hx_kg_per_kw": P(0.8, 0.4, 1.6, "kg/kW", "Assumption: compact aerospace liquid HX / evaporator saddles"),
    "it.hx_usd_per_kw": P(60.0, 30.0, 150.0, "$/kW", A),
    # --- panels (common) -------------------------------------------------------------------------------
    "panel.coat_kg_m2_side": P(0.15, 0.08, 0.25, "kg/m2", "Assumption: ~0.1 mm AZ-93-class coating per face"),
    "panel.struct_kg_m2_fixed": P(0.9, 0.5, 1.5, "kg/m2", "Assumption: honeycomb core + second face sheet for stiffness of deployed wings"),
    "panel.struct_kg_m2_spun": P(0.6, 0.3, 1.2, "kg/m2", "Assumption: spin tension stiffens radial panels, so less core (still needs launch support)"),
    "panel.deploy_frac_fixed": P(0.25, 0.15, 0.40, "-", "Assumption: hinges, booms, launch locks as a fraction of panel mass"),
    "panel.deploy_frac_spun": P(0.20, 0.10, 0.35, "-", A),
    "panel.struct_usd_per_kg": P(150.0, 75.0, 400.0, "$/kg", "Assumption: mass-produced structure and deployment hardware"),
    "panel.coat_usd_m2": P(60.0, 30.0, 160.0, "$/m2 planform (two faces)", "factory_tea v1: coating material ~$30/m2 of radiating area, the largest single item per tube"),
    "life.years": P(5.0, 3.0, 7.0, "yr", "ABI Research: operators must earn their return within a 3-5 year window: https://www.abiresearch.com/blog/data-centers-in-space"),
    # --- MMOD --------------------------------------------------------------------------------------------
    "mmod.flux_0p3mm": P(3e-3, 1e-3, 1e-2, "impacts per m2 per yr, d >= 0.3 mm",
                         "Assumption: order of magnitude of ORDEM 3.1 + MEM at 500-700 km; run ORDEM for design (https://ntrs.nasa.gov/citations/20190033490)"),
    "mmod.slope": P(2.5, 2.0, 3.0, "-", "Assumption: cumulative flux ~ d^-slope for 0.1-3 mm"),
    # --- solar penalty for pump power --------------------------------------------------------------------
    "solar.kg_per_kw": P(8.3, 5.0, 12.5, "kg/kWe", "~120 W/kg arrays (ROSA 100 W/kg; best ~150): https://research-viewer.pages.dev/pages/space-solar-power-density"),
    "solar.usd_per_w": P(15.0, 5.0, 50.0, "$/We", "Starpath ~$11-15/W: same source"),
    # --- pumped single-phase ammonia loop ------------------------------------------------------------------
    "pl.n_loops": P(2, None, None, "-", "ISS EATCS has two loops; Starmind AI1 lists 'redundant pumped loops'"),
    "pl.tube_id_m": P(0.004, None, None, "m", "Assumption: small parallel channels as in ISS HRS panels (22 tubes per panel)"),
    "pl.min_wall_m": P(0.0007, None, None, "m", A),
    "pl.dp_kpa": P(250.0, 150.0, 400.0, "kPa", "Assumption: HX + radiator + lines + valves"),
    "pl.pump_eff": P(0.40, 0.25, 0.55, "-", "Assumption; ISS PFCS: 275 W for ~0.33 kg/s NH3 (https://www.nasa.gov/wp-content/uploads/2021/02/473486main_iss_atcs_overview.pdf)"),
    "pl.pump_kg_per_loop": P(25.0, 10.0, 60.0, "kg", "Assumption: new-space pump package; ISS Pump Module is 353 kg for ~35 kW (https://www.space.com/8900-faq-international-space-station-cooling-system-pump-failure.html)"),
    "pl.pump_kg_per_kw": P(0.5, 0.25, 2.0, "kg/kW", A),
    "pl.pump_redundancy": P(1.5, 1.0, 2.0, "x", "Assumption: standby pump per loop"),
    "pl.accumulator_frac": P(0.25, 0.15, 0.40, "of loop volume", A),
    "pl.pump_usd_per_loop": P(80_000.0, 30_000.0, 250_000.0, "$", A),
    "pl.pump_usd_per_kw": P(100.0, 50.0, 300.0, "$/kW", A),
    "pl.qa_usd_m2": P(60.0, 30.0, 150.0, "$/m2 planform", "Assumption: loop-level proof, leak and flow tests"),
    "pl.hinge_kg": P(3.0, 1.5, 6.0, "kg per flex-hose crossing", A),
    "pl.zones_per_loop": P(4, None, None, "isolatable zones per loop", "Assumption: valve-isolated panel groups (ISS HRS radiators have two isolatable flow paths each: https://ntrs.nasa.gov/citations/20260005213)"),
    "pl.valve_kg_per_zone": P(2.0, 1.0, 4.0, "kg", "Assumption: two isolation valves + leak detection per zone"),
    "pl.valve_usd_per_zone": P(8_000.0, 3_000.0, 20_000.0, "$", A),
    # --- loop heat pipes ----------------------------------------------------------------------------------
    "lhp.q_max_kw": P(3.0, 1.5, 10.0, "kW per LHP", "Flight LHPs are typically <=1-2 kW; Allatherm multi-kW ammonia LHP (https://indico.esa.int/event/568/contributions/11252); "
                      "HPSTM capillary-pumped loop carried up to 24 kW on the ground (https://ntrs.nasa.gov/citations/19880056527)"),
    "lhp.evap_kg_fixed": P(1.5, 1.0, 3.0, "kg per LHP", "Assumption: evaporator body + compensation chamber"),
    "lhp.evap_kg_per_kw": P(0.6, 0.3, 1.2, "kg/kW", A),
    "lhp.dt_evap": P(4.0, 2.0, 8.0, "K", "Assumption: wick + saddle temperature drop at kW-class flux"),
    "lhp.pore_radius_um": P(1.2, 0.7, 2.0, "um", "Sintered Ni/Ti primary wicks ~1-2 um (Ku, NASA GSFC: https://ntrs.nasa.gov/api/citations/20150018090/downloads/20150018090.pdf)"),
    "lhp.unit_usd": P(8_000.0, 3_000.0, 25_000.0, "$ per LHP", "Assumption: sintered-wick evaporator at volume"),
    "lhp.qa_usd": P(1_000.0, 500.0, 3_000.0, "$ per LHP", A),
    # --- spun thermosiphon -------------------------------------------------------------------------------
    "ts.segment_m": P(11.9, None, None, "m", "Factory standard shared with the ice bank; fits New Glenn (~22 m) and Starship (~17 m) fairings; Falcon 9 needs <=10.5 m"),
    "ts.l_evap_m": P(1.0, 0.5, 1.5, "m", "Assumption: evaporator saddle length in the rim heat exchanger"),
    "ts.l_adiabatic_m": P(0.2, None, None, "m", A),
    "ts.dt_evap": P(1.5, 1.0, 3.0, "K", "Assumption: pool boiling + saddle contact"),
    "ts.dt_cond": P(1.0, 0.5, 2.0, "K", "Assumption: film condensation + wall"),
    "ts.flooding_C": P(3.2, None, None, "-", "Kutateladze flooding constant, as geowell_tea (Pushkina-Sorokin); Wallis 0.725 for D* < 30"),
    "ts.flood_margin": P(0.6, 0.5, 0.8, "of limit", "Assumption: operate at <= 60 % of the counter-current flooding limit"),
    "ts.bond_min": P(4.0, 2.0, 10.0, "-", "Assumption: Bond number for gravity-driven (not capillary-plugged) operation at the inboard end"),
    "ts.hub_radius_m": P(2.0, 1.0, 10.0, "m", "Inboard end of the tubes from the spin axis; used only when ts.hub_radius_float = 0 (fixed-hub runs)"),
    "ts.hub_radius_float": P(1, None, None, "flag", "Mallory, 28 Nov 2026: let the hub radius float (best foot forward per power level and launch price), up to ts.hub_radius_max_m"),
    "ts.hub_radius_max_m": P(20.0, 10.0, 25.0, "m", "Assumption: largest inboard radius considered (a deployable frame; rim = hub + 11.9 m tube)"),
    "ts.a_rim_max_g": P(0.5, 0.2, 1.5, "g", "Assumption: solar arrays, deployables and racks on a spinning vehicle sized for <= 0.5 g"),
    "ts.allowable_mpa": P(43.0, None, None, "MPa", "Welded 6000-series code allowable, as icebank_tea"),
    "ts.design_c": P(85.0, 70.0, 95.0, "degC", "Assumption: non-operating hot case (Psat sets the wall)"),
    "ts.flight_qa_usd_per_tube": P(170.0, 100.0, 600.0, "$ per tube", "factory_tea v1 (siphon-shared/finished_raw_index.json): flight premium $391 - $221 industrial per tube "
                                   "(He mass-spec leak, weld CT, NCG/thermal test, serialization, lot qual)"),
    "ts.n_spokes": P(8, None, None, "-", A),
    "ts.compute_on_rim": P(1, None, None, "flag", "28 Nov 2026 layout: compute racks on the rim, so the chips' cold plates are the tube evaporators (0 = earlier layout, compute at the hub)"),
    "ts.hub_radiator": P(0, None, None, "flag", "Off in the base case (Mallory, 28 Nov 2026: spokes only, a bounding optimistic case). 1 = each tube's inboard end feeds a heat pipe that continues its vane into the hub (~10% of the heat; adds ~$240/kW)"),
    "ts.evap_interface_kg_per_kw": P(0.3, 0.15, 0.8, "kg/kW", "Assumption: clamped saddles joining each tube's 1 m evaporator to the rack cold-plate rails on the rim"),
    "ts.evap_interface_usd_per_kw": P(30.0, 15.0, 80.0, "$/kW", A),
    "hub.r_inner_m": P(0.5, 0.3, 1.0, "m", "Assumption: radius of the hub core (bus, despun optics) the hub vanes stop at"),
    "hub.dt_k": P(3.5, 2.0, 6.0, "K", "Assumption: tube-end saddle 1 K + heat-pipe evaporation 1.5 K + condensation 1 K"),
    "hub.hp_od_m": P(0.0127, None, None, "m", "Assumption: 1/2-inch axially grooved aluminium/ammonia heat pipe (flight heritage)"),
    "hub.hp_qL_wm": P(500.0, 250.0, 1000.0, "W.m", "Assumption: transport capacity of a 1/2-inch grooved Al/NH3 heat pipe; spin helps (liquid returns outward), so conservative"),
    "hub.hp_usd_per_m": P(25.0, 10.0, 60.0, "$/m", "Assumption: grooved extrusion at volume"),
    "hub.hp_unit_usd": P(150.0, 60.0, 400.0, "$ per heat pipe", "Assumption: end caps, cleaning, fill and seal"),
    "hub.hp_qa_usd": P(120.0, 60.0, 300.0, "$ per heat pipe", "Assumption: leak, NCG and performance test per pipe"),
    "hub.saddle_kg": P(0.15, 0.08, 0.30, "kg per tube", "Assumption: saddle joining the tube's inboard end to its heat pipe"),
    "hub.saddle_usd": P(15.0, 8.0, 40.0, "$ per tube", A),
    "spin.standoff_kg_m2": P(0.15, 0.05, 0.4, "kg/m2", "Assumption: open truss frame holding each vane's inboard edge off the hub core, per m2 of the gap it spans (a quarter of the spun panel structure; spin loads put it in tension)"),
    "spin.rim_mass_frac": P(0.5, 0.3, 0.7, "of vehicle mass", "Assumption: compute racks (and their structure) on the rim; the rest stays at the hub"),
    "spin.rim_power_kg_per_kw": P(0.2, 0.1, 0.5, "kg/kW", "Assumption: high-voltage aluminium bus from the arrays to the rim racks"),
    "spin.rim_power_usd_per_kw": P(20.0, 10.0, 60.0, "$/kW", A),
    "spin.min_inertia_ratio": P(1.2, 1.1, 1.4, "-", "Major-axis rule: a spinner with flexible, fluid-filled parts is passively stable only about its largest-inertia axis; 1.2 keeps margin"),
    "spin.isp_s": P(220.0, 200.0, 300.0, "s", "Hydrazine monoprop (cold gas lower; electric much higher but slow)"),
    "spin.cycles": P(2.0, 1.0, 6.0, "spin-up + spin-down events per life", "Assumption: commissioning plus one servicing/safe-mode event"),
    "spin.control_frac": P(0.005, 0.002, 0.015, "of spacecraft mass", "Assumption: nutation dampers, spin-rate sensors, thrusters"),
    "spin.fso_kg_per_terminal": P(15.0, 5.0, 40.0, "kg", "Assumption: despun or wide-field steering for each optical terminal on a spinning bus"),
    "spin.fso_usd_per_terminal": P(50_000.0, 20_000.0, 200_000.0, "$", A),
    "spin.extra_it_dp_kpa": P(60.0, 30.0, 120.0, "kPa", "Assumption: IT coolant run out to the rim and back"),
    # --- materials and cost -------------------------------------------------------------------------------
    "cost.al_usd_kg": P(5.3, 2.85, 5.3, "$/kg", "Shared: LME + US Midwest premium (moonshot b7a3baa; siphon-shared/shared_assumptions.json); low = world price"),
    "cost.nh3_usd_kg": P(0.6, None, None, "$/kg", "Shared (moonshot b7a3baa)"),
    "cost.panel_index": P(2.0, 1.55, 2.5, "x raw", "factory_tea v1 terrestrial NOAK cost-level indices 1.55-2.0; used for lines and plumbing"),
    "cost.raw_conversion": P(1.5, 1.2, 2.0, "x raw metal", "Fit to factory_tea v1 space element: $114/tube industrial ex coating = 1.5 x $27.8 raw + $72 fixed"),
    "cost.usd_per_tube_m": P(6.05, 3.0, 12.0, "$ per m of tube", "Fit to factory_tea v1: $72 fixed conversion per 11.9 m tube (extrude, cut, FSW fin attach, handling)"),
    "launch.usd_per_kg": P(500.0, 100.0, 3600.0, "$/kg", "Base 500 (Starship early commercial); Suncatcher threshold 200; Falcon 9 ~2,700-3,600: "
                           "https://techcrunch.com/2026/02/11/why-the-economics-of-orbital-ai-are-so-brutal ; https://satnews.com/2026/08/10/projected-starship-cost-collapse-redefines-low-earth-orbit-infrastructure-economics/"),
    "finance.customer_rate": P(0.08, 0.06, 0.10, "-", "inputs/conventions.toml (moonshot)"),
}


def base_values() -> dict[str, float]:
    return {k: p.base for k, p in PARAMS.items()}


LAUNCH_SWEEP = [100, 200, 500, 1000, 2000, 3600]   # $/kg
LAUNCH_MARKS = {"Starship target": 100, "Suncatcher threshold": 200, "Falcon 9 (reused)": 2700, "Falcon 9 (TechCrunch)": 3600}
