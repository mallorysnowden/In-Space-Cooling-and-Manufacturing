"""Build the 10 in-space deep-dive slides (isd01..isd10) for the overnight briefing deck.

Every number is read or re-derived from the repo at /home/claude/in-space-cooling-and-manufacturing
(work/integration @ 1ebbfe0, read-only): space_tea/outputs/*.csv|json, space_tea/src/space_tea/*.py,
inputs/space_radiators*.toml, results/space_radiators{,_lowspin}/summary.md.

Usage: python3 build_isd.py [slide numbers...]  -> writes isdNN_k.json batches (<= ~11.5K chars) and prints sizes.
"""
from __future__ import annotations

import csv
import json
import math
import re
import sys
import tomllib
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, "/home/claude/slides")
from sb import Slide, replace_text  # noqa: E402

REPO = Path("/home/claude/in-space-cooling-and-manufacturing")
OUT = REPO / "space_tea" / "outputs"
sys.path.insert(0, str(REPO / "space_tea" / "src"))
from space_tea.cases import CASES, PARAMS  # noqa: E402
from space_tea import spin, environment as env  # noqa: E402

HERE = Path("/home/claude/slides/briefing")
G0 = 9.80665


# ------------------------------------------------------------------------------------------ data
def rows(name):
    with open(OUT / name) as f:
        return list(csv.DictReader(f))


TS = {(r["case"], r["arch"]): r for r in rows("trade_summary.csv")}
MASS = {(r["case"], r["arch"]): r for r in rows("mass_breakdown.csv")}
COST = {(r["case"], r["arch"]): r for r in rows("cost_breakdown.csv")}
SWEEP = rows("launch_sweep.csv")
SCEN = rows("scenarios.csv")
TORN = {(r["case"], r["input"]): r for r in rows("tornado_ts_ratio.csv")}
TWO = {(r["design"], int(r["launch_usd_per_kg"]), r["case"]): r for r in rows("two_designs.csv")}
SPINT = rows("spin_rate_trade.csv")
FLOOD = rows("envelope_flooding.csv")
HEADS = {r["device"]: float(r["pressure_kpa"]) for r in rows("envelope_pumping_heads.csv")}
TR = json.load(open(OUT / "trade_results.json"))
SPEC = TR["product_spec"]
TOML = tomllib.loads((REPO / "inputs" / "space_radiators.toml").read_text())
CONV = tomllib.loads((REPO / "inputs" / "conventions.toml").read_text())


def tea_summary(path):
    txt = (REPO / path).read_text()
    head = dict(re.findall(r"^\| ([^|]+?) \| ([^|]+?) \|$", txt.split("## Customer")[0], re.M))
    kills = re.findall(r"^\| (MW class[^|]*|Spin-compatible[^|]*|Revenue at full[^|]*|Probability NPV[^|]*) \| ([^|]+) \| ([^|]+) \| (yes|no) \|$", txt, re.M)
    brk = re.findall(r"^\| ((?:Price discount|Orbital compute|Spin-compatible share|2030 launch|Launch price)[^|]*) \| ([^|]+) \| ([^|]+) \|$", txt, re.M)
    sens = re.findall(r"^\| `([^`]+)` \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$", txt, re.M)
    cash = re.findall(r"^\| (\d+) \| (R&D|commercial) \| ([^|]+) \|", txt, re.M)
    return dict(head=head, kills=kills, brk=brk, sens=sens, cash=cash)


HI = tea_summary("results/space_radiators/summary.md")
LO = tea_summary("results/space_radiators_lowspin/summary.md")
BP = tea_summary("results/space_radiators_best_per_class/summary.md")


def f0(x):
    return f"{float(x):,.0f}"


def f2(x):
    return f"{float(x):.2f}"


def kw(case, arch, part, kind="mass"):
    """Component per kW for case/arch from mass or cost breakdown (blank -> 0)."""
    d = MASS if kind == "mass" else COST
    v = d[(case, arch)].get(part, "")
    return (float(v) if v not in ("", None) else 0.0) / CASES[case].q_design_kw


# ------------------------------------------------------------------------------------------ helpers
PREFIX = "jsd"          # 29 Nov 2026 rebuild (new IDs so the old isdNN pages can be swapped out)


def new_slide(n, topic, title, foot):
    sid = f"{PREFIX}{n:02d}"
    reqs = [{"duplicateObject": {"objectId": "tpl_space", "objectIds": {
        "tpl_space": f"{sid}_slide", "tpls_kicker": f"{sid}_kicker", "tpls_title": f"{sid}_title",
        "tpls_num": f"{sid}_num", "tpls_foot": f"{sid}_foot"}}}]
    reqs += replace_text(f"{sid}_kicker", f"IN-SPACE DEEP DIVE · {n}/10 · {topic}")
    reqs += replace_text(f"{sid}_title", title)
    reqs += replace_text(f"{sid}_foot", foot)
    reqs.append({"updateTextStyle": {"objectId": f"{sid}_foot", "textRange": {"type": "ALL"}, "style": {
        "fontFamily": "Arial", "fontSize": {"magnitude": 9, "unit": "PT"}, "bold": False,
        "foregroundColor": {"opaqueColor": {"themeColor": "ACCENT3"}}}, "fields": "fontFamily,fontSize,bold,foregroundColor"}})
    assert len(title) <= 90, (n, len(title), title)
    assert len(foot) <= 400, (n, len(foot))
    return sid, reqs, Slide(f"{sid}_slide")


def align(s, tab, cells, how="END"):
    for r, c in cells:
        s.reqs.append({"updateParagraphStyle": {"objectId": tab, "cellLocation": {"rowIndex": r, "columnIndex": c},
                                                "textRange": {"type": "ALL"}, "style": {"alignment": how}, "fields": "alignment"}})


def bold_cells(s, tab, cells, color_=None):
    for r, c in cells:
        st, f = {"bold": True}, "bold"
        if color_:
            st["foregroundColor"] = {"opaqueColor": {"themeColor": color_}}
            f += ",foregroundColor"
        s.reqs.append({"updateTextStyle": {"objectId": tab, "cellLocation": {"rowIndex": r, "columnIndex": c},
                                           "textRange": {"type": "ALL"}, "style": st, "fields": f}})


def space_below(s, oid, pt):
    s.reqs.append({"updateParagraphStyle": {"objectId": oid, "textRange": {"type": "ALL"},
                                            "style": {"spaceBelow": {"magnitude": pt, "unit": "PT"}}, "fields": "spaceBelow"}})


def NB(t):
    """Non-breaking space between a number and its unit."""
    return re.sub(r"(\d) (g|kW|MW|MPa|kPa|m|mm|rpm|°C|K|kg|t|W/m²)(?=[\s,.;:)]|$)", "\\1\u00a0\\2", t)


def lead_items(items, sep="\n"):
    """[(bold lead, rest), ...] -> runs."""
    items = [(NB(a), NB(b)) for a, b in items]
    runs = []
    for i, (lead, rest) in enumerate(items):
        if lead:
            runs.append((lead, {"bold": True}))
        runs.append((rest + (sep if i < len(items) - 1 else ""), {}))
    return runs


def card(s, oid, x, y, w, h, title, body, fill="ACCENT6", size=10, title_color="ACCENT1"):
    s.text(oid, x, y, w, h, [(title + "\n", {"bold": True, "size": 11, "color": title_color}), (NB(body), {})],
           size=size, kind="ROUND_RECTANGLE", fill=fill)
    s.reqs.append({"updateParagraphStyle": {"objectId": oid, "textRange": {"type": "ALL"}, "style": {
        "alignment": "START", "spaceBelow": {"magnitude": 3, "unit": "PT"}}, "fields": "alignment,spaceBelow"}})


def clean(reqs):
    return [r for r in reqs if not ("updateParagraphStyle" in r and r["updateParagraphStyle"]["style"] == {"alignment": "START"}
                                    and "cellLocation" not in r["updateParagraphStyle"])]


def batches(reqs, limit=9000):
    out, cur, n = [], [], 2
    for r in reqs:
        L = len(json.dumps(r, ensure_ascii=False, separators=(",", ":"))) + 1
        if cur and n + L > limit:
            out.append(cur)
            cur, n = [], 2
        cur.append(r)
        n += L
    if cur:
        out.append(cur)
    return out


from PIL import ImageFont  # noqa: E402

_FONTS = {False: ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", 100),
          True: ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 100)}
WARN = []


def tw(text, size, bold=False):
    """Rendered width in pt (Liberation Sans = Arial metrics)."""
    return _FONTS[bold].getlength(text) * size / 100


def _cell(oid, r, c):
    return {"objectId": oid, "cellLocation": {"rowIndex": r, "columnIndex": c}}


def _tstyle(oid, r, c, size, bold=False, color_=None, rng=None):
    st, f = {"fontSize": {"magnitude": size, "unit": "PT"}}, ["fontSize"]
    if bold:
        st["bold"] = True; f.append("bold")
    if color_:
        st["foregroundColor"] = {"opaqueColor": {"themeColor": color_}}; f.append("foregroundColor")
    if rng is None:
        tr = {"type": "ALL"}
    else:
        tr = {"type": "FIXED_RANGE", "startIndex": rng[0], "endIndex": rng[1]}
        if not (bold or color_):
            return None
        st.pop("fontSize"); f.remove("fontSize")
    return {"updateTextStyle": {**_cell(oid, r, c), "textRange": tr, "style": st, "fields": ",".join(f)}}


