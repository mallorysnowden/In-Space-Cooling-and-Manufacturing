# In-Space Cooling and Manufacturing

Sandbox for the Project Siphon backup work. It adds two analyses to [thermosyphon-moonshot](https://github.com/mallorysnowden/thermosyphon-moonshot) and is laid out so it can be merged there later (see `MERGE.md`):

1. **In-space thermal management** (`space_tea/`, `tea/space_radiators.py`): a radiator trade of a spun thermosiphon vs a pumped ammonia loop vs loop heat pipes, for three reference orbital data centers: Google Suncatcher (100 kW), SpaceX Starmind AI1 (175 kW average / 250 kW peak) and Cowboy Space Stampede (1 MW). It is followed by a business TEA and market sizing on the repo's standard framework.
2. **Thermosiphon manufacturing** (`factory_tea/`): process trade studies and a bottom-up factory cost model across all five Project Siphon applications: seasonal cold storage, geothermal heating from idle wells, permafrost stabilization, glacier stabilization and in-space cooling. The cost model derives the NOAK finished-to-raw cost index (2.5×, range 2–3.5×) that every TEA in thermosyphon-moonshot assumes.

Conventions follow thermosyphon-moonshot `docs/framework.md` and `inputs/conventions.toml`: real 2026 US dollars, NOAK unit costs with Wright's-law learning from FOAK, every input with base/low/high, unit and source.

## Quick start

```bash
python -m pytest                                   # vendored-framework check + business TEA tests
python scripts/run_tea.py space_radiators          # -> results/space_radiators/summary.md
cd space_tea && pip install -e .[test] && python -m pytest && python -m space_tea.run
cd factory_tea && pip install -e .[test] && python -m pytest && python -m factory_tea.run
```

## Headline results (28 Nov 2026)

- **In-space:** at Starship-era launch prices ($100/kg), a spun two-phase ammonia thermosiphon radiator costs 0.71–0.82× the best alternative, installed, across Suncatcher (100 kW), Starmind AI1 (250 kW peak) and Stampede (1 MW). It is about parity at $500/kg for Suncatcher, where despinning optical crosslinks costs ~$200k per satellite. The edge is hardware cost ($816/kW vs $1,395 for a pumped loop at 1 MW), not mass. Design point: ~5 rpm on a 14 m rim, sealed 19 mm × 12 m tubes at ~1.1 kW each. Business TEA: NPV +$64.5M, P(NPV > 0) 60%, 2041 revenue $419M (0.4× the big-enough line). See `space_tea/RESULTS.md` and `results/space_radiators/summary.md`.
- **Manufacturing:** bottom-up NOAK factory cost is 1.6–2.1× raw material (1.9–2.6× with 25% SG&A and margin), below the 2.5× every moonshot TEA assumes. Four of five lines share aluminum tube and ammonia; wells stay L80 steel (collapse). Buy extrusion from toll extruders until ~4,200 t/yr. Glacier units need ~83 orbital friction-stir field welds per 1 km unit. See `factory_tea/RESULTS.md`.
- **Deck:** four slides added to the backup deck, and suggested corrections to slides 26, 31 and 32 are in `docs/deck_review.md`.

## Status

`work/in-space` and `work/manufacturing` are merged into `work/integration` for review; `main` is updated after review.
