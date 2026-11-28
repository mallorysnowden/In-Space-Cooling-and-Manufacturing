"""Manufacturing deep-dive slides mfd01..mfd10 for the overnight briefing deck.

Numbers: factory_tea @ work/integration cca9ac4 (outputs/*.csv, RESULTS.md, src/factory_tea/*), plus
re-derived values in derived_mfd.json (derive_mfd.py imports factory_tea read-only).
Usage: python3 build_mfd.py N   -> writes /home/claude/slides/briefing/mfdNN_k.json batches (<= ~11.5K chars each).
"""
import json, sys
sys.path.insert(0, "/home/claude/slides")
from sb import Slide, replace_text, color

OUT = "/home/claude/slides/briefing"
DECK = "1nibaX3I7w1RdAZ_BixK_WRsc4irRvVHx6Z6-hy8AKVo"
WARN = []


# ------------------------------------------------------------------ helpers
def est_lines(text, size, width, bold=False, inset=7):
    """Rough Arial line count for a text in a box of `width` pt."""
    per = (0.58 if bold else 0.53) * size
    avail = max(width - 2 * inset, 1)
    n = 0
    for para in text.split("\n"):
        words, cur, k = para.split(" "), 0.0, 1
        for w in words:
            wl = len(w) * per
            if cur and cur + per + wl > avail:
                k += 1; cur = wl
            else:
                cur += (per if cur else 0) + wl
        n += k
    return n


def check_box(oid, text, size, w, h, bold=False, ls=1.2):
    n = est_lines(text, size, w, bold)
    need = n * size * ls + 6
    if need > h:
        WARN.append(f"{oid}: ~{n} lines need {need:.0f}pt > box {h}pt")
    return n


def table_height(cells, col_w, size, header_size):
    tot = 0
    for r, row in enumerate(cells):
        s = header_size if r == 0 else size
        n = max(est_lines(str(v), s, w, bold=(r == 0 or c == 0), inset=7) for c, (v, w) in enumerate(zip(row, col_w)))
        tot += max(27, n * s * 1.2 + 15)
    return tot


def new_slide(n, topic, title, foot):
    sid = f"mfd{n:02d}"
    reqs = [{"duplicateObject": {"objectId": "tpl_mfg", "objectIds": {
        "tpl_mfg": f"{sid}_slide", "tplm_kicker": f"{sid}_kicker", "tplm_title": f"{sid}_title",
        "tplm_num": f"{sid}_num", "tplm_foot": f"{sid}_foot"}}}]
    reqs += replace_text(f"{sid}_kicker", f"MANUFACTURING DEEP DIVE · {n}/10 · {topic}")
    reqs += replace_text(f"{sid}_title", title)
    reqs += replace_text(f"{sid}_foot", foot)
    if len(title) > 85:
        WARN.append(f"{sid} title {len(title)} chars")
    check_box(f"{sid}_foot", foot, 9, 626, 36, ls=1.15)
    return sid, reqs, Slide(f"{sid}_slide")


def bold_cells(s, tab, cells_rc):
    for r, c in cells_rc:
        s.reqs.append({"updateTextStyle": {"objectId": tab, "cellLocation": {"rowIndex": r, "columnIndex": c},
                                           "textRange": {"type": "ALL"}, "style": {"bold": True}, "fields": "bold"}})


def color_cells(s, tab, cells_rc, col):
    for r, c in cells_rc:
        s.reqs.append({"updateTextStyle": {"objectId": tab, "cellLocation": {"rowIndex": r, "columnIndex": c},
                                           "textRange": {"type": "ALL"}, "style": {"foregroundColor": {"opaqueColor": color(col)}},
                                           "fields": "foregroundColor"}})


def card(s, oid, x, y, w, h, title, body, size=10, fill="ACCENT6", title_color="ACCENT1"):
    s.shape(f"{oid}_bg", "ROUND_RECTANGLE", x, y, w, h, fill=fill)
    runs = [(title + "\n", {"bold": True, "color": title_color}), (body, {})]
    s.text(f"{oid}_tx", x + 2, y + 1, w - 4, h - 2, runs, size=size)
    check_box(oid, title + "\n" + body, size, w - 4, h - 2)


def E_(v):
    return round(v * 12700)


def ltable(s, oid, x, y, col_w, row_h, cells, size=10, header_size=10, bold_cols=(0,), fills=None,
           border="#D5DADF", valign="MIDDLE", colors=None, end_cols=()):
    """Lean table: per cell one insertText + one updateTextStyle (no fontFamily; theme font is Arial)."""
    rows, cols = len(cells), len(cells[0])
    R = s.reqs
    R.append({"createTable": {"objectId": oid, "rows": rows, "columns": cols, "elementProperties": {
        "pageObjectId": s.page, "size": {"width": {"magnitude": E_(sum(col_w)), "unit": "EMU"}, "height": {"magnitude": E_(sum(row_h)), "unit": "EMU"}},
        "transform": {"scaleX": 1, "scaleY": 1, "translateX": E_(x), "translateY": E_(y), "unit": "EMU"}}}})
    for c, w in enumerate(col_w):
        R.append({"updateTableColumnProperties": {"objectId": oid, "columnIndices": [c], "tableColumnProperties": {
            "columnWidth": {"magnitude": E_(w), "unit": "EMU"}}, "fields": "columnWidth"}})
    hs = sorted(set(row_h))
    for h in hs:
        idx = [r for r, hh in enumerate(row_h) if hh == h]
        R.append({"updateTableRowProperties": {"objectId": oid, "rowIndices": idx, "tableRowProperties": {
            "minRowHeight": {"magnitude": E_(h), "unit": "EMU"}}, "fields": "minRowHeight"}})
    def rng(r, c, rs=1, cs=1):
        return {"location": {"rowIndex": r, "columnIndex": c}, "rowSpan": rs, "columnSpan": cs}
    R.append({"updateTableCellProperties": {"objectId": oid, "tableRange": rng(0, 0, rows, cols), "tableCellProperties": {
        "tableCellBackgroundFill": {"solidFill": {"color": color("LIGHT1")}}, "contentAlignment": valign},
        "fields": "tableCellBackgroundFill.solidFill.color,contentAlignment"}})
    R.append({"updateTableCellProperties": {"objectId": oid, "tableRange": rng(0, 0, 1, cols), "tableCellProperties": {
        "tableCellBackgroundFill": {"solidFill": {"color": color("DARK2")}}}, "fields": "tableCellBackgroundFill.solidFill.color"}})
    for (r, c, rs, cs), f in (fills or {}).items():
        R.append({"updateTableCellProperties": {"objectId": oid, "tableRange": rng(r, c, rs, cs), "tableCellProperties": {
            "tableCellBackgroundFill": {"solidFill": {"color": color(f)}}}, "fields": "tableCellBackgroundFill.solidFill.color"}})
    R.append({"updateTableBorderProperties": {"objectId": oid, "tableRange": rng(0, 0, rows, cols), "borderPosition": "ALL",
              "tableBorderProperties": {"tableBorderFill": {"solidFill": {"color": color(border)}}, "weight": {"magnitude": 0.75, "unit": "PT"},
                                        "dashStyle": "SOLID"}, "fields": "tableBorderFill,weight,dashStyle"}})
    for r, row in enumerate(cells):
        for c, val in enumerate(row):
            if val in ("", None):
                continue
            loc = {"rowIndex": r, "columnIndex": c}
            R.append({"insertText": {"objectId": oid, "cellLocation": loc, "text": val}})
            st, f = {"fontSize": {"magnitude": header_size if r == 0 else size, "unit": "PT"}}, "fontSize"
            if r == 0 or c in bold_cols:
                st["bold"] = True; f += ",bold"
            col_ = "LIGHT1" if r == 0 else (colors or {}).get((r, c))
            if col_:
                st["foregroundColor"] = {"opaqueColor": color(col_)}; f += ",foregroundColor"
            R.append({"updateTextStyle": {"objectId": oid, "cellLocation": loc, "textRange": {"type": "ALL"}, "style": st, "fields": f}})
            if c in end_cols and r > 0:
                R.append({"updateParagraphStyle": {"objectId": oid, "cellLocation": loc, "textRange": {"type": "ALL"},
                                                   "style": {"alignment": "END"}, "fields": "alignment"}})
    est = table_height(cells, col_w, size, header_size)
    print(f"{oid}: est height {est:.0f}pt, y {y}..{y + est:.0f}")
    if y + est > 352:
        WARN.append(f"{oid} may run to y{y + est:.0f}")