def u16(t):
    return len(t.encode("utf-16-le")) // 2


def mtable(s, oid, x, y, col_w, header, body, foot=None, size=10, hsize=10, space=8.5, aligns=None, col_fill=None,
           emph=None, label_bold=True, inset=14.4):
    """Compact table: header row + ONE body row whose cells hold the column as paragraphs (+ optional bold total row).
    Rows line up because no body value may wrap (checked with Arial metrics). emph: {(i, c): {"bold":..,"color":..}}."""
    ncol = len(header)
    aligns = aligns or ["START"] + ["END"] * (ncol - 1)
    nrows = 2 + (1 if foot else 0)
    R = s.reqs
    R.append({"createTable": {"objectId": oid, "rows": nrows, "columns": ncol, "elementProperties": {
        "pageObjectId": s.page, "size": {"width": {"magnitude": round(sum(col_w) * 12700), "unit": "EMU"},
                                         "height": {"magnitude": round(20 * nrows * 12700), "unit": "EMU"}},
        "transform": {"scaleX": 1, "scaleY": 1, "translateX": round(x * 12700), "translateY": round(y * 12700), "unit": "EMU"}}}})
    by_w = {}
    for c, w in enumerate(col_w):
        by_w.setdefault(w, []).append(c)
    for w, cols in by_w.items():
        R.append({"updateTableColumnProperties": {"objectId": oid, "columnIndices": cols, "tableColumnProperties": {
            "columnWidth": {"magnitude": round(w * 12700), "unit": "EMU"}}, "fields": "columnWidth"}})
    R.append({"updateTableRowProperties": {"objectId": oid, "rowIndices": list(range(nrows)), "tableRowProperties": {
        "minRowHeight": {"magnitude": round(18 * 12700), "unit": "EMU"}}, "fields": "minRowHeight"}})
    def fill(r, c, rs, cs, colr, valign=None):
        props, f = {"tableCellBackgroundFill": {"solidFill": {"color": {"themeColor": colr}}}}, "tableCellBackgroundFill.solidFill.color"
        if valign:
            props["contentAlignment"] = valign; f += ",contentAlignment"
        R.append({"updateTableCellProperties": {"objectId": oid, "tableRange": {"location": {"rowIndex": r, "columnIndex": c}, "rowSpan": rs, "columnSpan": cs},
                                                "tableCellProperties": props, "fields": f}})
    fill(0, 0, nrows, ncol, "LIGHT1", "MIDDLE")
    fill(0, 0, 1, ncol, "DARK2")
    for c, colr in (col_fill or {}).items():
        fill(1, c, 1, 1, colr)
    if foot:
        fill(2, 0, 1, ncol, "ACCENT6")
    R.append({"updateTableBorderProperties": {"objectId": oid, "tableRange": {"location": {"rowIndex": 0, "columnIndex": 0}, "rowSpan": nrows, "columnSpan": ncol},
              "borderPosition": "ALL", "tableBorderProperties": {"tableBorderFill": {"solidFill": {"color": {"rgbColor": {"red": 0.835, "green": 0.855, "blue": 0.875}}}},
                                                                 "weight": {"magnitude": 0.75, "unit": "PT"}, "dashStyle": "SOLID"},
              "fields": "tableBorderFill,weight,dashStyle"}})
    def para(r, c, sp):
        st, f = {}, []
        if aligns[c] != "START":
            st["alignment"] = aligns[c]; f.append("alignment")
        if sp:
            st["spaceBelow"] = {"magnitude": sp, "unit": "PT"}; f.append("spaceBelow")
        if f:
            R.append({"updateParagraphStyle": {**_cell(oid, r, c), "textRange": {"type": "ALL"}, "style": st, "fields": ",".join(f)}})
    for c in range(ncol):
        cw = col_w[c] - inset
        if header[c]:
            R.append({"insertText": {**_cell(oid, 0, c), "text": header[c]}})
            R.append(_tstyle(oid, 0, c, hsize, True, "LIGHT1"))
            para(0, c, 0)
            if max(tw(h_, hsize, True) for h_ in header[c].split("\n")) > cw:
                WARN.append(f"{oid} header col {c} '{header[c]}' {tw(header[c], hsize, True):.0f} > {cw:.0f}")
        vals = [row[c] for row in body]
        R.append({"insertText": {**_cell(oid, 1, c), "text": "\n".join(vals)}})
        lb = label_bold and c == 0
        R.append(_tstyle(oid, 1, c, size, lb))
        i0 = 0
        for i, t in enumerate(vals):
            e = (emph or {}).get((i, c))
            if e:
                q = _tstyle(oid, 1, c, size, e.get("bold", False), e.get("color"), (i0, i0 + u16(t)))
                if q:
                    R.append(q)
            if tw(t, size, lb or bool(e and e.get("bold"))) > cw:
                WARN.append(f"{oid} col {c} '{t}' {tw(t, size, lb):.0f} > {cw:.0f}")
            i0 += u16(t) + 1
        para(1, c, space)
        if foot:
            R.append({"insertText": {**_cell(oid, 2, c), "text": foot[c]}})
            R.append(_tstyle(oid, 2, c, size, True))
            para(2, c, 0)
    return 24 + len(body) * (size * 1.15 + space) + 8 + (24 if foot else 0)  # estimated height


def gtable(s, oid, x, y, col_w, cells, size=10, hsize=10, aligns=None, fills=None, inset=14.4, rowh=22):
    """Ordinary grid table (one cell per value) for text that may wrap."""
    ncol, nrows = len(cells[0]), len(cells)
    aligns = aligns or ["START"] * ncol
    R = s.reqs
    R.append({"createTable": {"objectId": oid, "rows": nrows, "columns": ncol, "elementProperties": {
        "pageObjectId": s.page, "size": {"width": {"magnitude": round(sum(col_w) * 12700), "unit": "EMU"},
                                         "height": {"magnitude": round(rowh * nrows * 12700), "unit": "EMU"}},
        "transform": {"scaleX": 1, "scaleY": 1, "translateX": round(x * 12700), "translateY": round(y * 12700), "unit": "EMU"}}}})
    by_w = {}
    for c, w in enumerate(col_w):
        by_w.setdefault(w, []).append(c)
    for w, cols in by_w.items():
        R.append({"updateTableColumnProperties": {"objectId": oid, "columnIndices": cols, "tableColumnProperties": {
            "columnWidth": {"magnitude": round(w * 12700), "unit": "EMU"}}, "fields": "columnWidth"}})
    R.append({"updateTableRowProperties": {"objectId": oid, "rowIndices": list(range(nrows)), "tableRowProperties": {
        "minRowHeight": {"magnitude": round(rowh * 12700), "unit": "EMU"}}, "fields": "minRowHeight"}})
    def fill(r, c, rs, cs, colr, valign=None):
        props, f = {"tableCellBackgroundFill": {"solidFill": {"color": {"themeColor": colr}}}}, "tableCellBackgroundFill.solidFill.color"
        if valign:
            props["contentAlignment"] = valign; f += ",contentAlignment"
        R.append({"updateTableCellProperties": {"objectId": oid, "tableRange": {"location": {"rowIndex": r, "columnIndex": c}, "rowSpan": rs, "columnSpan": cs},
                                                "tableCellProperties": props, "fields": f}})
    fill(0, 0, nrows, ncol, "LIGHT1", "MIDDLE")
    fill(0, 0, 1, ncol, "DARK2")
    for (r, c, rs, cs), colr in (fills or {}).items():
        fill(r, c, rs, cs, colr)
    R.append({"updateTableBorderProperties": {"objectId": oid, "tableRange": {"location": {"rowIndex": 0, "columnIndex": 0}, "rowSpan": nrows, "columnSpan": ncol},
              "borderPosition": "ALL", "tableBorderProperties": {"tableBorderFill": {"solidFill": {"color": {"rgbColor": {"red": 0.835, "green": 0.855, "blue": 0.875}}}},
                                                                 "weight": {"magnitude": 0.75, "unit": "PT"}, "dashStyle": "SOLID"},
              "fields": "tableBorderFill,weight,dashStyle"}})
    lines = 0
    for r, row in enumerate(cells):
        rl = 1
        for c, t in enumerate(row):
            if not t:
                continue
            R.append({"insertText": {**_cell(oid, r, c), "text": t}})
            b = r == 0 or c == 0
            R.append(_tstyle(oid, r, c, hsize if r == 0 else size, b, "LIGHT1" if r == 0 else None))
            if aligns[c] != "START":
                R.append({"updateParagraphStyle": {**_cell(oid, r, c), "textRange": {"type": "ALL"}, "style": {"alignment": aligns[c]}, "fields": "alignment"}})
            rl = max(rl, math.ceil(tw(t, hsize if r == 0 else size, b) / (col_w[c] - inset)))
        lines += rl
    return lines


SLIDES = {}


def slide(fn):
    SLIDES[int(fn.__name__[1:])] = fn
    return fn


# ================================================================================================ slides (v3: 100 kW / 500 kW / 1 MW, plain language)
# Case keys in space_tea: suncatcher (100 kW), mid500 (500 kW, generic next-generation satellite), stampede (1 MW).
KEYS = ("suncatcher", "mid500", "stampede")
LBL = {"suncatcher": "100 kW", "mid500": "500 kW", "stampede": "1 MW"}


