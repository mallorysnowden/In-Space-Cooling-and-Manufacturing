# Overnight briefing deck: brief for the two slide builders

Mallory (aerospace/thermal engineer, ex-Blue Origin/Astra/Joby, wrote the Project Siphon moonshot) is asleep. By 10:00 AM PT
(18:00 UTC) she wants **10 in-space slides + 10 manufacturing slides** that get her fully up to speed, in ~30 minutes total,
on the important **assumptions and analyses** behind the summary slides already built. You decide anything she would have
been asked; note the decision in your notes file. **Hard internal deadline for your slides: 08:00 PT (16:00 UTC).**

## The deck

- Briefing deck (a copy of her backup deck, same theme): presentation ID `1nibaX3I7w1RdAZ_BixK_WRsc4irRvVHx6Z6-hy8AKVo`
  https://docs.google.com/presentation/d/1nibaX3I7w1RdAZ_BixK_WRsc4irRvVHx6Z6-hy8AKVo/edit
- Current order: `p1` cover · `spc1_slide`, `spc2_slide` (in-space summary) · `tpl_space` (template) · `mfg1_slide`,
  `mfg2_slide`, `mfg3_slide` (manufacturing summary) · `tpl_mfg` (template).
- **Never touch** the cover, summary slides, templates (other than duplicating them) or the other builder's slides.
  Never touch the original backup deck `17_bJvFSC8IzMjHOSGfRKW8UtHHAKpwRBWUQsQwk9CTo`.
- Templates hold the fixed boxes: kicker (`tpls_kicker` / `tplm_kicker`), headline (`tpls_title` / `tplm_title`),
  slide number autoText (`tpls_num` / `tplm_num`), footnote (`tpls_foot` / `tplm_foot`, x36 y358 w626 h36, 9pt ACCENT3,
  bottom-aligned).

### Making a slide
1. `duplicateObject` the template with an id map, e.g. in-space slide 3:
   `{"duplicateObject":{"objectId":"tpl_space","objectIds":{"tpl_space":"isd03_slide","tpls_kicker":"isd03_kicker","tpls_title":"isd03_title","tpls_num":"isd03_num","tpls_foot":"isd03_foot"}}}`
   Manufacturing uses `tpl_mfg` / `tplm_*` → `mfd03_*`. All your other object ids start with `isd03_` / `mfd03_` (5–50 chars, [A-Za-z0-9_]).
2. Replace kicker / headline / footnote text with `deleteText` (type ALL) + `insertText` (style is kept; see `sb.replace_text`).
3. Add body elements with the builder `/home/claude/slides/sb.py` (`Slide(page_id).text/shape/line/table`), all in points.
   Worked examples: `/home/claude/slides/build_space_v2.py`, `build_mfg.py`, `build_mfg3.py`. Style guide: `/home/claude/slides/deck_style.md`.
4. A duplicate lands right after the template, so slides end up in reverse creation order. At the end, send one
   `updateSlidesPosition` with your 10 ids in order and `insertionIndex` = (fresh index of your template) + 1. The coordinator does
   the final ordering and deletes the templates; don't delete them.

### Sending requests (Google Slides connector: `mcp__Google_Slides__update_presentation`; load with ToolSearch)
- **First thing:** load `mcp__Google_Slides__read_presentation`, `mcp__Google_Slides__update_presentation`,
  `mcp__Google_Drive__download_file_content` via ToolSearch and read the deck's `revisionId`. If you can't reach these tools,
  still build everything: write each batch to `/home/claude/slides/briefing/<id>_<n>.json`, write status, and message the coordinator.
- Generate the request list in Python, write it compact (`separators=(",",":")`, `ensure_ascii=False`), print it, and copy it
  **exactly** into the tool call. Keep each call ≤ ~12K characters; split a slide into 2 batches (shapes/text, then table cells) if needed.
- Every batch: read `revisionId` (fields `["revisionId"]`) right before, send with `writeControl.requiredRevisionId`.
  The other builder writes to the same deck, so you will sometimes get "required revision ID does not match": re-read the
  revisionId and resend the **same** batch (safe: batches only touch your own objects).
- A failed batch applies nothing; fix the named request and resend the whole batch.