def tcard(s, oid, x, y, w, h, title, body, size=10, fill="ACCENT6", title_color="ACCENT1"):
    """Card as one rounded rectangle with its own text."""
    runs = [(title + "\n", {"bold": True, "color": title_color}), (body, {})]
    s.text(oid, x, y, w, h, runs, size=size, fill=fill, kind="ROUND_RECTANGLE")
    KEEP_ALIGN.add(oid)
    check_box(oid, title + "\n" + body, size, w, h)


KEEP_ALIGN = set()


def clean(reqs):
    return [r for r in reqs if not ("updateParagraphStyle" in r and r["updateParagraphStyle"]["style"] == {"alignment": "START"}
                                    and "cellLocation" not in r["updateParagraphStyle"]
                                    and r["updateParagraphStyle"]["objectId"] not in KEEP_ALIGN)]


def emit(n, reqs, limit=11900):
    reqs = clean(reqs)
    batches, cur = [], []
    for r in reqs:
        cand = cur + [r]
        if cur and len(json.dumps(cand, ensure_ascii=False, separators=(",", ":"))) > limit:
            batches.append(cur); cur = [r]
        else:
            cur = cand
    if cur:
        batches.append(cur)
    for k, b in enumerate(batches, 1):
        txt = json.dumps(b, ensure_ascii=False, separators=(",", ":"))
        open(f"{OUT}/mfd{n:02d}_{k}.json", "w").write(txt)
        print(f"mfd{n:02d}_{k}.json: {len(b)} requests, {len(txt)} chars")
    return batches


# ------------------------------------------------------------------ slide 1: scope and method
def slide1():
    sid, reqs, s = new_slide(
        1, "SCOPE AND METHOD",
        "One bottom-up model costs all five products; the index is factory cost ÷ raw metal",
        "factory_tea/src/factory_tea/products.py, prices.py, factory.py; outputs/index_summary.csv, index_breakdown.csv, pooling.csv. "
        "Units: icebank_tea case A, geowell_tea Case B, permafrost_tea, deck slides 23–25 (glacier), space_product_spec.json v1.0.1. "
        "NH₃ as costed (each app model's charge; ice bank liquid only); deep dive 5/10 sizes the fill. Prices: S&P Global, GMK Center, BLS, EIA.")
    cols = [78, 172, 140, 86, 58, 52, 62]
    cells = [["Product", "Unit costed", "Tube", "NH₃ costed", "Units/yr", "Raw", "Factory"],
             ["Cold storage", "12 m sealed, 25 m² wound fins", "80 × 1.9 mm 6061-T6", "0.3 kg, factory", "64,554", "$148", "$262"],
             ["Wells", "3 km string, 250 × 12 m segments", "136 × 6 mm L80 steel", "770 kg, field", "50", "$100k", "$206k"],
             ["Permafrost", "12 m + 3 m riser, 6 m² fins", "80 × 3 mm 6061-T6", "0.4 kg, field", "1,000", "$179", "$373*"],
             ["Glacier", "1 km unit, 84 × 12 m segments", "80 × 3.5 mm 6061-T6", "50 kg, field", "1,000", "$12.1k", "$19.5k"],
             ["In-space", "11.9 m tube + 1.6 m² 0.3 mm fin", "19.05 × 1.25 mm 6061-T6", "0.1 kg, factory", "50,000", "$19", "$370"]]
    ltable(s, f"{sid}_tab", 36, 108, cols, [24] * 6, cells, bold_cols=(0, 6))
    y0, hh, w, gap = 289, 64, 210, 9
    tcard(s, f"{sid}_c1", 36, y0, w, hh, "Index = factory-gate cost ÷ raw",
         "Raw = US metal price + factory NH₃. Cost adds bought tube and strip, stations, labor, energy, consumables, scrap, overhead.", size=10)
    tcard(s, f"{sid}_c2", 36 + w + gap, y0, w, hh, "Price = cost × 1.25; left out",
         "Overhead, margin (+25%), freight, install, field joints, field charge: each app model adds its own (deep dive 10/10).", size=10)
    tcard(s, f"{sid}_c3", 36 + 2 * (w + gap), y0, w + 2, hh, "Price and plant basis (NOAK)",
         "Al $5.3/kg, steel coil $1.52/kg, oil-well pipe $3.03/kg; 6,000 h/yr at 75% uptime; $48/h; capital 10% over 12 yr.", size=10)
    s.text(f"{sid}_note", 36, 271, 648, 16,
           [("Units/yr = base plan: 3 ice-bank sites, 50 wells, permafrost platform, glacier program, 50k space tubes (~2035). "
             "*Pooled; $529 alone.", {})], size=9, color_="ACCENT3")
    reqs += s.reqs
    return reqs


def fix1():
    """Slide 1 fix after render: column widths, re-make note and cards."""
    reqs = slide1()
    keep = []
    for r in reqs:
        k = next(iter(r))
        if k == "updateTableColumnProperties":
            keep.append(r)
        oid = r.get(k, {}).get("objectId", "")
        if oid in ("mfd01_c1", "mfd01_c2", "mfd01_c3", "mfd01_note") and k != "updateTableColumnProperties":
            keep.append(r)
    return [{"deleteObject": {"objectId": o}} for o in ("mfd01_c1", "mfd01_c2", "mfd01_c3", "mfd01_note")] + keep