# ================================================================================================ 1
@slide
def s1():
    sid, R, s = new_slide(
        1, "SCOPE & REFERENCE LOADS",
        "Our 100 kW, 500 kW and 1 MW loads track three announced orbital data center programs",
        "Google Research blog, Suncatcher system design; Satellite Today, 6 Nov 2025. SpaceX AI1 specs: notebookcheck (Jul 2026), "
        "notateslaapp (Aug 2026); wccftech (analyst, next generation 350–400 kW). Cowboy Space: Data Center Frontier; Satnews, 18 May 2026. "
        "Model: space_tea/src/space_tea/cases.py, architectures.py, MODEL_LIMITATIONS.md.")
    c = CASES
    cells = [["Load", "Real program it represents", "Announced power per satellite (version, date)", "Why this load"],
             ["100 kW", "Google Project Suncatcher: early demo data centers",
              "Two prototypes with Planet, early 2027. Each future satellite is “a data center rack”; no kW published.",
              "Our assumption for a rack-class satellite"],
             ["500 kW", "SpaceX Starmind: next-generation satellite",
              "Jan 2026 filing: ~100 kW (reported). AI1, Jul 2026: 150 kW peak. AI1, Aug 2026: 250 kW peak (175 average). "
              "Next: 350–400 kW (analyst).",
              "Next step up on that path, between 250 kW and 1 MW"],
             ["1 MW", "Cowboy Space Stampede: upper-stage class",
              "Upper stage stays in orbit as a ~1 MW data center (5 Vera Rubin racks, 20–25 t). Filed May 2026; launch by end 2028.",
              "Largest announced unit"]]
    cells = [[NB(x) for x in row] for row in cells]
    gtable(s, f"{sid}_map", 36, 106, [62, 140, 296, 150], cells, rowh=22)
    alt = "/".join(f"{c[k].alt_km:g}" for k in KEYS)
    term = " / ".join(f"{c[k].fso_terminals}" for k in KEYS)
    mass = " / ".join(f"{c[k].spacecraft_kg / 1000:.1f}" for k in KEYS)
    s.text(f"{sid}_mod", 36, 272, 648, 20, [("Modeled: ", {"bold": True}),
           (NB(f"dawn-dusk orbit, {alt} km; {term} terminals to despin; the whole vehicle spins ({mass} t); racks on the rim."), {})],
           size=10)
    v = PARAMS
    body = [("Boundary: ", "chip cold plates to space, each option cooling the chips directly: panels, heat transport, pumps or heat pipes, "
             "ammonia, solar for pump power, spin hardware, despun optics, power to the rim and launch. "),
            ("Metric: ", f"installed $/kW = (NOAK hardware + kg × launch $/kg) ÷ design kW at ${v['launch.usd_per_kg'].base:,.0f}/kg, "
             f"{v['life.years'].base:g}-year life, 90th-percentile micrometeoroid margin; every option re-optimized; spun tube ÷ the cheaper alternative.")]
    s.text(f"{sid}_scope", 36, 296, 648, 60, lead_items(body, sep=""), size=10, fill="ACCENT6", valign="MIDDLE")
    return R + s.reqs


# ================================================================================================ 2
@slide
def s2():
    sid, R, s = new_slide(
        2, "ARCHITECTURES",
        "All three share panels and the coolant boundary; they differ in what moves the ammonia",
        "space_tea/src/space_tea/architectures.py (pumped_loop, lhp, spun_ts), cases.py; space_tea/outputs/trade_summary.csv (1 MW values); "
        "space_tea/MODEL_LIMITATIONS.md. Pumped loop follows the ISS active thermal control system; heat-pipe wick: Ku, NASA Goddard; "
        "flown heat-pipe sizes: cases.py sources.")
    v = PARAMS
    pl, lh, ts = TS[("stampede", "pumped_loop")], TS[("stampede", "lhp")], TS[("stampede", "spun_ts")]
    tips = ts.get("rack_layout", "tips") == "tips"
    nv = int(float(ts["n_vanes"]))
    cells = [["", "Pumped ammonia loop", "Loop heat pipes", "Spun thermosiphon"],
             ["Moves the NH₃", f"Pumps, {v['pl.dp_kpa'].base:g} kPa; single phase", f"Wick, {v['lhp.pore_radius_um'].base:g} µm pores; two-phase",
              "Spin, g = ω²r; two-phase"],
             ["Radiator temp.", f"{float(pl['t_rad_mean_c']):.1f} °C mean, {v['it.dt_glide'].base:g} K glide",
              f"{float(lh['t_rad_mean_c']):.0f} °C (boils at {float(lh['t_sat_c']):.0f} °C)",
              f"{float(ts['t_rad_mean_c']):.1f} °C (boils at {float(ts['t_sat_c']):.1f} °C)"],
             ["Units at 1 MW", f"{int(v['pl.n_loops'].base * v['pl.zones_per_loop'].base)} valve zones in {int(v['pl.n_loops'].base)} loops",
              f"{int(float(lh['independent_units']))} heat pipes of {v['lhp.q_max_kw'].base:g} kW", f"{int(float(ts['n_tubes'])):,} sealed tubes, {nv} vanes"],
             ["Pump power, 1 MW", f"{float(pl['pump_kw']):.0f} kW ({float(pl['pump_frac']) * 100:.1f}% of servers)", "None",
              "None: the chips boil the NH₃" if tips else f"{float(ts['pump_kw']):.0f} kW: coolant up vane tips"],
             ["Extra hardware", f"{v['pl.pump_redundancy'].base:g}× pumps, accumulators, valves", "Evaporators, vapor and liquid lines",
              "Racks on the rim, spin control"],
             ["Weakest point", "No flow-distribution analysis", f"{v['lhp.q_max_kw'].base:g} kW each; flown units ≤ 1–2 kW",
              f"No flooding data; {float(ts['vane_height_m']):.0f} m vanes"]]
    gtable(s, f"{sid}_tab", 36, 108, [114, 178, 178, 178], cells, fills={(1, 3, 6, 1): "ACCENT4"}, rowh=24)
    s.text(f"{sid}_shared", 36, 306, 648, 46, [("Same for all three: ", {"bold": True}),
           (NB(f"tube-and-fin panels radiating from both faces, AZ-93 white paint (ε {v['env.eps'].base:.2f}, α {v['env.alpha'].base:.2f}), 6061 fins, "
               f"server coolant {v['it.t_return_c'].base:g}/{v['it.t_return_c'].base - v['it.dt_glide'].base:g} °C, cooled directly at the chips (no heat exchanger), "
               "NOAK factory costs, 90th-percentile micrometeoroid margin. Spun option: racks on the rim, spokes only (no hub radiator)."), {})],
           size=10, fill="ACCENT6", valign="MIDDLE")
    return R + s.reqs


# ================================================================================================ 3
AREA_KW = [float(TS[("stampede", a)]["area_m2"]) / 1000 for a in ("pumped_loop", "lhp", "spun_ts")]


@slide
def s3():
    sid, R, s = new_slide(
        3, "ENVIRONMENT & RADIATOR SIZING",
        "At 70/60 °C coolant every option needs {} m² of two-sided panel per kW".format(
            "–".join(f"{x:.1f}" for x in (min(AREA_KW), max(AREA_KW)))),
        "space_tea/src/space_tea/environment.py, radiator.py, cases.py; outputs/trade_summary.csv, trade_results.json (starmind_calibration). "
        "Published design: SpaceX Starmind AI1, Jul 2026 (notebookcheck). View = Earth view factor; sink = (absorbed/εσ)^¼. Impact margin: extra area "
        "for 90th-percentile micrometeoroid and debris losses. At 650 km (100 kW case) absorbed flux is 2–3% lower "
        f"({float(TS[('suncatcher', 'pumped_loop')]['q_abs_w_m2']):.0f} / {float(TS[('suncatcher', 'spun_ts')]['q_abs_w_m2']):.0f} W/m²).")
    v = PARAMS
    eps = v["env.eps"].base
    qa_f = float(TS[("stampede", "pumped_loop")]["q_abs_w_m2"])
    qa_s = float(TS[("stampede", "spun_ts")]["q_abs_w_m2"])
    per_F = eps * env.Q_IR_EARTH + v["env.alpha"].base * env.ALBEDO * env.SOLAR * v["env.f_alb"].base
    sink = lambda q: (q / (eps * env.SIGMA_SB)) ** 0.25  # noqa: E731
    left = [["Input (600 km)", "Value"],
            ["Earth infrared", f"{env.Q_IR_EARTH:g} W/m²; albedo factor {v['env.f_alb'].base:.2f}"],
            ["Coating", f"AZ-93: ε {eps:.2f} ({v['env.eps'].low:.2f}–{v['env.eps'].high:.2f}), α {v['env.alpha'].base:.2f}"],
            ["Fixed panel", f"Edge-on: view {qa_f / per_F:.2f}, {qa_f:.0f} W/m², {sink(qa_f):.0f} K"],
            ["Spun panel", f"Rotating: view {qa_s / per_F:.2f}, {qa_s:.0f} W/m², {sink(qa_s):.0f} K"],
            ["Blockage factor", f"{v['env.view_eff_fixed'].base:.2f} fixed; spun {v['env.view_eff_spun'].base:.2f} × vane view"],
            ["Server coolant", f"{v['it.t_return_c'].base:g}/{v['it.t_return_c'].base - v['it.dt_glide'].base:g} °C, at the chips"]]
    mtable(s, f"{sid}_env", 36, 108, [104, 196], left[0], left[1:], aligns=["START", "START"])
    A = ("pumped_loop", "lhp", "spun_ts")
    t = {a: TS[("stampede", a)] for a in A}
    margin = lambda a: 1 / (1 - float(t[a]["capacity_lost_eol"])) - 1  # noqa: E731
    right = [["1 MW result", "Pumped", "Heat pipes", "Spun"],
             ["Radiator temp.", *[f"{float(t[a]['t_rad_mean_c']):.1f} °C" for a in A]],
             ["Tube mm / pitch m", *[f"{float(t[a]['tube_od_mm']):g} / {float(t[a]['pitch_m']):.2f}" for a in A]],
             ["Vane view to space", "–", "–", f"{float(t['spun_ts']['view_spoke']):.2f}"],
             ["Impact margin", *[f"+{margin(a) * 100:.0f}%" if margin(a) >= 0.01 else f"+{margin(a) * 100:.1f}%" for a in A]],
             ["Planform area", *[f"{float(t[a]['area_m2']):,.0f} m²" for a in A]],
             ["Net W/m²", *[f"{float(t[a]['q_w_m2']):.0f}" for a in A]],
             ["Panel kg/m²", *[f"{float(t[a]['areal_kg_m2']):.2f}" for a in A]],
             ["Panel kg/kW", *[f"{kw('stampede', a, 'panels'):.2f}" for a in A]]]
    mtable(s, f"{sid}_res", 350, 108, [112, 74, 74, 74], right[0], right[1:], col_fill={3: "ACCENT4"})
    cal = TR["starmind_calibration"]["120 kW average"]
    s.text(f"{sid}_cal", 36, 302, 648, 44, [("Check against a published design: ", {"bold": True}),
           (NB(f"110 m² of radiators for a 120 kW-average satellite implies ~{cal['radiator_mean_c']:.0f} °C radiators. At 70/60 °C our pumped loop "
               f"needs {cal['area_at_base_boundary_m2']:.0f} m², so this boundary is conservative for all three."), {})], size=10, fill="ACCENT6", valign="MIDDLE")
    return R + s.reqs


