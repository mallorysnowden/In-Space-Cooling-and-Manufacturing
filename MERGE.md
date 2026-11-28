# Merging into thermosyphon-moonshot

This repo is laid out as an overlay on [thermosyphon-moonshot](https://github.com/mallorysnowden/thermosyphon-moonshot): every new piece of work sits at the path it will have there, and nothing here changes an existing moonshot file.

## What to copy

| Path here | What it is | Action on merge |
|---|---|---|
| `space_tea/` | In-space radiator trade: spun thermosiphon vs pumped NH3 loop vs loop heat pipes, for the Suncatcher, Starmind and Stampede reference cases. Self-contained app (own `pyproject.toml` and tests), like `permafrost_tea/`. | Copy as a new directory |
| `tea/space_radiators.py`, `inputs/space_radiators.toml`, `tests/test_space_radiators.py`, `results/space_radiators/` | In-space business TEA and market on the standard framework (`python scripts/run_tea.py space_radiators`) | Copy as new files |
| `factory_tea/` | Thermosiphon manufacturing: bottom-up factory cost model (derives the finished/raw index the other apps assume) and process trade studies across all five applications. Self-contained app. | Copy as a new directory |
| `tea/`, `scripts/`, `inputs/conventions.toml`, `pytest.ini`, `requirements.txt`, `.gitignore` | Vendored framework, byte-identical to moonshot `b7a3baa` (see `VENDORED.md`) | Skip: already in moonshot |
| `tests/test_vendored_framework.py`, `VENDORED.md`, `MERGE.md` | Sandbox bookkeeping | Skip |
| `README.md` | Sandbox README, with a ready-to-paste section for the moonshot README | Paste the marked sections into moonshot `README.md` |

## Steps

```bash
# from a moonshot checkout, on a new branch
git remote add sandbox https://github.com/mallorysnowden/in-space-cooling-and-manufacturing
git fetch sandbox
git checkout sandbox/<reviewed branch> -- space_tea factory_tea tea/space_radiators.py inputs/space_radiators.toml tests/test_space_radiators.py results/space_radiators
python -m pytest && (cd space_tea && python -m pytest) && (cd factory_tea && python -m pytest)
```

If the moonshot framework has changed since `b7a3baa`, re-run `tests/test_space_radiators.py` there before merging.