# ------------------------------------------------------------------ slide 2: common vs unique
def slide2():
    sid, reqs, s = new_slide(
        2, "COMMON VS UNIQUE (TRADE 1)",
        "Three products share one 80 mm aluminum tube; wells and space stay unique",
        "factory_tea/RESULTS.md section A1; outputs/trade1_commonality.csv, pooling.csv; src/factory_tea/products.py, trades.py. "
        "Two factory alloys: 6061-T6 for every aluminum product, L80 for wells (trade 2, deep dive 3/10).")
    cols = [104, 252, 292]
    cells = [["Element", "Shared (who shares it)", "Unique (and why)"],
             ["Alloy and die", "6061-T6 for 4 of 5; one 80 mm die for 3", "Wells: L80 steel, 136 mm; space: 19.05 mm die"],
             ["Segment, caps", "12 m segments; friction-welded caps (4 of 5)", "Wells: plug, header, stainless reflux rings"],
             ["Condenser", "Wound Al fins: ice bank, permafrost, glacier", "Wells: heat pump; space: 0.3 mm laser-welded fin"],
             ["Fluid and test", "NH₃ in all; one charge and helium-test design", "Field charge and decay test: wells, glacier"],
             ["Field joints", "One orbital weld-station concept (3 apps)", "Wells 249 TIG; glacier 83 friction stir; permafrost ≤2"],
             ["Coating, checks", "Industrial quality checks for 4 of 5", "Aerogel (wells), buried coat, space flight cell"]]
    ltable(s, f"{sid}_tab", 36, 108, cols, [27] * 7, cells, fills={(1, 1, 6, 1): "ACCENT4"})
    s.text(f"{sid}_band", 36, 304, 648, 46,
           [("Pay-off: ", {"bold": True}),
            ("one alloy, one die set, one weld procedure and one station set for three products, so permafrost rides on "
             "ice-bank stations (3.0× alone → 2.1× pooled). Wells share only the charging know-how and the weld-station idea.", {})],
           size=11, fill="ACCENT6", kind="ROUND_RECTANGLE")
    KEEP_ALIGN.add(f"{sid}_band")
    check_box(f"{sid}_band", "Pay-off: one alloy, one die set, one weld procedure and one station set for three products, so permafrost rides on ice-bank stations (3.0× alone → 2.1× pooled). Wells share only the charging know-how and the weld-station idea.", 11, 648, 46)
    reqs += s.reqs
    return reqs


# ------------------------------------------------------------------ slide 3: material and wall
def slide3():
    """6061 vs L80 table (Mallory's request, 2026-11-28; factory_tea @ 8ea460d trade2_materials.csv)."""
    sid, reqs, s = new_slide(
        3, "MATERIAL: 6061 VS L80 (TRADE 2)",
        "6061 wins four of five on weight, toughness and cost; L80 wins wells on collapse",
        "factory_tea/outputs/trade2_materials.csv (delivered = tube + freight, $0.2–10/kg; space $1,000/kg). Also screened, none better: "
        "A333 Gr 6 low-temperature steel (+23–46% delivered), 304L (>2×), J55 (+22%, not rated for sour gas), duplex 2205 (~3×). "
        "L80 is sold only in well-pipe sizes, so 80 and 19 mm L80 are notional.")
    cols = [92, 52, 252, 252]
    cells = [["Application", "Pick", "Why it wins (qualitative)", "6061 vs L80 (quantitative)"],
             ["Cold storage", "6061", "All-Al unit, no galvanic couple with the fins; one alloy and die with permafrost, glacier",
              "$10.4 vs $12.8/m delivered (−19%); 1.24 vs 3.85 kg/m; 167 vs 45 W/m·K"],
             ["Wells", "L80", "Collapse sets the wall (29 MPa outside); rated for sour gas; matches the steel casing",
              "6061 needs 27 mm (>15% of diameter, fails) vs L80 6.0 mm; $208 vs $62/m; 25 vs 19 kg/m"],
             ["Permafrost", "6061", "L80 fails −40 °C toughness; shared 80 mm tube; coated Al suits the wet active layer",
              "$19.8 vs $28.7/m (−31%); 1.96 vs 5.7 kg/m; freight $3.9 vs $11.4/m"],
             ["Glacier", "6061", "L80 fails cold toughness; takes orbital friction-stir joints; freight decides",
              "$41 vs $60/m (−31%); at the gate $18 vs $14/m, but freight $23 vs $46/m (2.3 vs 4.6 kg/m)"],
             ["In-space", "6061", "L80 fails the flight-mass screen; NH₃–Al flight heritage; same alloy as the fin sheet",
              "$190 vs $229/m at $1,000/kg; 0.19 vs 0.23 kg/m even at a 0.5 mm L80 wall"]]
    ltable(s, f"{sid}_tab", 36, 108, cols, [27] + [39] * 5, cells, bold_cols=(0, 1), fills={(1, 1, 5, 1): "ACCENT4"})
    reqs += s.reqs
    return reqs


def fix_alloy3():
    """Replace deep dive 3 body with the 6061-vs-L80 table."""
    reqs = slide3()
    out = [{"deleteObject": {"objectId": o}} for o in ("mfd03_tab", "mfd03_band")]
    for r in reqs:
        k = next(iter(r))
        if k == "duplicateObject":
            continue
        out.append(r)
    return out


def redo_objects(fn, oids):
    """Delete and re-create the named (non-table) objects of a slide from its builder function."""
    reqs = fn()
    out = [{"deleteObject": {"objectId": o}} for o in oids]
    for r in reqs:
        k = next(iter(r))
        if k in ("createShape", "createLine", "updateShapeProperties", "insertText", "updateTextStyle", "updateParagraphStyle",
                 "updateLineProperties") and r[k].get("objectId") in oids and "cellLocation" not in r[k]:
            out.append(r)
    return out


def redo_cells(fn, tab, cells_rc):
    """Rewrite the text of some table cells from the builder function."""
    reqs = fn()
    out = []
    for r in reqs:
        k = next(iter(r))
        if k in ("insertText", "updateTextStyle", "updateParagraphStyle") and r[k].get("objectId") == tab and "cellLocation" in r[k]:
            loc = r[k]["cellLocation"]
            if (loc["rowIndex"], loc["columnIndex"]) in cells_rc:
                if k == "insertText":
                    out.append({"deleteText": {"objectId": tab, "cellLocation": loc, "textRange": {"type": "ALL"}}})
                out.append(r)
    return out


def fix_b():
    """Coordinator: refer to other slides as 'deep dive n/10'."""
    foot = [r for r in slide2() if "insertText" in r and r["insertText"]["objectId"] == "mfd02_foot"][0]["insertText"]["text"]
    return redo_objects(slide1, ["mfd01_c2"]) + replace_text("mfd02_foot", foot)


def fix_a():
    return redo_objects(slide1, ["mfd01_c3", "mfd01_note"]) + redo_cells(slide3, "mfd03_tab", {(1, 1), (1, 2), (2, 2), (4, 2), (5, 1), (5, 2)})


def rect(s, oid, x, y, w, h, fill):
    s.shape(oid, "RECTANGLE", x, y, w, h, fill=fill)