# ================================================================================================ 4
@slide
def s4():
    sid, R, s = new_slide(
        4, "SPUN-TUBE PHYSICS",
        "Flooding, not pumping head, caps a spun tube at ~{:.1f} kW and sets the {:.1f} rpm spin at 1 MW".format(
            float(TS[("stampede", "spun_ts")]["kw_per_tube"]), float(TS[("stampede", "spun_ts")]["rpm"])),
        "space_tea/src/space_tea/spin.py (flooding_q_max, a_for_bond, coriolis_ratio, heads), envelope.py; space_tea/outputs/envelope_flooding.csv, "
        "envelope_pumping_heads.csv, trade_summary.csv; siphon-shared/space_product_spec.json. Flooding correlations as in the moonshot's geowell_tea "
        "(Kutateladze per Pushkina-Sorokin; Wallis).")
    v = PARAMS
    cells = [["Axial g", "10.7 mm", "16.6 mm", "22.9 mm", "Bond no."]]
    d = TS[("stampede", "spun_ts")]
    a_des = float(d["a_evap_g"])
    bores = (10.7, 16.6, 22.9)
    dcol = 1 + min(range(3), key=lambda i: abs(bores[i] - float(d["tube_id_mm"])))
    gs = [float(r["accel_g"]) for r in FLOOD]
    design_row = 1 + min(range(len(gs)), key=lambda i: abs(math.log(gs[i] / a_des)))
    for i, r in enumerate(FLOOD, start=1):
        g = float(r["accel_g"])
        cells.append([f"{g:g} g", f2(r["usable_kw_id10.7mm"]), f2(r["usable_kw_id16.6mm"]), f2(r["usable_kw_id22.9mm"]), f"{float(r['bond_id16.6mm']):.1f}"])
    s.text(f"{sid}_cap", 36, 106, 330, 20, [("Usable kW per tube (60% of flooding limit), by bore", {"bold": True})], size=11)
    mtable(s, f"{sid}_tab", 36, 128, [66, 66, 66, 66, 66], cells[0], cells[1:], col_fill={dcol: "ACCENT4"},
           emph={(design_row - 1, dcol): {"bold": True, "color": "ACCENT1"}})
    r_e = float(d["rim_radius_m"]) - v["ts.l_evap_m"].base
    tsat = float(d["t_sat_c"])
    bo_in = (spin.props(tsat)["rho_l"] - spin.props(tsat)["rho_v"]) * float(d["a_inner_g"]) * G0 * (float(d["tube_id_mm"]) / 1e3) ** 2 / spin.props(tsat)["sigma"]
    lhp_head = spin.capillary_head(v["lhp.pore_radius_um"].base * 1e-6, tsat) / 1e3
    groove = HEADS["Grooved heat pipe, r_p 0.25 mm"]
    p_des = SPEC["tube"]["design_pressure_mpa"]
    items = [
        ("Flooding sets the spin. ", f"Flooding correlations (Kutateladze C = {v['ts.flooding_C'].base:g}, Wallis 0.725) with g → ω²r at the evaporator "
         f"exit, run at ≤ {v['ts.flood_margin'].base * 100:.0f}% of the limit: {float(d['kw_per_tube']):.2f} kW per tube needs {float(d['a_evap_g']):.2f} g "
         f"at r = {r_e:.1f} m, i.e. {float(d['rpm']):.1f} rpm."),
        (("Bond number ≥ 4 at the inboard end is close behind: " if bo_in < 6 else "Bond number at the inboard end does not bind: "),
         f"{float(d['a_inner_g']):.3f} g at {float(d['hub_radius_m']):g} m gives {bo_in:.1f} (≥ 4 needed; below it, liquid slugs plug the bore)."),
        ("Rim cap: ", f"≤ {v['ts.a_rim_max_g'].base:g} g (arrays, racks); the {float(d['rim_radius_m']):.1f} m rim sees {float(d['a_rim_g']):.2f} g."),
        ("Hub size sets the vanes: ", f"a {float(d['hub_radius_m']):g} m hub (optimized) lets {int(float(d['n_vanes']))} vanes {float(d['vane_height_m']):.0f} m "
         f"along the axis stay spin-stable and see {float(d['view_spoke']) * 100:.0f}% of space. Taller vanes on a smaller hub would spin about an unstable axis."),
        ("Pumping head never binds: ", f"{float(d['centrifugal_head_kpa']):.0f} kPa from spin vs {lhp_head:.0f} kPa for a loop-heat-pipe wick. "
         f"Coriolis on the vapor: {float(d['coriolis_ratio']) * 100:.0f}% of the field, not modeled."),
        ("Fairing and wall: ", f"11.9 m sealed tubes fit New Glenn (~22 m) and Starship (~17 m): no joints in orbit. At "
         f"{v['ts.design_c'].base:g} °C ammonia is at {p_des:.2f} MPa; a {v['ts.allowable_mpa'].base:g} MPa allowable stress needs a "
         f"~{p_des * float(d['tube_od_mm']) / (2 * v['ts.allowable_mpa'].base):.1f} mm wall; we use {float(d['wall_mm']):.2f} mm for handling "
         f"(factory_tea: 80 °C, 4.2 MPa)."),
    ]
    s.text(f"{sid}_lim", 384, 106, 300, 246, lead_items(items), size=10)
    space_below(s, f"{sid}_lim", 4)
    lo = TWO[("low_spin", 500, "stampede")]
    s.text(f"{sid}_tn", 36, 308, 330, 44, [("Shaded: ", {"bold": True}), (NB(f"1 MW high-spin bore; bold: nearest row to its {a_des:.2f} g. Low spin runs a "
           f"{float(lo['tube_id_mm']):.1f} mm bore at {float(lo['a_evap_g']):.2f} g for {float(lo['kw_per_tube']):.2f} kW. Bond no. is for the 16.6 mm bore."), {})],
           size=10, color_="ACCENT3")
    return R + s.reqs


