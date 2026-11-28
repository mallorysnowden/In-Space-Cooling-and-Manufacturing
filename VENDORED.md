# Vendored files

These files are byte-identical copies of [thermosyphon-moonshot](https://github.com/mallorysnowden/thermosyphon-moonshot) at commit `b7a3baa` (27 Nov 2026). They let the business TEA here (`tea/space_radiators.py`) run on the same standard framework as the moonshot repo. **Don't edit them here.** `tests/test_vendored_framework.py` fails if any of them drift.

When this repo is merged into thermosyphon-moonshot, these files are already there, so skip them (see `MERGE.md`).

| File | sha256 |
|---|---|
| `tea/__init__.py` | `fd346985029f07b9df8017e31b80b4f2fe0471eed0e7f4447e55ac6aa405f6c4` |
| `tea/finance.py` | `ff7f3687168e476dfae64a36010fcaf12aa45a278a896bd63e940a8c4aa2d6b3` |
| `tea/inputs.py` | `5864413156cee9e39f59c92704d995676e573f9f281fb6e727da05512b339430` |
| `tea/framework/__init__.py` | `0c56ce3a5a8496e96bf1ce5aa5dda8eb99df6ce106ef643546e680ca6d2f6ca9` |
| `tea/framework/learning.py` | `6c7527f8d7c2c4414467a16b05cf789002db2a19b3dc7e475fa9ff70c5282466` |
| `tea/framework/result.py` | `100766acb58d8c5a4a8ce21424379876053ac491b53faf700fcf63122ff9714c` |
| `tea/framework/uncertainty.py` | `a9536fed2be66a5cde3adbadfa9721fbf7bbef19ca6dcdaca2200e819f408ba0` |
| `tea/framework/report.py` | `a256d6567ba641245541909f40b96be7709080d770c34eeec172bf970c52b0f6` |
| `scripts/run_tea.py` | `83d2a8fd9c521304d4565ad512af22f0bb15f3e4c962ae64e3bbc9e906c26ba1` |
| `inputs/conventions.toml` | `9bfefbf1760f105ba5840727e917c6fabdb5f525bb270ff367cda301e357476a` |

`pytest.ini`, `requirements.txt` and `.gitignore` are also copied unchanged from the same commit.
