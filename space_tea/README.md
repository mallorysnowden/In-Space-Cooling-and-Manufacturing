# space_tea: in-space radiators for orbital data centers

This is a self-contained app, laid out like `permafrost_tea`. It compares three ways to reject an orbital data center's heat:

1. A **spun two-phase ammonia thermosiphon**. Centrifugal acceleration ω²r replaces gravity, so the evaporator is the outboard end.
2. A **pumped single-phase ammonia loop**, with ISS EATCS heritage. Starmind AI1 lists redundant pumped loops.
3. **Loop heat pipes.**

It runs three reference cases:

- Google Suncatcher (Suncatcher-class 100 kW, consistent with early demo orbital data centers)
- SpaceX Starmind AI1 (250 kW peak / 175 kW average)
- Cowboy Space Stampede (1 MW)

```bash
cd space_tea && python -m pytest                       # or: pip install -e .[test]
PYTHONPATH=src python -m space_tea.run                 # writes outputs/ (~10 min with the tornado; --quick skips it)
```

Start with `RESULTS.md`, then `MODEL_LIMITATIONS.md`. The business TEA built on these results is `tea/space_radiators.py` (`python scripts/run_tea.py space_radiators`).

## Method

- **Common boundary.** Every architecture takes heat from the same IT-coolant loop: 70 °C return / 60 °C supply, with a 4 K interface heat-exchanger approach. A direct-to-chip variant is also run.
- **Panels:** tube-and-fin, both faces radiating. The fin conduction is solved exactly, against a numerically integrated Earth view factor for dawn-dusk SSO.
- **Optimization:** pitch, fin thickness and tube diameter are chosen per architecture and case to minimize installed $/kW at the given launch price.
- **Spun thermosiphon sizing:**
  - Counter-current flooding (Kutateladze/Wallis, as in `geowell_tea`) sets the spin rate.
  - Bond number at the inboard end ≥ 4.
  - Rim acceleration capped at 0.5 g.
  - Tubes are 11.9 m sealed factory units, so there are no on-orbit joints.
- **Penalties counted per architecture:**
  - MMOD margin for P90 losses per independent unit.
  - Pump power at a solar-array mass and cost.
  - For spinning: spin-up propellant, spin control, despun optical terminals, and IT coolant carried out to the rim.
- **Costs** use the factory_tea v1 basis (`/home/claude/siphon-shared/finished_raw_index.json`). Shared raw prices are AL 5.3 $/kg and NH3 0.6 $/kg (moonshot b7a3baa).

## Reused from thermosyphon-moonshot (b7a3baa)

- `src/space_tea/props.py` is copied from `geowell_tea/src/geowell_tea/fluids.py`.
- The flooding criterion follows `geowell_tea/src/geowell_tea/thermosiphon.py` (`_limits`).
- Conventions follow `docs/framework.md` and `inputs/conventions.toml`.

## Two spin designs (bounds)

The trade is run for a high-spin design (base: 4.9 rpm, 13.9 m rim, 0.35 g at the evaporator) and a low-spin design held to slide 26's 0.02–0.1 g regime (2.1–2.2 rpm, 16.9 m rim, 25.4 mm tubes). `PYTHONPATH=src python -m space_tea.run --two-designs` writes `outputs/two_designs.csv` and regenerates `../inputs/space_radiators_lowspin.toml` for the business TEA (`python scripts/run_tea.py space_radiators --inputs inputs/space_radiators_lowspin.toml --out results/space_radiators_lowspin`). Results are in RESULTS.md §4b.