# ================================================================================================ 5
@slide
def s5():
    _h, _l = TWO[("high_spin", 500, "stampede")], TWO[("low_spin", 500, "stampede")]
    _rh, _rl = float(_h["vs_best_alternative"]), float(_l["vs_best_alternative"])
    sid, R, s = new_slide(
        5, "TWO SPIN DESIGNS",
        (f"At 1 MW low spin beats high spin ({_rl:.2f} vs {_rh:.2f}): its bigger rim keeps taller vanes stable" if _rl < _rh else
         f"With the hub free to grow ({float(_h['inboard_radius_m']):g} m at 1 MW), high spin beats low spin: {_rh:.2f} vs {_rl:.2f}"),
        "space_tea/outputs/two_designs.csv ($500/kg rows), spin_rate_trade.csv; space_tea/src/space_tea/run.py (DESIGNS, spin_rate_trade); "
        "space_tea/RESULTS.md §4, §4b. Flight cost per tube is the space_tea fit; factory_tea gives $" + str(FT_TUBE) + " for the 1 MW high-spin element.")
    h, l = TWO[("high_spin", 500, "stampede")], TWO[("low_spin", 500, "stampede")]
    lo_rpms = sorted({float(TWO[("low_spin", L, c)]["rpm"]) for L in (100, 200, 500, 3600) for c in CASES})
    def gstr(r):
        return f"{float(r['a_evap_g']):.2f} / {float(r['a_inboard_g']):.2f} / {float(r['a_rim_g']):.2f}"
    cells = [["1 MW, $500/kg", f"High spin, {float(h['rpm']):.1f} rpm", f"Low spin, {lo_rpms[0]:.1f}–{lo_rpms[-1]:.1f} rpm"],
             ["Inboard / rim radius", f"{float(h['inboard_radius_m']):.1f} / {float(h['rim_radius_m']):.1f} m", f"{float(l['inboard_radius_m']):.1f} / {float(l['rim_radius_m']):.1f} m"],
             ["g: evap. / inboard / rim", gstr(h), gstr(l)],
             ["Tube diameter × wall", f"{float(h['tube_od_mm']):g} × {float(h['wall_mm']):g} mm", f"{float(l['tube_od_mm']):g} × {float(l['wall_mm']):g} mm"],
             ["kW per tube; tubes/MW", f"{float(h['kw_per_tube']):.2f}; {int(h['tubes_per_mw']):,}", f"{float(l['kw_per_tube']):.2f}; {int(l['tubes_per_mw']):,}"],
             ["Vanes × height; view", f"{h['n_vanes']} × {float(h['vane_height_m']):.0f} m; {float(h['view_spoke']):.2f}",
              f"{l['n_vanes']} × {float(l['vane_height_m']):.0f} m; {float(l['view_spoke']):.2f}"],
             ["Flight cost per tube", f"${h['usd_per_tube_flight']}", f"${l['usd_per_tube_flight']}"],
             ["kg per kW", f2(h["kg_per_kw"]), f2(l["kg_per_kw"])],
             ["Hardware $ per kW", f"${f0(h['hw_usd_per_kw'])}", f"${f0(l['hw_usd_per_kw'])}"]]
    mtable(s, f"{sid}_tab", 36, 108, [140, 115, 125], cells[0], cells[1:], col_fill={1: "ACCENT4"})
    from space_tea.radiator import tube_kg_per_m
    L = PARAMS["ts.segment_m"].base
    mh = tube_kg_per_m(float(h["tube_od_mm"]) / 1e3, float(h["wall_mm"]) / 1e3) * L
    ml = tube_kg_per_m(float(l["tube_od_mm"]) / 1e3, float(l["wall_mm"]) / 1e3) * L
    s.text(f"{sid}_note", 36, 300, 380, 52, [("The hub radius is optimized: ", {"bold": True}),
           (NB(f"racks line the vane tips, so a bigger hub lets taller vanes stay spin-stable, at the cost of a standoff frame and more spin-up "
               f"propellant. Best at 1 MW: {float(h['inboard_radius_m']):g} m (high spin) and {float(l['inboard_radius_m']):g} m (low spin)."), {})], size=10)
    st = [r for r in SPINT if r["case"] == "stampede"]
    _b = min((x for x in st if x["feasible"] == "True"), key=lambda x: float(x["vs_best_alternative"]))
    best_cell = (float(_b["hub_radius_m"]), float(_b["rim_cap_g"]))
    hubs = sorted({float(r["hub_radius_m"]) for r in st})
    caps = sorted({float(r["rim_cap_g"]) for r in st})
    grid = [["Inboard r"] + [f"≤ {cp:g} g" for cp in caps]]
    fills = {}
    for i, hb in enumerate(hubs, start=1):
        row = [f"{hb:g} m"]
        for j, cp in enumerate(caps, start=1):
            r = next(x for x in st if float(x["hub_radius_m"]) == hb and float(x["rim_cap_g"]) == cp)
            row.append(f2(r["vs_best_alternative"]) if r["feasible"] == "True" else "fails")
            if (hb, cp) == best_cell:
                fills[(i, j)] = "ACCENT4"
        grid.append(row)
    s.text(f"{sid}_cap", 432, 106, 252, 34, [("Fixed hubs at 1 MW: spun ÷ best alternative, $500/kg", {"bold": True})], size=11)
    mtable(s, f"{sid}_spin", 432, 144, [68, 46, 46, 46, 46], grid[0], grid[1:],
           emph={(i - 1, j): {"bold": True, "color": "ACCENT1"} for (i, j) in fills})
    best = min((x for x in st if x["feasible"] == "True"), key=lambda x: float(x["vs_best_alternative"]))
    g_in = 0.1 * 2.0 / float(h["rim_radius_m"])
    s.text(f"{sid}_sn", 432, 254, 252, 98, lead_items([
        ("Designs (hub floats): ", f"high spin {f2(h['vs_best_alternative'])}, low spin {f2(l['vs_best_alternative'])}. "),
        ("2 m at 0.1 g fails: ", f"the inboard end sees {g_in:.3f} g, Bond number < 4. "),
        ("Best cell (bold): ", f"{f2(best['vs_best_alternative'])} at {float(best['hub_radius_m']):g} m and ≤ {float(best['rim_cap_g']):g} g"
         + (": racks rated above 0.5 g are the remaining lever." if float(best["rim_cap_g"]) > 0.5 else "."))], sep=""),
        size=10)
    return R + s.reqs


# ================================================================================================ 6
FT_TUBE = json.load(open(REPO / "factory_tea" / "outputs" / "results.json"))["space"]["flight_usd_per_tube"]


@slide
def s6():
    hw_pl = float(TS[("stampede", "pumped_loop")]["hw_usd_per_kw"])
    hw_ts = float(TS[("stampede", "spun_ts")]["hw_usd_per_kw"])
    saving = round((hw_pl - hw_ts) / 10) * 10
    dkg_pl = float(TS[("stampede", "spun_ts")]["kg_per_kw"]) - float(TS[("stampede", "pumped_loop")]["kg_per_kw"])
    sid, R, s = new_slide(
        6, "MASS & COST AT 1 MW",
        (f"At 1 MW the spun tube saves ${saving:,}/kW of hardware but adds {dkg_pl:.1f} kg/kW over a pumped loop"
         if dkg_pl > 0 else f"At 1 MW the spun tube saves ${saving:,}/kW of hardware and {-dkg_pl:.1f} kg/kW of mass"),
        "space_tea/outputs/mass_breakdown.csv, cost_breakdown.csv (stampede rows), two_designs_tea_inputs.json (spin extras); "
        f"space_tea/src/space_tea/architectures.py (_hw_panel_cost, spun_ts cost). Tube cost cross-check: factory_tea ${FT_TUBE}/tube "
        "(siphon-shared/finished_raw_index.json, factory_tea/RESULTS.md). Components rounded.")
    A = ("pumped_loop", "lhp", "spun_ts")
    k = "stampede"
    groups = [
        ("Panels, frame, checks", ["panels", "vane_standoffs"], ["panels", "panel_qa", "tubes_and_fins", "flight_qa", "coating_structure"]),
        ("Lines, valves, NH₃", ["lines", "ammonia", "it_coolant_to_rim"], ["lines", "ammonia", "it_coolant_to_rim"]),
        ("Pumps or heat pipes", ["pumps_accumulators", "evaporators"], ["pumps", "lhp_units"]),
        ("Heat exchanger, saddles", ["interface_hx", "rim_hx", "evaporator_interface"], ["interface_hx", "rim_hx", "evaporator_interface"]),
        ("Solar for pump power", ["solar_for_pumps"], ["solar_for_pumps"]),
        ("Spin, power to rim", ["spin_propellant", "spin_control", "despun_optics", "rim_power"], ["spin_systems", "rim_power"]),
    ]
    hdr = ["Pump\nloop", "Heat\npipes", "Spun\ntube"]
    cells = [["Component"] + hdr + hdr]
    for lab, mparts, cparts in groups:
        ms = [sum(kw(k, a, p) for p in mparts) for a in A]
        cs = [sum(kw(k, a, p, "cost") for p in cparts) for a in A]
        cells.append([lab] + [f"{x:.2f}" if x > 0.005 else "–" for x in ms] + [f"{x:,.0f}" if x >= 0.5 else "–" for x in cs])
    cells.append(["Total"] + [f2(TS[(k, a)]["kg_per_kw"]) for a in A] + [f"{float(TS[(k, a)]['hw_usd_per_kw']):,.0f}" for a in A])
    s.text(f"{sid}_g1", 176, 106, 138, 18, [("kg per kW", {"bold": True})], size=10, align="CENTER")
    s.text(f"{sid}_g2", 314, 106, 138, 18, [("Hardware $ per kW", {"bold": True})], size=10, align="CENTER")
    mtable(s, f"{sid}_tab", 36, 126, [140, 46, 46, 46, 46, 46, 46], cells[0], cells[1:-1], foot=cells[-1], col_fill={3: "ACCENT4", 6: "ACCENT4"})
    pumps = kw(k, "pumped_loop", "pumps", "cost")
    solar = kw(k, "pumped_loop", "solar_for_pumps", "cost")
    n_lhp = int(float(TS[(k, "lhp")]["independent_units"]))
    lhp_unit = PARAMS["lhp.unit_usd"].base + PARAMS["lhp.qa_usd"].base
    ti = json.load(open(OUT / "two_designs_tea_inputs.json"))["high_spin"]
    nt = int(float(TS[(k, "spun_ts")]["n_tubes"]))
    tf = kw(k, "spun_ts", "tubes_and_fins", "cost") * 1000 / nt
    qa = PARAMS["ts.flight_qa_usd_per_tube"].base
    pt = float(TS[(k, "spun_ts")]["usd_per_tube_flight"])
    items = [
        ("Pumped loop: ", f"pumps ${pumps:,.0f}/kW plus the solar array that powers them, ${solar:,.0f}/kW at ${PARAMS['solar.usd_per_w'].base:g}/W."),
        ("Loop heat pipes: ", f"{n_lhp} units at ${lhp_unit / 1000:g}k each."),
        ("Spin extras ", f"(spin systems + power to the rim): ${ti['trade.ours_extra_mw']}/kW at 1 MW (2 terminals), "
         f"${ti['trade.ours_extra_rack']:,}/kW at 100 kW (4 terminals)."),
        ("Flight tube ", f"${pt:.0f} = ${tf:.0f} tube and fin + ${qa:.0f} flight quality checks + ${pt - tf - qa:.0f} coating (factory_tea: ${FT_TUBE})."),
        ("Mass: ", f"spun panels weigh more ({kw(k, 'spun_ts', 'panels'):.2f} vs {kw(k, 'pumped_loop', 'panels'):.2f} kg/kW, thicker wall) "
         + (lambda x: f"with {x:.0f}% more area" if x >= 0 else f"despite {-x:.0f}% less area")(
             float(TS[(k, 'spun_ts')]['area_m2']) / float(TS[(k, 'pumped_loop')]['area_m2']) * 100 - 100)
         + f" ({int(float(TS[(k, 'spun_ts')]['n_vanes']))} vanes see {float(TS[(k, 'spun_ts')]['view_spoke']) * 100:.0f}% of space); the "
         f"{float(TS[(k, 'spun_ts')]['hub_radius_m']):g} m hub frame adds {kw(k, 'spun_ts', 'vane_standoffs'):.2f}; no pumps."),
    ]
    s.text(f"{sid}_txt", 468, 106, 216, 206, lead_items(items), size=10)
    space_below(s, f"{sid}_txt", 4)
    d = {g[0]: [sum(kw(k, a, p, "cost") for p in g[2]) for a in A] for g in groups}
    pan = d["Panels, frame, checks"][2] - d["Panels, frame, checks"][0]
    lin = d["Lines, valves, NH₃"][0] - d["Lines, valves, NH₃"][2]
    sol = d["Solar for pump power"][0] - d["Solar for pump power"][2]
    hx = d["Heat exchanger, saddles"][2] - d["Heat exchanger, saddles"][0]
    sp = d["Spin, power to rim"][2]
    s.text(f"{sid}_sum", 36, 322, 648, 24, lead_items([("Saving vs pumped loop: ", f"pumps ${pumps:,.0f} + pump solar ${sol:,.0f} + lines ${lin:,.0f} "
           f"− spin and rim power ${sp:,.0f} − saddles ${hx:,.0f} − panels ${pan:,.0f} ≈ ${hw_pl - hw_ts:,.0f}/kW.")]), size=10, fill="ACCENT6", valign="MIDDLE")
    return R + s.reqs