### Known API behaviour (learned the hard way)
- Page is 720 × 405 pt. Body area y 108–352; footnote from y358. Margins x36 to x684.
- Text never shrinks to fit. Arial width ≈ 0.5 × size per char (bold ≈ 0.55). Text box inset ≈ 7pt each side.
  Line height ≈ 1.2 × size. Size boxes for the text, with room to spare.
- Tables render taller than requested: single-line rows ≈ 26pt at 10pt text (min row 24), two-line rows ≈ 37–39pt.
  Budget table height with those numbers, keep cell text short, and widen columns rather than letting cells wrap.
- `updatePageElementTransform` ABSOLUTE on a created shape: Slides stores shapes at a 3,000,000 EMU base size, so
  scaleX = target_width_EMU / 3e6. Prefer RELATIVE translate-only moves (scale 1) or rebuilding the element.
- Images can't be inserted (no public URL). Draw charts with rectangles/lines (bar pattern in build_space_v2.py) or use tables.
- Theme colors: DARK1 text, DARK2 navy (table headers), ACCENT1 teal, ACCENT2 orange, ACCENT3 gray, ACCENT4 light teal,
  ACCENT5 light orange, ACCENT6 light gray, LIGHT1 white. Bars: teal = ours, orange = incumbent, #9AA5B1 = other.

### Visual check (required for every slide)
Export: `mcp__Google_Drive__download_file_content` with `exportMimeType: "application/pdf"` (result is saved to a file;
the tool prints the path). Render: `python3 /root/.claude/skills/synced/*/google-workspace/scripts/render_export.py <pdf> <outdir> --dpi 110 --pages N-M`
(glob the path with `ls -d`). Page N = 1 + index of your slide in a fresh `read_presentation` with fields `["slides.objectId"]`.
Look at every image: no overflow, no overlap with the footnote (y358) or slide number, no orphan words, no awkward breaks.
Fix and re-check. Render several slides per export to save time.

## Content rules

- Audience: an expert who built the moonshot; she wants to know **what we assumed, why, how sensitive it is, and how
  much to trust it**. Density: a reading deck, ~90 s per slide; tables and tight text are fine, 10–12pt body, nothing below 9pt.
- Each slide: kicker `IN-SPACE DEEP DIVE · n/10 · TOPIC` (or `MANUFACTURING DEEP DIVE · n/10 · TOPIC`), ALL CAPS;
  headline = one-sentence takeaway, ≤ 2 lines (≤ ~85 characters); body; footnote = sources as repo paths
  (e.g. `space_tea/outputs/two_designs.csv`; `space_tea/src/space_tea/spin.py`) plus outside sources by name.
- **Every number must come from the repo** (outputs CSV/JSON, RESULTS.md, inputs TOML, source code) or a cited outside
  source already used there. Re-derive from files, don't copy from memory. If the summary slides and the outputs disagree,
  don't change the summary slides: flag it in your notes file.
- Say plainly where a number is an assumption vs a result, and give base/low/high where the repo has them.
- Write in plain words; Mallory reads fast. No filler, no marketing.
- Include at least: one "assumptions register" table (top ~10 inputs, base/low/high, source); the sensitivity/tornado
  findings; and a "what would change the answer / how much to trust it" slide.

## Sources (read first)
Repo (merged, read-only for you): `/home/claude/in-space-cooling-and-manufacturing` (branch work/integration). Don't commit.
- In-space: `space_tea/RESULTS.md`, `space_tea/SLIDE_UPDATE.md`, `space_tea/outputs/*`, `space_tea/src/space_tea/*`,
  `tea/space_radiators.py`, `inputs/space_radiators.toml`, `inputs/space_radiators_lowspin.toml`,
  `results/space_radiators{,_lowspin}/summary.md`.
- Manufacturing: `factory_tea/RESULTS.md`, `factory_tea/outputs/*` (index_*, pooling, sensitivity, trade1–6, scenario_*),
  `factory_tea/src/factory_tea/*`.
- Shared: `/home/claude/siphon-shared/` (assumptions, cross-workstream notes, final reports, slide specs),
  `docs/deck_review.md` (corrections to her original slides 26/31/32; decisions taken).
- Moonshot repo (read-only, never modify): `/home/claude/mallorysnowden/thermosyphon-moonshot` (framework, app TEAs).