def label(s, oid, x, y, w, h, txt, size=10, bold=False, col="DARK1", align="START", valign="MIDDLE"):
    """Lean text box: TEXT_BOX has no fill/outline by default, theme font is Arial."""
    R = s.reqs
    R.append({"createShape": {"objectId": oid, "shapeType": "TEXT_BOX", "elementProperties": {
        "pageObjectId": s.page, "size": {"width": {"magnitude": E_(w), "unit": "EMU"}, "height": {"magnitude": E_(h), "unit": "EMU"}},
        "transform": {"scaleX": 1, "scaleY": 1, "translateX": E_(x), "translateY": E_(y), "unit": "EMU"}}}})
    if valign != "TOP":
        R.append({"updateShapeProperties": {"objectId": oid, "shapeProperties": {"contentAlignment": valign}, "fields": "contentAlignment"}})
    R.append({"insertText": {"objectId": oid, "text": txt}})
    st, f = {"fontSize": {"magnitude": size, "unit": "PT"}}, "fontSize"
    if bold:
        st["bold"] = True; f += ",bold"
    if col != "DARK1":
        st["foregroundColor"] = {"opaqueColor": color(col)}; f += ",foregroundColor"
    R.append({"updateTextStyle": {"objectId": oid, "textRange": {"type": "ALL"}, "style": st, "fields": f}})
    if align != "START":
        R.append({"updateParagraphStyle": {"objectId": oid, "textRange": {"type": "ALL"}, "style": {"alignment": align}, "fields": "alignment"}})


# ------------------------------------------------------------------ slide 4: extrusion make vs buy
def slide4():
    sid, reqs, s = new_slide(
        4, "EXTRUSION MAKE VS BUY (TRADE 3)",
        "Buy extruded tube: contract extrusion at $2.48/kg beats an $18M press below ~4,200 t/yr",
        "factory_tea/outputs/trade3_extrusion_curve.csv, trade3_extrusion_pooled.csv, scenario_lines.csv; src/factory_tea/extrusion.py. "
        "CRU NA Extrusions (2025) and CRU Aluminum Market Update (2026); press cost anchors Hydro Cressona, Taber, Vimetco, "
        "Sichuan Zhongde (alcircle, SMM). In-house cost includes billet upcharge, capital, crew, energy, dies, scrap, 10% overhead.")
    label(s, f"{sid}_ct", 36, 106, 400, 20, "Tube cost above metal, $/kg, vs Al tube volume (one 8 kt/yr press)", size=11, bold=True)
    x0, ybot, k, cw, pitch = 78, 318, 34.0, 32, 48
    vols = [(1, 8.027), (2, 4.397), (3, 3.187), (4, 2.582), (5, 2.219), (6, 1.977), (8, 1.675)]
    s.line(f"{sid}_ax", 66, ybot, 420, ybot, color_="ACCENT3", weight=1)
    for i, (v, c) in enumerate(vols):
        x = x0 + i * pitch
        h = min(c, 5.0) * k
        col = "ACCENT1" if c < 2.48 else "#9AA5B1"
        rect(s, f"{sid}_b{i}", x, ybot - h, cw, h, col)
        lab = f"${c:.2f}" + (" ↑" if c > 5 else "")
        if c < 2.6:    # at or below the toll line: label inside the bar top, white
            label(s, f"{sid}_v{i}", x - 4, ybot - h + 2, cw + 8, 14, lab, size=9, bold=True,
                  col="LIGHT1" if c < 2.48 else "DARK1", align="CENTER")
        else:          # above the bar; the 4k label is nudged left of the break-even line
            label(s, f"{sid}_v{i}", x - 8 - (10 if i == 3 else 0), ybot - h - 16, cw + 16, 14, lab, size=9, bold=True,
                  align="CENTER", valign="BOTTOM")
        label(s, f"{sid}_x{i}", x - 6, ybot + 1, cw + 12, 14, f"{v}k", size=9, col="ACCENT3", align="CENTER")
    yt = ybot - 2.48 * k
    s.line(f"{sid}_toll", 66, yt, 420, yt, color_="ACCENT2", weight=1.75, dash="DASH")
    label(s, f"{sid}_tl", 290, yt - 30, 132, 28, "Contract $2.48/kg", size=10, bold=True, col="ACCENT2", align="END", valign="BOTTOM")
    # markers: base plan 3,637 t/yr and break-even 4,239 t/yr (between category columns)
    def xv(t):
        return x0 + cw / 2 + (t / 1000 - 1) * pitch if t <= 6000 else x0 + cw / 2 + 6 * pitch
    for oid, tv, txt, col in ((f"{sid}_mb", 3383, "Base plan\n3,383 t", "DARK2"), (f"{sid}_me", 4239, "Break-even\n4,239 t", "ACCENT2")):
        xx = xv(tv)
        s.line(oid, xx, 140, xx, 226, color_=col, weight=1, dash="DOT")   # stops above the 4k bar
    label(s, f"{sid}_mbl", xv(3383) - 72, 134, 70, 28, "Base plan\n3,383 t/yr", size=9, col="DARK2", align="END")
    label(s, f"{sid}_mel", xv(4239) + 2, 134, 76, 28, "Break-even\n4,239 t/yr", size=9, col="ACCENT2")
    label(s, f"{sid}_xl", 66, ybot + 15, 354, 16, "Al tube, kt/yr (in-house at 1k t/yr is $8.03/kg, off scale)", size=9, col="ACCENT3", align="CENTER")
    notes = [("Contract (toll) extrusion: ", "CRU conversion fee $0.90–0.95/lb (2025) plus ~$0.20/lb 2026 billet upcharge; 6061 adds $0.30/kg either way."),
             ("In-house line (assumed): ", "$18M for 8 kt/yr net (anchors $12–30M), 8 crew × 3 shifts, 85% recovery."),
             ("Tonnage: ", "near-term 389 t/yr, base 3,383, high 8,558 (in-house then saves only $0.14M/yr: $2.46 vs $2.48/kg)."),
             ("So: ", "a second-order lever (≤ 5% of ice-bank unit cost). Own dies and profiles, dual-source, revisit above ~5 kt/yr.")]
    y = 108
    for i, (a, b) in enumerate(notes):
        hh = 58 if i < 3 else 62
        s.text(f"{sid}_n{i}", 444, y, 240, hh, [(a, {"bold": True}), (b, {})], size=10)
        check_box(f"{sid}_n{i}", a + b, 10, 240, hh)
        y += hh + 2
    reqs += s.reqs
    return reqs