# ================================================================================================ 7
def breakeven(case, design):
    """Lowest launch $/kg where spun installed = cheaper of the two alternatives, from the $500/kg designs
    (hardware gap / mass gap against each alternative; an alternative that is heavier never crosses)."""
    t = TWO[(design, 500, case)]
    xs = []
    for alt in ("pumped_loop", "lhp"):
        dh = float(TS[(case, alt)]["hw_usd_per_kw"]) - float(t["hw_usd_per_kw"])
        dm = float(t["kg_per_kw"]) - float(TS[(case, alt)]["kg_per_kw"])
        if dm > 0:
            xs.append((dh / dm, alt))
    return min(xs) if xs else (None, None)


@slide
def s7():
    def last_win(c):
        xs = sorted((int(r["launch_usd_per_kg"]), float(r["ts_vs_best_alternative"])) for r in SWEEP if r["case"] == c)
        wins = [L for L, x in xs if x < 1]
        return None if not wins else (wins[-1], wins[-1] == xs[-1][0])
    lw = {c: last_win(c) for c in KEYS}
    def phrase(c):
        w = lw[c]
        return f"{LBL[c]} never" if w is None else (f"{LBL[c]} at every price" if w[1] else f"{LBL[c]} up to ${w[0]:,}/kg")
    sid, R, s = new_slide(
        7, "LAUNCH PRICE & SPIN TAX",
        s7_title(phrase),
        "space_tea/outputs/launch_sweep.csv, two_designs.csv, scenarios.csv ('no despun optics needed'), trade_summary.csv; space_tea/src/space_tea/cases.py "
        "(spin.fso_*). Break-even = hardware gap ÷ mass gap at the $500/kg designs. Launch: TechCrunch (Feb 2026), Satnews (Aug 2026).")
    labels = {100: "$100 (Starship Goal)", 3600: "$3,600 (Falcon 9)"}
    prices = sorted({int(r["launch_usd_per_kg"]) for r in SWEEP})
    cells = [["Launch $/kg"] + [LBL[c] for c in KEYS]]
    fills = {}
    for i, L in enumerate(prices, start=1):
        row = [labels.get(L, f"${L:,}")]
        for j, c in enumerate(KEYS, start=1):
            x = float(next(r for r in SWEEP if int(r["launch_usd_per_kg"]) == L and r["case"] == c)["ts_vs_best_alternative"])
            row.append(f"{x:.2f}")
            if x < 1:
                fills[(i, j)] = "ACCENT4"
        cells.append(row)
    s.text(f"{sid}_cap", 36, 106, 360, 20, [("Spun ÷ best alternative, high spin (bold: spun cheaper)", {"bold": True})], size=11)
    mtable(s, f"{sid}_tab", 36, 128, [120, 80, 80, 80], cells[0], cells[1:],
           emph={(i - 1, j): {"bold": True, "color": "ACCENT1"} for (i, j) in fills})
    nm = {"pumped_loop": "pumped loop", "lhp": "loop heat pipes"}
    def best_at(c, L):
        r = next(x for x in SWEEP if x["case"] == c and int(x["launch_usd_per_kg"]) == L)
        return min(("pumped_loop", "lhp"), key=lambda a: float(r[f"{a}_usd_per_kw"]))
    parts = []
    for c in KEYS:
        lo_, hi_ = best_at(c, prices[0]), best_at(c, prices[-1])
        parts.append(f"{LBL[c]}: {nm[lo_]}" + ("" if lo_ == hi_ else f" ({nm[hi_]} at Falcon 9)"))
    s.text(f"{sid}_alt", 36, 314, 360, 38, [("Best alternative: ", {"bold": True}), ("; ".join(parts) + ".", {})], size=10)
    be = [["Break-even launch", "High spin", "Low spin"]]
    for c in KEYS:
        row = [LBL[c]]
        for dsg in ("high_spin", "low_spin"):
            x, _ = breakeven(c, dsg)
            row.append("none" if x is None else (f">${x / 1000:.0f}k/kg" if x > 5000 else f"~${round(x, -1 if x < 1000 else -2):,.0f}/kg"))
        be.append(row)
    mtable(s, f"{sid}_be", 414, 108, [110, 85, 75], be[0], be[1:])
    sc = {r["case"]: float(r["ts_vs_best_alternative"]) for r in SCEN if r["scenario"].startswith("no despun")}
    base = {r["case"]: float(r["ts_vs_best_alternative"]) for r in SCEN if r["scenario"].startswith("base")}
    fso = PARAMS["spin.fso_usd_per_terminal"].base
    nS = CASES["suncatcher"].fso_terminals
    body = (f"Each optical terminal on a spinning bus must be despun (assumed ${fso / 1000:g}k, {PARAMS['spin.fso_kg_per_terminal'].base:g} kg). "
            f"Four terminals add ${nS * fso / CASES['suncatcher'].q_design_kw:,.0f}/kW at 100 kW.\nWithout despun optics, at $500/kg:\n"
            f"100 kW: {base['suncatcher']:.2f} → {sc['suncatcher']:.2f}\n500 kW: {base['mid500']:.2f} → {sc['mid500']:.2f}\n"
            f"1 MW (2 terminals): {base['stampede']:.2f} → {sc['stampede']:.2f}")
    card(s, f"{sid}_tax", 414, 210, 270, 142, "Spin tax", body, fill="ACCENT5", title_color="DARK1")
    return R + s.reqs


def s7_title(phrase):
    ph = {c: phrase(c) for c in ("mid500", "stampede", "suncatcher")}
    allp = [LBL[c] for c, x in ph.items() if x.endswith("at every price")]
    rest = [x for c, x in ph.items() if not x.endswith("at every price")]
    head = " and ".join(allp) + " at every price" if allp else ""
    return "High spin wins " + "; ".join(([head] if head else []) + rest)


# ================================================================================================ 8
FLIP_NAMES = {"lhp.q_max_kw": "10 kW heat pipes", "spin.fso_usd_per_terminal": "dearer despun optics", "launch.usd_per_kg": "Falcon 9 prices",
              "panel.struct_kg_m2_spun": "heavier spun structure", "spin.min_inertia_ratio": "a stricter spin margin"}


