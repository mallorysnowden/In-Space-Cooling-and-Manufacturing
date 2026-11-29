# 1 MW vane layout drawings (briefing page "5b/10 · 1 MW LAYOUT", slide id jsd05b_slide)

High-spin 1 MW design at $500/kg from `space_tea/outputs/two_designs.csv`: 3 vanes, 9 m hub frame, 20.9 m rim,
36.6 m vane height, 305 tubes per vane at 0.12 m pitch, 1 m evaporators, 3.8 rpm. Tube-fin element from
`factory_tea/src/factory_tea/products.py` (SPACE): 19.05 × 1.25 mm 6061-T6 tube, 0.3 mm fin sheet laser seam-welded to
an extruded land (land size is an assumed detail).

Current page (5 panels): `python3 figs.py` → `e1_end.png`, `e2_side.png`, `e3_xsec.png`; `python3 three.py` →
`e4_3d.png`, `e5_3d_solar.png`.

Solar array (not in the model): ≈ 1.05 MWe at ~300 W/m² ≈ 3,500 m², drawn as a Sun-facing ring 22.5–40.3 m in radius,
outside the rim (edge ~0.65 g at 3.8 rpm). The vanes are edge-on to the Sun, so they need no shading.
`array_cap_viewfactor.py` (ray trace, array back treated as a non-emitting blocker) gives the vanes' view of space:
no array 0.88, ring 2.5 m above the vane tops 0.77 (0.79 at 10 m, 0.81 at 20 m), shading disk 3–33.5 m 0.71. The cost
model still uses the no-array value. `e5_3d_solar_shading_disk.png` is the shading-disk variant (not used on the slide;
set `A_IN, A_OUT = 3.0, 33.5` in `three.py` to redraw it).

Earlier 3-panel version: `draw.py`, `iso.py`, `v1_end_view.png`, `v2_vane_side.png`, `v3_3d.png`.
The PNGs were uploaded to Drive and link-shared so Slides could insert them.