# ------------------------------------------------------------------ slide 5: NH3 vs CO2
def slide5():
    sid, reqs, s = new_slide(
        5, "AMMONIA VS CO₂ (TRADE 4)",
        "NH₃ in all five: CO₂ thickens walls or cannot condense; glacier is the open case",
        "factory_tea/outputs/trade4_fluids.csv (6061 walls); src: fluids.py, trades.py. Peng–Robinson: vapor pressure within 1.5% of NIST, "
        "liquid density ~10–15% low, so fills read low. Deep dive 1/10 shows each app model's charge (ice bank 0.3 kg, liquid only); "
        "wells ~770 kg. In-space at 80 °C (space_tea: 85 °C, 4.6 MPa); 1.25 mm minimum wall in both. OSHA 1910.119; EPA 40 CFR 68.")
    cols = [84, 176, 200, 188]
    cells = [["Product", "NH₃: pressure · Al wall · fill", "CO₂: pressure · Al wall · fill", "Verdict"],
             ["Cold storage", "2.6 MPa · 1.9 mm · 0.56 kg", "6.6 MPa · 4.55 mm · 6.9 kg", "NH₃; CO₂ is the permit fallback"],
             ["Wells", "7.6 MPa · L80 6.0 mm · ~770 kg", "Cannot condense above 31 °C", "NH₃ only (tops run 25–50 °C)"],
             ["Permafrost", "2.0 MPa · 3.0 mm · 0.58 kg", "5.0 MPa · 3.5 mm · 6.7 kg", "NH₃; CO₂ as customer option"],
             ["Glacier", "1.2 MPa · 3.5 mm · 40 kg", "7.2 MPa · 5.0 mm · 392 kg", "NH₃ base; CO₂ inert in the ice"],
             ["In-space", "4.2 MPa · 1.25 mm · 0.07 kg", "Supercritical in the radiator", "NH₃ only (flight heritage)"]]
    ltable(s, f"{sid}_tab", 36, 108, cols, [27] * 6, cells, fills={(1, 3, 5, 1): "ACCENT4"})
    tcard(s, f"{sid}_c1", 36, 280, 318, 72, "OSHA/EPA ammonia rules: 10,000 lb (4.5 t) per process",
          "Ice-bank site: 6.4 t as costed (liquid only), ~12.1 t with vapor (0.56 kg × 21,518 units). "
          "Over the line either way if sealed units count as one process. Wells: ~770 kg each.", size=10)
    tcard(s, f"{sid}_c2", 366, 280, 318, 72, "Lever, not a recommendation",
          "Sealed at minimum fill, an ice-bank unit sees only 1.5 MPa, not 2.6 MPa, at 60 °C: the 6061 wall drops from 1.9 mm to the 1.5 mm floor. "
          "Codes may demand relief or charge controls.", size=10)
    reqs += s.reqs
    return reqs


# ------------------------------------------------------------------ slide 6: factory vs field, field welding
def slide6():
    sid, reqs, s = new_slide(
        6, "FACTORY VS FIELD (TRADES 5–6)",
        "Field joining, not the factory, limits the glacier: 83 orbital friction-stir welds per unit",
        "factory_tea/outputs/trade5_factory_field.csv, trade6_field_welding.csv, trade6_field_joints.csv; src/factory_tea/welding.py. "
        "Sci. Rep. 2023 (orbital friction stir, steel pipe); Materials 2021 (friction stir, 6061-T6); TWI 2005 (laser-hybrid girth welds); "
        "AWS Welding Journal Apr 2025 (in-space laser). Times and costs: assumptions anchored to geowell_tea (25 min/joint). TIG = tungsten inert gas.")
    cols = [112, 96, 104, 106]
    cells = [["Orbital process", "TIG (wells now)", "Friction stir (glacier)", "Laser (wells NOAK)"],
             ["6061 joint", "55–60% of tube", "70–80% of tube", "60–65% of tube"],
             ["Carbon steel", "~100%, multi-pass", "Not field-ready", "~100%, one pass"],
             ["Joint gap", "~1 mm OK", "Flush + mandrel", "Tight: <0.2 mm"],
             ["Cost per station", "$80–150k", "$0.6–1.5M", "$0.8–2M"],
             ["On orbit", "No (needs gas)", "Impractical", "Yes (reduced-g)"],
             ["Minutes, well", "25", "–", "12"],
             ["Minutes, glacier", "14", "12", "11"]]
    ltable(s, f"{sid}_tab", 36, 108, cols, [36] + [27] * 7, cells, fills={(1, 2, 7, 1): "ACCENT4"})
    tcard(s, f"{sid}_c1", 462, 108, 222, 96, "Glacier program",
          "19,000 units × 83 joints = 1.58M friction-stir welds. ~19.9 station-hours per unit incl. lowering = ~210 station-seasons, "
          "i.e. ~22 stations for 10 seasons.", size=10, fill="ACCENT5")
    tcard(s, f"{sid}_c2", 462, 210, 222, 70, "Friction stir sets the glacier wall",
          "Heat-affected-zone yield 152 vs 103 MPa for fusion welds: 6061 wall 3.5 mm vs 5.3 mm under 9 MPa of ice.", size=10)
    tcard(s, f"{sid}_c3", 462, 286, 222, 66, "Factory vs field",
          "Ice bank, space: all factory. Wells: 249 welds, gas test, charge on site. Permafrost: 0–2 joints.", size=10)
    reqs += s.reqs
    return reqs


# ------------------------------------------------------------------ slide 7: technique per process step
def slide7():
    sid, reqs, s = new_slide(
        7, "TECHNIQUE PER STEP (TRADE 6)",
        "Every step is mature heat-exchanger practice; at base volume no station runs full",
        "factory_tea/outputs/trade6_techniques.csv; src: products.py (steps), factory.py (stations, job shops). Station data are "
        "assumptions from HVAC-coil, heat-exchanger, well-pipe and heat-pipe analogs (MODEL_LIMITATIONS.md).")
    cols = [96, 200, 100, 162, 90]
    cells = [["Step", "Chosen technique", "Instead of", "Why", "Ice bank"],
             ["Tube", "Porthole-die extrusion (contract, bought)", "Drawn seamless", "Cheapest; grooves in one pass; seam welds need a code check", "bought in"],
             ["Cut, end prep", "Cold saw + CNC cap seat or weld bevel", "Laser or plasma", "Bevels hold orbital-weld fit-up", "0.8 min · $0.3M"],
             ["Clean, dry", "Alkaline, deoxidize, deionized rinse, dry", "Solvent degrease", "Residue becomes trapped gas", "0.6 min · $1.5M"],
             ["End caps", "Rotary friction weld, ~45 s", "TIG cap weld", "Solid state, no porosity", "1.5 min · $0.9M"],
             ["Fins", "Tension-wound Al fin strip", "Extruded fin tube", "Fast, cheap (space: laser seam)", "2.5 min · $0.7M"],
             ["Leak test", "Hard-vacuum helium (flight 1e-9 mbar·L/s)", "Bubble, sniffer", "Fastest, most sensitive", "1.5 min · $1.4M"],
             ["Charge, seal", "Vacuum bake, weighed NH₃, pinch-off", "Volumetric fill", "Charge sets duty and pressure", "2.0 min · $1.8M"],
             ["Trapped-gas test", "Hot bath + infrared camera, every unit", "Sampling", "Finds trapped gas and dry-out", "0.8 min · $0.6M"]]
    ltable(s, f"{sid}_tab", 36, 108, cols, [24] * 9, cells, size=9, header_size=9, fills={(1, 1, 8, 1): "ACCENT4"})
    s.text(f"{sid}_band", 36, 344, 648, 16,
           [("Ice-bank line: ", {"bold": True}),
            ("10.5 machine-minutes and 96% yield per unit; stations run 14–60% busy at 64,554/yr, so job shops do 7 of 8 steps.", {})],
           size=9.5)
    reqs += s.reqs
    return reqs