def s8_title():
    """Which single inputs (over their ranges) lift 500 kW or 1 MW above 1, the fixed-hub test excluded."""
    flips = {}
    for (c, k), r in TORN.items():
        if c in ("mid500", "stampede") and k != "ts.hub_radius_m":
            vals = [float(r[x]) for x in ("ratio_at_low", "ratio_at_high") if r[x] not in ("nan", "")]
            if vals and max(vals) > 1.0:
                flips.setdefault(k, []).append(c)
    if not flips:
        return "No single input lifts 500 kW or 1 MW above 1 within its range"
    def who(cs):
        return "both" if len(cs) == 2 else ("500 kW" if cs[0] == "mid500" else "1 MW")
    parts = [f"{FLIP_NAMES.get(k, k)} ({who(cs)})" for k, cs in sorted(flips.items(), key=lambda kv: -len(kv[1]))]
    return "Only " + " or ".join(parts) + " lift 500 kW or 1 MW above 1"


@slide
def s8():
    sid, R, s = new_slide(
        8, "ASSUMPTIONS & SENSITIVITY",
        s8_title(),
        "space_tea/src/space_tea/cases.py (PARAMS base/low/high, sources); space_tea/outputs/tornado_ts_ratio.csv (one input at a time, "
        "$500/kg, every option re-optimized). Launch: TechCrunch, Satnews; impact flux: order of magnitude of NASA ORDEM 3.1; arrays: Starpath.")
    reg = [
        ("launch.usd_per_kg", "Launch price, $/kg", "{:,.0f}", "{:,.0f}–{:,.0f}", "Falcon 9 / Starship"),
        ("spin.standoff_kg_m2", "Hub frame, kg/m²", "{:g}", "{:g}–{:g}", "Assumption"),
        ("ts.a_rim_max_g", "Rim cap, g", "{:g}", "{:g}–{:g}", "Assumption"),
        ("spin.min_inertia_ratio", "Spin stability margin", "{:g}", "{:g}–{:g}", "Major-axis rule"),
        ("panel.struct_kg_m2_spun", "Spun structure, kg/m²", "{:g}", "{:g}–{:g}", "Assumption"),
        ("spin.fso_usd_per_terminal", "Despun optics, $k each", "{:g}", "{:g}–{:g}", "Assumption"),
        ("lhp.q_max_kw", "Heat pipe size, kW", "{:g}", "{:g}–{:g}", "Flown units ≤ 1–2 kW"),
        ("pl.pump_usd_per_loop", "Pump package, $k/loop", "{:g}", "{:g}–{:g}", "Assumption"),
    ]
    cells = [["Input", "Base", "Range", "Basis", "1 MW: low → high", "100 kW / 500 kW"]]
    fills = {}
    for i, (key, lab, bf, rf, basis) in enumerate(reg, start=1):
        p = PARAMS[key]
        sc = 1e-3 if key in ("spin.fso_usd_per_terminal", "pl.pump_usd_per_loop") else 1
        t = {c: TORN[(c, key)] for c in CASES}
        mw = f"{f2(t['stampede']['ratio_at_low'])} → {f2(t['stampede']['ratio_at_high'])}"
        sm = (f"{f2(t['suncatcher']['ratio_at_low'])}→{f2(t['suncatcher']['ratio_at_high'])} / "
              f"{f2(t['mid500']['ratio_at_low'])}→{f2(t['mid500']['ratio_at_high'])}")
        cells.append([lab, bf.format(p.base * sc), rf.format(p.low * sc, p.high * sc), basis, mw, sm])
        if max(float(t["mid500"][x]) for x in ("ratio_at_low", "ratio_at_high")) > 1.0:
            fills[(i, 5)] = "ACCENT5"
        if max(float(t["stampede"][x]) for x in ("ratio_at_low", "ratio_at_high")) > 1.0:
            fills[(i, 4)] = "ACCENT5"
    mtable(s, f"{sid}_tab", 36, 108, [140, 48, 74, 120, 110, 156], cells[0], cells[1:],
           aligns=["START", "END", "END", "START", "START", "START"],
           emph={(i - 1, j): {"bold": True, "color": "ACCENT2"} for (i, j) in fills})
    nxt = [TORN[("mid500", k2)] for k2 in ("solar.usd_per_w", "panel.struct_kg_m2_fixed", "panel.deploy_frac_spun")]
    tiny = max(float(TORN[("mid500", k2)]["swing"]) for k2 in ("ts.flood_margin", "cost.al_usd_kg", "cost.usd_per_tube_m"))
    s.text(f"{sid}_nxt", 36, 314, 648, 36, [("Also at 500 kW: ", {"bold": True}),
           (f"solar $/W {f2(nxt[0]['ratio_at_low'])} → {f2(nxt[0]['ratio_at_high'])}, fixed-panel structure {f2(nxt[1]['ratio_at_low'])} → "
            f"{f2(nxt[1]['ratio_at_high'])}, spun deployment share {f2(nxt[2]['ratio_at_low'])} → {f2(nxt[2]['ratio_at_high'])}. "
            f"Flooding margin, aluminum price and tube $/m move it ≤ {tiny:.2f}. Orange: the ratio rises above 1.", {})], size=10)
    return R + s.reqs


# ================================================================================================ 9
@slide
def s9():
    hn, ln = HI["head"], LO["head"]
    def mval(x):
        x = x.strip().replace("$", "").replace("M", "")
        return float(x)
    def chance(x):
        return x.strip()
    fy = lambda cash: next(int(yr) for yr, ph, rev in cash if rev.strip() != "$0")  # noqa: E731
    yr0 = 2026
    title = (f"High spin earns +${mval(hn['NPV']):.0f}M NPV with {chance(hn['Probability NPV > 0 (Monte Carlo)'])} odds; "
             f"low spin waits until {yr0 + fy(LO['cash'])} and loses ${abs(mval(ln['NPV'])):.0f}M")
    sid, R, s = new_slide(
        9, "BUSINESS CASE",
        title,
        "inputs/space_radiators.toml, inputs/space_radiators_lowspin.toml, inputs/conventions.toml; tea/space_radiators.py; results/space_radiators{,_lowspin}/summary.md. "
        "Capture ramp 5/15/30/40% of spin-compatible kW. ABI Research (1.54 GW in orbit by 2035); BIS Research (67% annual revenue growth); "
        "factory_tea v1 FOAK $1,640/tube.")
    def tv(sec, name):
        return TOML[sec][name]
    odc1, gr = tv("odc", "mw_first_year"), tv("odc", "growth")
    smw, smid = tv("odc", "share_mw_class")["base"], tv("odc", "share_mid_class")["base"]
    assert "500 kW" in tv("odc", "share_mid_class")["unit"]
    cm, cmid, cr = tv("spin", "compat_mw"), tv("spin", "compat_mid"), tv("spin", "compat_rack")
    l30, dec, flo = tv("launch", "usd_per_kg_2030"), tv("launch", "decline"), tv("launch", "floor")
    disc = tv("company", "price_discount")
    rdy, rdo, nre, opx = tv("company", "rd_years")["base"], tv("company", "rd_opex")["base"], tv("company", "nre")["base"], tv("company", "commercial_opex")["base"]
    lr, noak = tv("learning", "rate_hardware"), tv("learning", "noak_experience")
    pc = lambda x: f"{x * 100:.0f}"  # noqa: E731
    left = [["Input", "Base", "Range"],
            ["Orbital compute", f"{odc1['base']} MW (2030), +{pc(gr['base'])}%/yr", f"{odc1['low']}–{odc1['high']} MW; {pc(gr['low'])}–{pc(gr['high'])}%"],
            ["Vehicle mix", f"{pc(smw)}% 1 MW, {pc(smid)}% 500 kW", f"1 MW {pc(tv('odc', 'share_mw_class')['low'])}–{pc(tv('odc', 'share_mw_class')['high'])}%"],
            ["Can spin", f"{pc(cm['base'])}% / {pc(cmid['base'])}% / {pc(cr['base'])}%",
             f"{pc(cm['low'])}–{pc(cm['high'])} / {pc(cmid['low'])}–{pc(cmid['high'])} / {pc(cr['low'])}–{pc(cr['high'])}%"],
            ["Launch price", f"${l30['base']} (2030), −{pc(dec['base'])}%/yr", f"${l30['low']}–{l30['high']:,}; floor ${flo['base']}"],
            ["Our price", f"{pc(disc['base'])}% below best option", f"{pc(disc['low'])}–{pc(disc['high'])}%"],
            ["Company costs", f"R&D: {rdy} yr × ${rdo / 1e6:g}M", f"+${nre / 1e6:g}M one-time; ${opx / 1e6:g}M/yr"],
            ["Learning", f"{pc(lr['base'])}%/doubling to {noak['base']} MW", f"{pc(lr['low'])}–{pc(lr['high'])}%; {noak['low']}–{noak['high']} MW"]]
    mtable(s, f"{sid}_in", 36, 108, [100, 140, 124], left[0], left[1:], aligns=["START", "START", "START"])
    fy_h, fy_l = fy(HI["cash"]), fy(LO["cash"])
    lp = lambda y: max(flo["base"], l30["base"] * (1 - dec["base"]) ** max(0, 2026 + y - 2030))  # noqa: E731
    def money(x):
        return x.replace("-$", "−$")
    def plus(x):
        return x if x.startswith("-") else "+" + x
    right = [["Result", "High spin", "Low spin"],
             ["NPV at 10%", money(plus(hn["NPV"])), money(plus(ln["NPV"]))],
             ["IRR", hn["IRR"].replace("-", "−"), ln["IRR"].replace("-", "−")],
             ["Chance NPV > 0", hn["Probability NPV > 0 (Monte Carlo)"], ln["Probability NPV > 0 (Monte Carlo)"]],
             ["Peak cash need", hn["Peak cash need"], ln["Peak cash need"]],
             ["First sales", f"{yr0 + fy_h} (${round(lp(fy_h), -1):,.0f}/kg)", f"{yr0 + fy_l} (${round(lp(fy_l), -1):,.0f}/kg)"],
             ["Revenue, 2041", hn["Revenue in final year"], ln["Revenue in final year"]],
             ["NOAK reached", str(yr0 + int(hn["NOAK reached in year"])), str(yr0 + int(ln["NOAK reached in year"]))]]
    mtable(s, f"{sid}_out", 414, 108, [104, 82, 84], right[0], right[1:], col_fill={1: "ACCENT4"})
    brk = {q: a for q, a, b in HI["brk"]}
    sens = {k: (lo, alo, hi, ahi) for k, lo, alo, hi, ahi in HI["sens"]}
    pdisc = sens["company.price_discount"]
    plx = sens["trade.pl_extra"]
    def m(x):
        x = x.strip()
        v = float(x.replace("$", "").replace("M", "").replace(",", "")) if x.endswith("M") else float(x.replace("$", "").replace(",", "")) / 1e6
        return f"{'−' if v < 0 else '+'}${abs(v):.0f}M"
    bp = BP["head"]
    same = bp["NPV"] == HI["head"]["NPV"]
    txt = ([("High spin is the better design in every class ", {"bold": True}), ("(hub sized per load). ", {})] if same else
           [("Better design per class: ", {"bold": True}), (f"{money(plus(bp['NPV']))}, {bp['Probability NPV > 0 (Monte Carlo)']} odds. ", {})]) + [
           ("NPV = 0 (high spin) at ", {"bold": True}),
           (f"a {float(brk['Price discount at which NPV = 0']) * 100:.1f}% discount, {float(brk['Orbital compute deployed in 2030 (MW) for NPV = 0']):.0f} MW in 2030, "
            f"or ${brk['2030 launch price ($/kg) at which NPV = 0']}/kg launch in 2030. ", {}),
           ("Largest NPV swings: ", {"bold": True}),
           (f"our discount ({float(pdisc[0]) * 100:.0f}–{float(pdisc[2]) * 100:.0f}%: {m(pdisc[1])} to {m(pdisc[3])}) and the pumped loop's "
            f"pump-power cost (${plx[0]}–{plx[2]}/kW: {m(plx[1])} to {m(plx[3])}).", {})]
    s.text(f"{sid}_be", 36, 306, 648, 48, txt, size=10, fill="ACCENT6", valign="MIDDLE")
    return R + s.reqs


