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

## Status

Work in progress on `work/*` branches; `main` is updated after review.