# ------------------------------------------------------------------ slide 8: cost build-up
def slide8():
    sid, reqs, s = new_slide(
        8, "FACTORY COST BUILD-UP",
        "Bought tube and strip set the index; 2.5× is conservative for pooled aluminum lines",
        "factory_tea/outputs/index_summary.csv, index_breakdown.csv, pooling.csv, results.json; src/factory_tea/factory.py "
        "(FOAK_MODS, FOAK_NRE, job-shop rule). Base volumes, job shops allowed; pooled permafrost split re-derived with "
        "factory_tea.factory.scenario. FOAK is a stylized pilot line, not a learning-curve fit.")
    label(s, f"{sid}_ct", 36, 104, 410, 18, "NOAK factory cost in multiples of raw material", size=11, bold=True)
    leg = [("DARK2", "Raw metal = 1.0"), ("ACCENT1", "Bought tube and strip"), ("#9AA5B1", "Factory: stations, labor, scrap, overhead")]
    lx = [36, 130, 248]
    for i, (c, txt) in enumerate(leg):
        rect(s, f"{sid}_lg{i}", lx[i], 128, 10, 10, c)
        label(s, f"{sid}_lt{i}", lx[i] + 12, 124, 200 if i == 2 else 104, 18, txt, size=9, col="ACCENT3")
    rows = [("Cold storage", 1.0, 0.493, 0.281, "1.77×"), ("Wells (steel)", 1.0, 0.915, 0.144, "2.06×"),
            ("Permafrost alone", 1.0, 0.516, 1.440, "2.96×"), ("Permafrost pooled", 1.0, 0.516, 0.568, "2.08×"),
            ("Glacier", 1.0, 0.524, 0.094, "1.62×")]
    x0, k = 146, 96.0
    for r, (name, a, b, c, v) in enumerate(rows):
        y = 150 + 32 * r
        label(s, f"{sid}_rl{r}", 30, y - 2, 112, 26, name, size=10, align="END")
        xx = x0
        for j, (val, col) in enumerate(((a, "DARK2"), (b, "ACCENT1"), (c, "#9AA5B1"))):
            rect(s, f"{sid}_s{r}{j}", xx, y + 1, val * k, 20, col)
            xx += val * k
        label(s, f"{sid}_rv{r}", xx + 2, y - 2, 44, 26, v, size=10, bold=True)
    xr = x0 + 2.5 * k
    s.line(f"{sid}_ref", xr, 142, xr, 304, color_="ACCENT2", weight=1.25, dash="DASH")
    label(s, f"{sid}_refl", xr - 75, 304, 150, 14, "2.5× assumed in cost models", size=9, col="ACCENT2", align="CENTER")
    s.text(f"{sid}_take", 36, 318, 424, 36,
           [("Bought tube and strip add 0.49–0.52× to Al products ", {"bold": True}), ("($2.78/kg incl. 6061 premium, on $5.3/kg metal); "
             "well pipe adds 0.92×. Our factory adds 0.09–0.28× at scale (pooled permafrost 0.57×).", {})], size=9)
    tcard(s, f"{sid}_c1", 470, 104, 214, 66, "Price level = cost × 1.25",
          "Ice bank 2.22×, wells 2.57×, glacier 2.02×; permafrost 2.60× pooled (its cost model adds 25% on top of 2.5×).", size=10)
    tcard(s, f"{sid}_c2", 470, 176, 214, 94, "First of a kind (pilot line)",
          "Cycle ×3, crew ×3, scrap cubed, capital ×0.4, plus one-time engineering: ice bank 4.1×, wells 4.7×, glacier 6.6×, permafrost 19× (100/yr alone).",
          size=10, fill="ACCENT5")
    tcard(s, f"{sid}_c3", 470, 276, 214, 78, "In-space: $370 per tube",
          "Raw $19; consumables $138 (coating $96); capital $119; labor $41. Flight premium $169 over $201 industrial.", size=10)
    reqs += s.reqs
    return reqs


# ------------------------------------------------------------------ slide 9: assumptions register + sensitivity
def slide9():
    sid, reqs, s = new_slide(
        9, "ASSUMPTIONS AND SENSITIVITY",
        "Metal price swings ice-bank cost −26%/+11%; no other input moves it more than 6%",
        "factory_tea/src/factory_tea/prices.py, factory.py, extrusion.py, scenarios.py; outputs/sensitivity.csv (index swings). "
        "$/unit swings re-derived with factory_tea.factory.evaluate at the same low/high values. S&P Global (Midwest premium), "
        "CRU (2025), GMK Center (well pipe), BLS (labor). The +$0.30/kg 6061 extrusion premium (slower press speed) is fixed, not swept.")
    cols = [110, 72, 92, 128]
    cells = [["Input (all NOAK)", "Base", "Low / high", "Source"],
             ["Aluminum price", "$5.3/kg", "$2.85 / $6.36", "LME + Midwest premium"],
             ["Extrusion fee", "$0.93/lb", "$0.65 / $1.20", "CRU (2025)"],
             ["Fin-strip adder", "$1.10/lb", "$0.70 / $1.60", "Assumption"],
             ["Steel coil, pipe", "$1.52, $3.03", "Pipe $2.2 / $4.0", "geowell, GMK Center"],
             ["Station cost", "analogs", "×0.5 / ×2", "Assumption"],
             ["Labor; overhead", "$48/h; 5%", "$35–65; 2–10%", "BLS 2026; assumed"],
             ["Crew per line", "$0.9M/yr", "~half if shared", "Assumption"],
             ["Flight checks", "$169/tube", "$100 / $600", "Bottom-up estimate"]]
    ltable(s, f"{sid}_tab", 36, 108, cols, [24] * 9, cells, size=9, header_size=9)
    # tornado (ice bank, $/unit)
    label(s, f"{sid}_tt", 450, 104, 234, 30, "Ice-bank unit cost, $ (base $262)\nat each input's low / high value", size=10, bold=True)
    torn = [("Al price", 193.71, 292.19), ("Fin strip", 251.05, 276.70), ("Extrusion fee", 251.84, 273.05),
            ("Station cost", 256.00, 275.35), ("No job shops", 262.45, 273.72), ("Volume", 257.88, 269.46)]
    base, lo_v, sc, xb0 = 262.45, 186.0, 1.07, 528
    xbase = xb0 + (base - lo_v) * sc
    for i, (nm, a, b) in enumerate(torn):
        y = 142 + 24 * i
        label(s, f"{sid}_tl{i}", 444, y - 2, 80, 20, nm, size=9, align="END")
        lo, hi = min(a, b), max(a, b)
        if lo < base - 0.5:
            rect(s, f"{sid}_ta{i}", xb0 + (lo - lo_v) * sc, y + 2, (base - lo) * sc, 14, "ACCENT1")
        if hi > base + 0.5:
            rect(s, f"{sid}_tb{i}", xbase, y + 2, (hi - base) * sc, 14, "ACCENT2")
        if i == 0:   # low label inside the teal bar
            label(s, f"{sid}_tv{i}a", xb0 + (lo - lo_v) * sc, y - 2, 40, 20, f"${lo:.0f}", size=9, bold=True, col="LIGHT1")
        label(s, f"{sid}_tv{i}b", xbase + (hi - base) * sc + 1, y - 2, 36, 20, f"${hi:.0f}", size=9)
    s.line(f"{sid}_tbase", xbase, 138, xbase, 284, color_="DARK1", weight=0.75)
    s.text(f"{sid}_tn", 446, 290, 238, 62,
           [("Also: ", {"bold": True}), ("labor $261–265, overhead $259–268, uptime no change. ", {}),
            ("Glacier: ", {"bold": True}), ("Al price $14.0k–22.0k vs $19.5k; pilot volume (20/yr) $26.0k. ", {}),
            ("Space: ", {"bold": True}), ("station cost $315–480 per tube.", {})], size=9)
    reqs += s.reqs
    return reqs