# ================================================================================================ 10
@slide
def s10():
    sid, R, s = new_slide(
        10, "HOW MUCH TO TRUST IT",
        "Tube cost and fin physics are well grounded; flooding under spin has never been measured",
        "results/space_radiators{,_lowspin}/summary.md (kill metrics); space_tea/MODEL_LIMITATIONS.md; space_tea/RESULTS.md §5–6 and "
        "trade_results.json (slide26_checks); space_tea/src/space_tea/envelope.py (tilted-rig g = sin(tilt)); docs/deck_review.md; inputs/space_radiators.toml.")
    lab = {"MW class: our installed cost at NOAK / best non-spun alternative": "1 MW NOAK cost ÷ incumbent price ≤ 0.85",
           "MW class: NOAK product cost / pumped-loop cost": "NOAK product cost ÷ pumped loop ≤ 0.70",
           "Spin-compatible share of orbital compute (kW-weighted)": "Share of compute that can spin ≥ 0.25",
           "Probability NPV > 0": "Chance NPV > 0 ≥ 50%",
           "Revenue at full scale vs big-enough line": "2041 revenue ÷ $1B line ≥ 1"}
    lo = {k: (v, p) for k, v, t, p in LO["kills"]}
    cells = [["Kill metric", "High", "Low"]]
    fills = {}
    def short(x):
        x = x.strip()
        return re.sub(r" ?x \(.*\)$| ?x$| fraction$", "", x).replace("x", "")
    for i, (k, v, t, p) in enumerate(HI["kills"], start=1):
        vl, pl_ = lo[k]
        cells.append([lab[k], f"{short(v)} {'pass' if p == 'yes' else 'fail'}", f"{short(vl)} {'pass' if pl_ == 'yes' else 'fail'}"])
        if p != "yes":
            fills[(i, 1)] = "ACCENT5"
        if pl_ != "yes":
            fills[(i, 2)] = "ACCENT5"
    mtable(s, f"{sid}_kill", 36, 108, [226, 64, 64], cells[0], cells[1:],
           emph={(i - 1, j): {"bold": True, "color": "ACCENT2"} for (i, j) in fills})
    ics = TOML["company"]["incumbent_cost_share"]["base"]
    cc = [float(TWO[(d, 500, "stampede")]["vs_best_alternative"]) for d in ("high_spin", "low_spin")]
    s.text(f"{sid}_kn", 36, 244, 354, 30, [("Row 1 ", {"bold": True}), (f"uses the incumbent's price (cost ÷ {ics:g}, a {1 / ics * 100 - 100:.0f}% margin). "
           f"Cost ÷ cost it is {cc[0]:.2f} / {cc[1]:.2f} at $500/kg.", {})], size=10, color_="DARK1")
    s.text(f"{sid}_vcap", 36, 276, 354, 18, [("Validate, cheapest first", {"bold": True})], size=11)
    tilt = lambda g: math.degrees(math.asin(g))  # noqa: E731
    steps = [f"Tilted rig\n{tilt(0.02):.0f}–{tilt(0.5):.0f}° tilt: 0.02–0.5 g", "Turntable\nCoriolis, start-up", "Parabolic flight\nreal low g",
             "Rideshare demo\nin the R&D years"]
    w, gap, x0, y0 = 78, 14, 36, 296
    for i, t in enumerate(steps):
        x = x0 + i * (w + gap)
        s.text(f"{sid}_st{i}", x, y0, w, 58, [(t.split("\n")[0] + "\n", {"bold": True}), (t.split("\n")[1], {})], size=10, color_="LIGHT1",
               kind="ROUND_RECTANGLE", fill="DARK2", align="CENTER", valign="MIDDLE")
        if i < len(steps) - 1:
            s.line(f"{sid}_ar{i}", x + w + 1, y0 + 29, x + w + gap - 1, y0 + 29, color_="ACCENT3", weight=1.5, end_arrow="FILL_ARROW")
    c26 = TR["slide26_checks"]
    a, b = c26["a"], c26["b"]
    items = [
        ("Well grounded: ", "fin conduction (exact solution), ammonia vapor pressure (within 1% of NIST; latent heat ~4% high), "
         "vane view factors (ray-traced), launch arithmetic."),
        ("Assumed, wide ranges: ", "structure and deployment mass (a top driver), pump, heat-pipe and optics costs, impact flux (run NASA ORDEM), "
         "market size and spin shares."),
        ("Untested: ", f"flooding and Bond-number limits under rotation, Coriolis, start-up, racks lining {float(TS[('stampede', 'spun_ts')]['vane_height_m']):.0f} m vane tips, "
         f"deploying the vanes on a {float(TS[('stampede', 'spun_ts')]['hub_radius_m']):g} m hub frame, "
         "servicing a spinning vehicle. Not compared: pumped two-phase loops, vapor-chamber panels."),
        ("Backup deck slide 26 fixes: ", f"0.02–0.1 g holds only at {a['radius_m_for_0p02g_at_2rpm']:.1f}–{a['radius_m_for_0p1g_at_4rpm']:.1f} m radius (rim: "
         f"{a['rim_g_2rpm']:.2f}–{a['rim_g_4rpm']:.2f} g); ~270× is vs a grooved heat pipe ({b['ratio_vs_grooved'][0]:.0f}–{b['ratio_vs_grooved'][1]:.0f}×) "
         f"but {b['ratio_vs_lhp'][0]:.1f}–{b['ratio_vs_lhp'][1]:.1f}× a loop-heat-pipe wick; a ground turntable puts 1 g across the tube."),
    ]
    s.text(f"{sid}_trust", 408, 106, 276, 248, lead_items(items), size=10)
    space_below(s, f"{sid}_trust", 4)
    return R + s.reqs



def retext(n, oid):
    """Requests that replace one existing box's text with what the builder now generates."""
    reqs = clean(SLIDES[n]())
    out = [{"deleteText": {"objectId": oid, "textRange": {"type": "ALL"}}}]
    for r in reqs:
        k = next(iter(r))
        if k in ("insertText", "updateTextStyle", "updateParagraphStyle") and r[k]["objectId"] == oid and "cellLocation" not in r[k]:
            out.append(r)
    return out


# ------------------------------------------------------------------------------------------ main
if __name__ == "__main__":
    want = [int(a) for a in sys.argv[1:]] or sorted(SLIDES)
    for n in want:
        WARN.clear()
        reqs = clean(SLIDES[n]())
        for w in WARN:
            print("WARN", w)
        for k, b in enumerate(batches(reqs), start=1):
            p = HERE / f"{PREFIX}{n:02d}_{k}.json"
            txt = json.dumps(b, ensure_ascii=False, separators=(",", ":"))
            p.write_text(txt)
            print(p.name, len(b), len(txt))