## Suggested outlines (adjust after reading the sources; keep 10 slides)
In-space (explains summary slides 27–28 = `spc1_slide`, `spc2_slide`):
1. Question, boundary and functional unit: what's in/out of the trade, the three reference loads (100 kW Suncatcher-class,
   Starmind AI1 175/250 kW, Stampede 1 MW), installed $/kW incl. launch, conventions.
2. The three architectures as modelled: spun thermosiphon (evaporator outboard, g = ω²r), pumped NH3 loop, loop heat pipes;
   what each needs (pumps, accumulators, wicks, spin/despin) and the shared radiator assumptions.
3. Environment and radiator sizing: orbit, sink, coolant temps, emissivity, fin efficiency → area and kg per kW.
4. Spun-tube physics: flooding limit (Kutateladze/Wallis, g → ω²r, 60% margin), pumping head vs LHP wick, Coriolis,
   12 m fairing limit → kW per tube; the operating envelope.
5. The two spin designs: how each was chosen (cost-optimal vs ≤ 0.1 g everywhere), geometry, mass, cost side by side.
6. Mass and cost build-up per architecture at 1 MW (kg/kW and $/kW stacks; tube cost from factory_tea; $816 vs $1,395).
7. Launch-price sweep and the three cases: where the crossover sits, and the Suncatcher despin tax.
8. Assumptions register + tornado: what moves the thermosiphon ÷ best-alternative ratio most.
9. Business TEA and market: market source and adoption, pricing, revenue ramp, NPV/P(NPV>0)/peak cash for high vs low spin,
   kill metrics.
10. How much to trust it: validation ladder, what would kill it, open questions, and the corrections to her slide 26.

Manufacturing (explains summary slides 34–36 = `mfg1_slide`, `mfg2_slide`, `mfg3_slide`):
1. Scope and method: five products (OD, wall, length, alloy, fins, fluid, units/yr), factory boundary, cost vs price level
   (×1.25), how the finished/raw index is defined.
2. Common vs unique (trade 1): what is shared across the five lines and what isn't, and why.
3. Material selection (trade 2): candidate Al and steel alloys, criteria (strength, HAZ softening, NH3 compatibility, corrosion,
   cost), why 6061/6063/L80.
4. Wall sizing: pressure basis (60 °C, NH3), collapse (wells, 3 km water-filled annulus), glacier overburden; how wall drives cost.
5. Extrusion make vs buy (trade 3): press capex, toll conversion $/kg, breakeven ~4,200 t/yr vs ~3,600 t/yr plan.
6. NH3 vs CO2 (trade 4): pressure/wall, performance, charge mass, safety and PSM/RMP; why NH3 everywhere (and the glacier question).
7. Factory vs field and field welding (trades 5–6): what's done where; orbital TIG vs friction stir vs laser; glacier 83 joints/unit.
8. Process steps and technique per step (trade 6): cut, clean, form, weld, leak test, evacuate, charge, seal, fins, QA.
9. Factory cost model: bottom-up stack → 1.6–2.1× (1.9–2.6× at price), FOAK 3.8–6.5×, pooling, metal-price sensitivity, tornado.
10. Two lines vs one and how factory numbers flow into each app TEA (app_bridges), caveats (crew $0.9M/yr per line, glacier ex-drilling,
    permafrost $9.7k not reproduced), and findings for the moonshot TEAs.

## Deliverables and status
- 10 slides in the deck, ids `isd01_slide … isd10_slide` or `mfd01_slide … mfd10_slide`, ordered, each render-checked.
- Notes file `/home/claude/slides/briefing/in_space_notes.md` or `manufacturing_notes.md`: per slide the headline, 3–6 bullets
  of what she should take away, the source files, any decisions you made for her, and any discrepancies found.
- Status file `/home/claude/slides/briefing/status_in_space.md` or `status_manufacturing.md`: update after each slide
  (slide n built / checked, time UTC). The coordinator reads it.
- Builder scripts in `/home/claude/slides/briefing/build_isd.py` / `build_mfd.py` (so slides can be rebuilt).
- Coordinate cross-cutting numbers (tube cost, tubes per MW, NH3 charge, index) with the other builder through
  `/home/claude/slides/briefing/xchange.md`: append a dated line when you use a number the other side owns, and read the
  file before finalizing your slides. If a number differs between the two workstreams, use the owner's value
  (in-space owns orbital/radiator numbers; manufacturing owns tube cost, index and factory numbers) and note it.