# ------------------------------------------------------------------ slide 10: bridges and trust
def slide10():
    sid, reqs, s = new_slide(
        10, "INTO THE APP COST MODELS, AND TRUST",
        "Factory numbers move each app's cost by single digits, except glacier (−26%)",
        "factory_tea/src/factory_tea/app_bridges.py, scenarios.py; outputs/scenario_headlines.csv; MODEL_LIMITATIONS.md. Today = each app model "
        "at 2.5× on its own walls (6063 for ice bank, permafrost, glacier). One all-6061 line gives the same aluminum-product costs (±0.5%), "
        "so one vs two lines differs only in wells. Price level, base volumes; in-space 1 MW, high spin, $500/kg.")
    cols = [80, 222, 150, 196]
    cells = [["App", "What changes in the app model", "Two lines vs today", "Caveat"],
             ["Cold storage", "2.25× on 6061 at 1.9 mm; re-optimized", "$159 vs $170/MWh (−6%)", "Ice-bank model adds no margin"],
             ["Wells", "2.95× on string, internals, guide only", "$110 vs $107/MWh (+3%)", "One Al line: threaded string, $130/MWh"],
             ["Permafrost", "2.12× cost incl. coating, +25% margin (2.65×)", "$10.8k vs $11.0k (−3%)", "Case A; deck's $9.7k not reproduced"],
             ["Glacier", "2.05× + 83 joints × $150 + $10/kg freight", "$60.5k vs $81.6k (−26%)", "Excludes drilling, crew, camp: a floor"],
             ["In-space", "+$6 per tube (line-crew allocation)", "$4,159 vs $4,154/kW", "In-space model not re-run"]]
    ltable(s, f"{sid}_tab", 36, 106, cols, [24] * 6, cells, size=9, header_size=9)
    w, gap, y0, hh = 210, 9, 268, 86
    tcard(s, f"{sid}_c1", 36, y0, w, hh, "Solid: physics and prices",
          "Walls (ASME piping code, well collapse), NH₃/CO₂ vapor pressure (within 1.5% of NIST; liquid density ~15% low), metal and extrusion prices.", size=9.5,
          fill="ACCENT4")
    tcard(s, f"{sid}_c2", 36 + w + gap, y0, w, hh, "Soft: no vendor quotes",
          "Station costs, cycles, yields, job shops, one-time engineering, fin-strip adder, $0.9M/yr crews. NOAK index moves ±0.1; FOAK and space far more.",
          size=9.5)
    tcard(s, f"{sid}_c3", 36 + 2 * (w + gap), y0, w + 2, hh, "Would change the answer",
          "Ice shear (not modeled); an OSHA/EPA ruling on ice-bank NH₃; job shops refusing 12 m NH₃-clean parts; Al wells via gas annulus.",
          size=9.5, fill="ACCENT5")
    reqs += s.reqs
    return reqs


def foot_of(fn, n):
    return [r for r in fn() if "insertText" in r and r["insertText"]["objectId"] == f"mfd{n:02d}_foot"][0]["insertText"]["text"]


def title_of(fn, n):
    return [r for r in fn() if "insertText" in r and r["insertText"]["objectId"] == f"mfd{n:02d}_title"][0]["insertText"]["text"]


def fix_f():
    """Fact-check rows 8, 20-30 (review/factcheck.md)."""
    out = redo_cells(slide3, "mfd03_tab", {(1, 2), (1, 4)}) + redo_objects(slide3, ["mfd03_band"]) + replace_text("mfd03_foot", foot_of(slide3, 3))
    out += redo_objects(slide4, ["mfd04_n3"])
    out += redo_objects(slide5, ["mfd05_c2"]) + replace_text("mfd05_foot", foot_of(slide5, 5))
    out += redo_cells(slide6, "mfd06_tab", {(5, 3)})
    out += redo_cells(slide7, "mfd07_tab", {(1, 3)}) + redo_objects(slide7, ["mfd07_band"]) + replace_text("mfd07_foot", foot_of(slide7, 7))
    out += replace_text("mfd08_title", title_of(slide8, 8)) + redo_objects(slide8, ["mfd08_take"])
    out += redo_cells(slide10, "mfd10_tab", {(3, 1)}) + redo_objects(slide10, ["mfd10_c1"])
    return out


def fix_e():
    return redo_objects(slide5, ["mfd05_c2"]) + redo_objects(slide9, ["mfd09_tt"])


def fix_d():
    out = redo_objects(slide5, ["mfd05_c2"])
    out += redo_objects(slide4, ["mfd04_v3", "mfd04_mb", "mfd04_me"])
    return out


def fix_c():
    out = redo_objects(slide5, ["mfd05_c2"]) + redo_objects(slide6, ["mfd06_c3"])
    out += redo_objects(slide4, [f"mfd04_v{i}" for i in (3, 4, 5, 6)])
    out += redo_cells(slide1, "mfd01_tab", {(0, 3)}) + redo_cells(slide5, "mfd05_tab", {(0, 1), (0, 2)})
    for n, fn in ((1, slide1), (5, slide5)):
        foot = [r for r in fn() if "insertText" in r and r["insertText"]["objectId"] == f"mfd0{n}_foot"][0]["insertText"]["text"]
        out += replace_text(f"mfd0{n}_foot", foot)
    return out


def text_of(fn, oid):
    return [r for r in fn() if "insertText" in r and r["insertText"]["objectId"] == oid and "cellLocation" not in r["insertText"]][0]["insertText"]["text"]


