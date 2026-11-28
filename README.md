# In-Space Cooling and Manufacturing

Sandbox for the Project Siphon backup work. It adds two analyses to [thermosyphon-moonshot](https://github.com/mallorysnowden/thermosyphon-moonshot) and is laid out so it can be merged there later (see `MERGE.md`):

1. **In-space thermal management** (`space_tea/`, `tea/space_radiators.py`): a radiator trade of a spun thermosiphon vs a pumped ammonia loop vs loop heat pipes, for three reference loads: 100 kW (consistent with early demo orbital data centers such as Google Suncatcher), 500 kW (a next-generation satellite, beyond SpaceX Starmind AI1's 250 kW peak) and 1 MW (an upper-stage-class data center such as Cowboy Space Stampede). It is followed by a business TEA and market sizing on the repo's standard framework.
2. **Thermosiphon manufacturing** (`factory_tea/`): process trade studies and a bottom-up factory cost model across all five Project Siphon applications: seasonal cold storage, geothermal heating from idle wells, permafrost stabilization, glacier stabilization and in-space cooling. The cost model derives the NOAK finished-to-raw cost index (2.5×, range 2–3.5×) that every TEA in thermosyphon-moonshot assumes.

Conventions follow thermosyphon-moonshot `docs/framework.md` and `inputs/conventions.toml`: real 2026 US dollars, NOAK unit costs with Wright's-law learning from FOAK, every input with base/low/high, unit and source.

## Quick start

```bash
python -m pytest                                   # vendored-framework check + business TEA tests
python scripts/run_tea.py space_radiators          # -> results/space_radiators/summary.md (high spin)
python scripts/run_tea.py space_radiators --inputs inputs/space_radiators_lowspin.toml --out results/space_radiators_lowspin
cd space_tea && pip install -e .[test] && python -m pytest && python -m space_tea.run
cd factory_tea && pip install -e .[test] && python -m pytest && python -m factory_tea.run
```

## Headline results (28 Nov 2026)

- **In-space:** at Starship-era launch prices ($100/kg), a spun two-phase ammonia thermosiphon radiator costs less, installed, than the best alternative across the 100 kW (early demo, Suncatcher-class), 500 kW (next-generation satellite) and 1 MW (upper-stage class, Stampede-like) cases. Two spin designs bound the problem:
  - **High spin** (4.9 rpm, 13.9 m rim, 0.35 g at the evaporator, 19 mm tubes at 1.1 kW, 6.7 kg/kW at 1 MW): 0.71–0.82× the best alternative at $100/kg. Business TEA NPV +$41.6M, P(NPV > 0) 57%, 2041 revenue $392M.
  - **Low spin** (2.1 rpm, 16.9 m rim, ≤ 0.1 g, 25 mm tubes, 8.0 kg/kW): 0.79–0.85× at $100/kg, 1.01–1.09× at $500/kg. NPV −$53.9M, P 27%, 2041 revenue $328M.
  - The edge is hardware cost, not mass. Despinning optical crosslinks (~$200k per satellite) erodes most of the gain for small Suncatcher-class clusters at $500/kg. See `space_tea/RESULTS.md` §4b and `results/space_radiators{,_lowspin}/summary.md`.
- **Manufacturing:** bottom-up NOAK factory cost is 1.6–2.1× raw material (2.0–2.6× with 25% SG&A and margin), which brackets the 2.5× every moonshot TEA assumes. Two factory alloys: 6061-T6 for every aluminum product and L80 steel for wells. Buy extrusion from toll extruders until ~4,200 t/yr. Glacier units need ~83 orbital friction-stir field welds per 1 km unit. See `factory_tea/RESULTS.md`.
- **Two lines (6061 aluminum + L80 steel) beat one all-aluminum line, because of the wells** (`factory_tea/outputs/scenario_*.csv`, RESULTS.md section C):
  - An aluminum well string with fusion-welded joints fails collapse in all 44 designs, and threaded aluminum costs $130/MWh vs $110 for L80 steel.
  - Both set-ups use 6061-T6, so every aluminum product costs the same on either. Against today's TEAs at 2.5×, 6061 cuts glacier unit cost 26% and ice-bank cooling cost 6%; permafrost −3%, in-space +0.1%.
  - Factory capex is ~$38M either way; the second line adds only its crew ($8.1M vs $7.2M/yr fixed). Buy the steel finishing until ~200 wells/yr.
- **Deck:** five slides added to the backup deck (27, 28, 34, 35, 36). Suggested corrections to slides 26, 31 and 32 are in `docs/deck_review.md`.

## Status

`work/in-space` and `work/manufacturing` are merged into `work/integration` for review; `main` is updated after review.