def fix_g():
    """Two factory alloys (6061-T6 + L80), factory_tea @ 8ea460d."""
    out = []
    out += redo_cells(slide1, "mfd01_tab", {(1, 2), (1, 5), (1, 6), (3, 2), (3, 6), (4, 6), (5, 2), (5, 6)}) + redo_objects(slide1, ["mfd01_note"])
    out += redo_cells(slide2, "mfd02_tab", {(1, 1), (1, 2)}) + redo_objects(slide2, ["mfd02_band"]) + replace_text("mfd02_foot", foot_of(slide2, 2))
    out += replace_text("mfd03_kicker", text_of(slide3, "mfd03_kicker")) + replace_text("mfd03_title", title_of(slide3, 3))
    out += replace_text("mfd03_foot", foot_of(slide3, 3))
    out += [r for r in fix_alloy3() if not any(isinstance(v, dict) and v.get("objectId") in ("mfd03_kicker", "mfd03_title", "mfd03_foot")
                                                for v in r.values())]
    out += redo_objects(slide4, ["mfd04_n0", "mfd04_n2", "mfd04_mb", "mfd04_mbl"])
    out += redo_cells(slide5, "mfd05_tab", {(1, 1), (1, 2), (3, 2)}) + redo_objects(slide5, ["mfd05_c1", "mfd05_c2"]) + replace_text("mfd05_foot", foot_of(slide5, 5))
    out += redo_cells(slide6, "mfd06_tab", {(1, 0)})
    out += redo_cells(slide7, "mfd07_tab", {(5, 1)})
    ids8 = [f"mfd08_s{r}{j}" for r in range(5) for j in range(3)] + [f"mfd08_rv{r}" for r in range(5)] + ["mfd08_take", "mfd08_c1", "mfd08_c2", "mfd08_c3"]
    out += redo_objects(slide8, ids8)
    ids9 = ["mfd09_tt"] + [f"mfd09_tl{i}" for i in range(6)] + [f"mfd09_ta{i}" for i in (0, 1, 2, 3, 5)] + [f"mfd09_tb{i}" for i in range(6)] \
        + ["mfd09_tv0a"] + [f"mfd09_tv{i}b" for i in range(6)] + ["mfd09_tbase", "mfd09_tn"]
    out += replace_text("mfd09_title", title_of(slide9, 9)) + replace_text("mfd09_foot", foot_of(slide9, 9)) + redo_objects(slide9, ids9)
    out += redo_cells(slide10, "mfd10_tab", {(2, 3)}) + replace_text("mfd10_foot", foot_of(slide10, 10))
    return out


def fix_h():
    """Render-check fixes after fix_g: 3/10 wells cell order (6061 first) and NBSPs. 6/10 c2 was briefly set to 5.1 mm and
    restored to 5.3 mm (D2: mechanics.wall_for_collapse re-derived at 8ea460d still gives 5.3 mm)."""
    return redo_cells(slide3, "mfd03_tab", {(1, 3), (2, 3)}) + redo_objects(slide6, ["mfd06_c2"])


def fix_i():
    """Plain-language pass (PLAIN_LANGUAGE.md, 28 Nov) and '1 MW' load label; factory_tea @ 1ebbfe0 (1 MW numbers unchanged)."""
    out = []
    rt = lambda oid, fn, n: replace_text(oid, foot_of(fn, n)) if oid.endswith("_foot") else (
        replace_text(oid, title_of(fn, n)) if oid.endswith("_title") else replace_text(oid, text_of(fn, oid)))
    out += rt("mfd01_foot", slide1, 1) + redo_objects(slide1, ["mfd01_c1", "mfd01_c2", "mfd01_c3"])
    out += redo_cells(slide2, "mfd02_tab", {(2, 2), (4, 1), (5, 2), (6, 0), (6, 1)})
    out += rt("mfd03_foot", slide3, 3) + redo_cells(slide3, "mfd03_tab", {(2, 2), (2, 3), (4, 2)})
    out += rt("mfd04_title", slide4, 4) + rt("mfd04_foot", slide4, 4) + redo_objects(slide4, ["mfd04_tl", "mfd04_n0"])
    out += rt("mfd05_foot", slide5, 5) + redo_cells(slide5, "mfd05_tab", {(0, 0), (0, 1), (0, 2), (5, 2)}) + redo_objects(slide5, ["mfd05_c1"])
    out += rt("mfd06_title", slide6, 6) + rt("mfd06_foot", slide6, 6)
    out += redo_cells(slide6, "mfd06_tab", {(0, 3), (1, 1), (1, 2), (1, 3), (3, 0), (3, 1), (3, 3), (4, 0)}) + redo_objects(slide6, ["mfd06_c1", "mfd06_c2"])
    out += rt("mfd07_foot", slide7, 7) + redo_cells(slide7, "mfd07_tab", {(1, 1), (3, 1), (3, 3), (6, 1), (8, 0), (8, 1), (8, 3)}) + redo_objects(slide7, ["mfd07_band"])
    out += rt("mfd08_title", slide8, 8) + rt("mfd08_foot", slide8, 8)
    out += redo_objects(slide8, ["mfd08_ct", "mfd08_lg1", "mfd08_lg2", "mfd08_lt1", "mfd08_lt2", "mfd08_refl", "mfd08_take", "mfd08_c1", "mfd08_c2"])
    out += rt("mfd09_foot", slide9, 9) + redo_cells(slide9, "mfd09_tab", {(0, 0), (2, 0), (4, 0), (4, 2), (5, 0), (8, 0)})
    out += redo_objects(slide9, ["mfd09_tl2", "mfd09_tl3", "mfd09_tn"])
    out += rt("mfd10_kicker", slide10, 10) + rt("mfd10_title", slide10, 10) + rt("mfd10_foot", slide10, 10)
    out += redo_cells(slide10, "mfd10_tab", {(0, 1), (1, 3), (4, 3), (5, 3)}) + redo_objects(slide10, ["mfd10_c1", "mfd10_c2", "mfd10_c3"])
    return out


def fix_j():
    """Render-check fixes after fix_i (applied twice, second time with shorter text): 8/10 take box back to 2 lines; NBSPs on 5/10 footnote and card, 10/10 card 3."""
    return (redo_objects(slide8, ["mfd08_take"]) + replace_text("mfd05_foot", foot_of(slide5, 5))
            + redo_objects(slide5, ["mfd05_c1"]) + redo_objects(slide10, ["mfd10_c3"]))


def fix_k():
    """Mallory: keep NOAK and FOAK. Restores them where fix_i replaced them (1/10 c3, 6/10 header, 8/10 chart title and
    footnote, 9/10 header, 10/10 c2). '8/10 First of a kind (pilot line)' was original wording and stays."""
    return (redo_objects(slide1, ["mfd01_c3"]) + redo_cells(slide6, "mfd06_tab", {(0, 3)})
            + redo_objects(slide8, ["mfd08_ct"]) + replace_text("mfd08_foot", foot_of(slide8, 8))
            + redo_cells(slide9, "mfd09_tab", {(0, 0)}) + redo_objects(slide10, ["mfd10_c2"]))


SLIDES = {112: fix_k, 111: fix_j, 110: fix_i, 109: fix_h, 108: fix_g, 107: fix_f, 106: fix_e, 105: fix_d, 104: fix_c, 7: slide7, 8: slide8, 9: slide9, 10: slide10, 103: fix_b, 1: slide1, 101: fix1, 2: slide2, 3: slide3, 102: fix_a, 4: slide4, 5: slide5, 6: slide6}

if __name__ == "__main__":
    for n in map(int, sys.argv[1:]):
        emit(n, SLIDES[n]())
    for w in WARN:
        print("WARN", w)
