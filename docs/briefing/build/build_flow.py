"""Manufacturing deep dive: example flows, factory-sealed vs field-welded (28 Nov 2026). Writes flow_*.json batches."""
import json
E = 12700
P = "flw"
GRAY, STEEL = "#A9B4BD", "#6E7B86"
reqs, shapes = [], []

def col(c):
    if c.startswith("#"):
        return {"rgbColor": {"red": int(c[1:3], 16) / 255, "green": int(c[3:5], 16) / 255, "blue": int(c[5:7], 16) / 255}}
    return {"themeColor": c}

def shp(oid, kind, x, y, w, h, fill, line=None):
    shapes.append({"createShape": {"objectId": oid, "shapeType": kind, "elementProperties": {"pageObjectId": f"{P}_slide",
        "size": {"width": {"magnitude": round(w * E), "unit": "EMU"}, "height": {"magnitude": round(h * E), "unit": "EMU"}},
        "transform": {"scaleX": 1, "scaleY": 1, "translateX": round(x * E), "translateY": round(y * E), "unit": "EMU"}}}})
    props = {"shapeBackgroundFill": {"solidFill": {"color": col(fill)}}, "outline": {"propertyState": "NOT_RENDERED"}}
    shapes.append({"updateShapeProperties": {"objectId": oid, "shapeProperties": props, "fields": "shapeBackgroundFill.solidFill.color,outline.propertyState"}})

def txt(oid, parts, size, align="START", valign=None):
    full = "".join(t for t, _ in parts)
    reqs.append({"insertText": {"objectId": oid, "text": full, "insertionIndex": 0}})
    reqs.append({"updateTextStyle": {"objectId": oid, "textRange": {"type": "ALL"}, "style": {"fontSize": {"magnitude": size, "unit": "PT"}, "bold": False,
                 "foregroundColor": {"opaqueColor": {"themeColor": "DARK1"}}}, "fields": "fontSize,bold,foregroundColor"}})
    i = 0
    for t, st in parts:
        n = len(t.encode("utf-16-le")) // 2
        if st:
            s, f = {}, []
            if "b" in st: s["bold"] = True; f.append("bold")
            if "s" in st: s["fontSize"] = {"magnitude": st["s"], "unit": "PT"}; f.append("fontSize")
            if "c" in st: s["foregroundColor"] = {"opaqueColor": col(st["c"])}; f.append("foregroundColor")
            reqs.append({"updateTextStyle": {"objectId": oid, "textRange": {"type": "FIXED_RANGE", "startIndex": i, "endIndex": i + n}, "style": s, "fields": ",".join(f)}})
        i += n
    reqs.append({"updateParagraphStyle": {"objectId": oid, "textRange": {"type": "ALL"}, "style": {"alignment": align, "lineSpacing": 92}, "fields": "alignment,lineSpacing"}})
    if valign:
        reqs.append({"updateShapeProperties": {"objectId": oid, "shapeProperties": {"contentAlignment": valign}, "fields": "contentAlignment"}})

def line(oid, x1, y1, x2, y2, c, w=1.0, dash="SOLID", arrow="NONE"):
    shapes.append({"createLine": {"objectId": oid, "category": "STRAIGHT", "elementProperties": {"pageObjectId": f"{P}_slide",
        "size": {"width": {"magnitude": round(max(abs(x2 - x1), 0.01) * E), "unit": "EMU"}, "height": {"magnitude": round(max(abs(y2 - y1), 0.01) * E), "unit": "EMU"}},
        "transform": {"scaleX": 1, "scaleY": 1, "translateX": round(min(x1, x2) * E), "translateY": round(min(y1, y2) * E), "unit": "EMU"}}}})
    shapes.append({"updateLineProperties": {"objectId": oid, "lineProperties": {"lineFill": {"solidFill": {"color": col(c)}}, "weight": {"magnitude": w, "unit": "PT"},
                   "dashStyle": dash, "endArrow": arrow}, "fields": "lineFill,weight,dashStyle,endArrow"}})

# ---- icon library: each draws inside a 62 x 30 box at (x, y)
def tube(o, x, y, dx, dy, w, h, c=GRAY): shp(o, "RECTANGLE", x + dx, y + dy, w, h, c)
ICONS = {}
def icon(name):
    def deco(f): ICONS[name] = f; return f
    return deco
@icon("extrude")
def _(o, x, y): shp(o + "a", "RECTANGLE", x + 4, y + 5, 14, 20, "DARK2"); tube(o + "b", x, y, 18, 12, 40, 6)
@icon("pipe")
def _(o, x, y): shp(o + "a", "RECTANGLE", x + 4, y + 5, 14, 20, "DARK2"); tube(o + "b", x, y, 18, 10, 20, 7); tube(o + "c", x, y, 38, 10, 20, 7, STEEL)
@icon("cut")
def _(o, x, y): tube(o + "a", x, y, 4, 13, 54, 6); shp(o + "b", "RECTANGLE", x + 34, y + 3, 2.5, 25, "ACCENT2"); shp(o + "c", "ELLIPSE", x + 28, y, 14, 9, "ACCENT2")
@icon("fins")
def _(o, x, y):
    tube(o + "a", x, y, 4, 13, 54, 6)
    for k in range(6): shp(f"{o}f{k}", "RECTANGLE", x + 9 + 8 * k, y + 5, 2, 22, "ACCENT1")
@icon("caps")
def _(o, x, y): tube(o + "a", x, y, 12, 13, 36, 6); shp(o + "b", "RECTANGLE", x + 6, y + 10, 6, 12, "DARK2"); shp(o + "c", "RECTANGLE", x + 48, y + 10, 6, 12, "DARK2"); shp(o + "d", "STAR_8", x + 47, y, 11, 10, "ACCENT2")
@icon("leak")
def _(o, x, y): tube(o + "a", x, y, 4, 17, 36, 6); shp(o + "b", "ELLIPSE", x + 38, y + 3, 20, 20, "ACCENT1")
@icon("charge")
def _(o, x, y): shp(o + "a", "CAN", x + 6, y + 1, 14, 28, "ACCENT2"); shp(o + "b", "RECTANGLE", x + 20, y + 14, 10, 2, "DARK2"); tube(o + "c", x, y, 30, 11, 28, 8)
@icon("box")
def _(o, x, y):
    shp(o + "a", "RECTANGLE", x + 4, y + 5, 54, 21, "ACCENT2")
    for k in range(6): shp(f"{o}r{k}", "RECTANGLE", x + 9 + 8.5 * k, y + 7, 1.5, 17, "LIGHT1")
@icon("install")
def _(o, x, y):
    shp(o + "a", "RECTANGLE", x + 2, y + 24, 58, 3, "DARK2"); shp(o + "d", "DOWN_ARROW", x + 3, y + 2, 9, 14, "ACCENT1")
    for k in range(4): tube(f"{o}t{k}", x, y, 18 + 10 * k, 4, 4, 26)
@icon("clean")
def _(o, x, y): tube(o + "a", x, y, 10, 15, 42, 6); shp(o + "b", "RECTANGLE", x + 6, y + 13, 4, 10, "ACCENT1"); shp(o + "c", "RECTANGLE", x + 52, y + 13, 4, 10, "ACCENT1"); shp(o + "d", "TEARDROP", x + 22, y + 1, 7, 8, "ACCENT1"); shp(o + "e", "TEARDROP", x + 34, y + 1, 7, 8, "ACCENT1")
@icon("drill")
def _(o, x, y): shp(o + "a", "TRIANGLE", x + 19, y, 24, 22, "DARK2"); shp(o + "b", "RECTANGLE", x + 2, y + 22, 58, 3, STEEL); shp(o + "c", "RECTANGLE", x + 30, y + 25, 2.5, 5, "ACCENT2")
@icon("weld")
def _(o, x, y): tube(o + "a", x, y, 27, 0, 8, 12); tube(o + "b", x, y, 27, 18, 8, 12); shp(o + "c", "RECTANGLE", x + 22, y + 12, 18, 6, "DARK2"); shp(o + "d", "STAR_8", x + 41, y + 7, 12, 11, "ACCENT2")
@icon("test")
def _(o, x, y): tube(o + "a", x, y, 24, 0, 7, 30); shp(o + "b", "ELLIPSE", x + 36, y + 5, 18, 18, "ACCENT1"); shp(o + "c", "RECTANGLE", x + 31, y + 13, 5, 2, "DARK2")
@icon("fieldcharge")
def _(o, x, y): shp(o + "a", "CAN", x + 6, y + 1, 14, 28, "ACCENT2"); shp(o + "b", "RECTANGLE", x + 20, y + 14, 16, 2, "DARK2"); tube(o + "c", x, y, 40, 5, 6, 25); shp(o + "d", "RECTANGLE", x + 34, y, 18, 6, "ACCENT1")

LANES = [
    ("a", 104, "ACCENT6", [("FACTORY-SEALED  ", {"b": 1, "c": "ACCENT1", "s": 9}),
                           ("cold storage (ice pit), permafrost, in-space: units ≤ 12 m, sealed and charged in the factory, shipped ready to install", {"s": 8.5})],
     [("extrude", "1 Extrude", "6061 tube, bought from an extruder"), ("cut", "2 Cut, clean", "11.9 m lengths; wash, dry"),
      ("fins", "3 Fins", "wound strip (space: laser-welded fin)"), ("caps", "4 End caps", "rotary friction weld, ~45 s"),
      ("leak", "5 Leak test", "helium, hard vacuum"), ("charge", "6 Charge, seal", "weighed NH₃, pinch-off; hot-bath check"),
      ("box", "7 Ship", "40-ft container (space: clean crate)"), ("install", "8 Install", "into ice pit or ground; bolt to satellite")], 7, "FACTORY  |  SITE"),
    ("b", 222, "ACCENT5", [("FIELD-WELDED  ", {"b": 1, "c": "ACCENT2", "s": 9}),
                           ("geothermal wells (3 km string), glacier (1 km unit): too long to ship whole, so segments are joined where they go", {"s": 8.5})],
     [("pipe", "1 Tube or pipe", "6061 (glacier); bought L80 pipe (wells)"), ("cut", "2 Cut, prep ends", "12 m; weld bevel or flush ends"),
      ("clean", "3 Clean, cap", "wash, dry; temporary caps, N₂ purge"), ("box", "4 Ship", "40-ft container, open segments"),
      ("drill", "5 Drill", "well rig 3 km; hot-water drill 1 km ice"), ("weld", "6 Weld, lower", "wells: TIG→laser, 249; glacier: friction stir, 83"),
      ("test", "7 Test string", "inspect joints; pressure and leak test"), ("fieldcharge", "8 Charge, seal", "NH₃ on site; fit condenser head")], 4, "FACTORY  |  FIELD")]

for lk, y0, fill, head, steps, split, splitlab in LANES:
    bg = f"{P}_{lk}bg"
    shp(bg, "ROUND_RECTANGLE", 36, y0, 648, 112, fill)
    txt(bg, head, 8.5, valign="TOP")
    line(f"{P}_{lk}ar", 40, y0 + 64, 682, y0 + 64, "ACCENT3", 1.5, arrow="FILL_ARROW")
    for k, (ic, title, note) in enumerate(steps):
        x, y = 44 + 80 * k, y0 + 20
        cid = f"{P}_{lk}c{k}"
        shp(cid, "ROUND_RECTANGLE", x, y, 74, 88, "LIGHT1")
        txt(cid, [(title + "\n", {"b": 1, "s": 8.5}), (note, {"s": 7.5, "c": "#5F6B75"})], 7.5, valign="BOTTOM")
        ICONS[ic](f"{P}_{lk}i{k}", x + 6, y + 5)
    xs = 44 + 80 * split - 3
    line(f"{P}_{lk}sp", xs, y0 + 16, xs, y0 + 110, "ACCENT2", 1.25, dash="DASH")
    lab = f"{P}_{lk}sl"
    shapes.append({"createShape": {"objectId": lab, "shapeType": "TEXT_BOX", "elementProperties": {"pageObjectId": f"{P}_slide",
        "size": {"width": {"magnitude": 90 * E, "unit": "EMU"}, "height": {"magnitude": 12 * E, "unit": "EMU"}},
        "transform": {"scaleX": 1, "scaleY": 1, "translateX": round((xs - 45) * E), "translateY": round((y0 + 107) * E), "unit": "EMU"}}}})
    txt(lab, [(splitlab, {"b": 1, "c": "ACCENT2"})], 7, align="CENTER")

# bottom note
note = f"{P}_note"
shapes.append({"createShape": {"objectId": note, "shapeType": "TEXT_BOX", "elementProperties": {"pageObjectId": f"{P}_slide",
    "size": {"width": {"magnitude": 648 * E, "unit": "EMU"}, "height": {"magnitude": 22 * E, "unit": "EMU"}},
    "transform": {"scaleX": 1, "scaleY": 1, "translateX": 36 * E, "translateY": 336 * E, "unit": "EMU"}}}})
txt(note, [("Why the split: ", {"b": 1}), ("an 11.9 m sealed unit fits a 40-ft container (12.03 m inside), so it leaves the factory finished. "
           "Well strings and glacier units cannot, so their joints, test and ammonia charge move to the field.", {})], 9)

head = [{"duplicateObject": {"objectId": "mfd10_slide", "objectIds": {"mfd10_slide": f"{P}_slide", "mfd10_kicker": f"{P}_kicker", "mfd10_title": f"{P}_title",
         "mfd10_num": f"{P}_num", "mfd10_foot": f"{P}_foot", "mfd10_tab": f"{P}_x1", "mfd10_c1": f"{P}_x2", "mfd10_c2": f"{P}_x3", "mfd10_c3": f"{P}_x4"}}}]
head += [{"deleteObject": {"objectId": f"{P}_x{k}"}} for k in (1, 2, 3, 4)]
for oid, t, sz, c, b in [(f"{P}_kicker", "MANUFACTURING DEEP DIVE · EXAMPLE FLOWS: FACTORY-SEALED VS FIELD-WELDED", 11, "ACCENT1", True),
                         (f"{P}_title", "Three products ship sealed and ready to install; two are welded where they go", 26, "DARK1", True),
                         (f"{P}_foot", "Example design for illustration; icons are schematic, not to scale. Steps: factory_tea src/factory_tea/products.py and welding.py; "
                          "outputs/trade5_factory_field.csv, trade6_techniques.csv (deep dives 6–7 give times and costs). Permafrost units over 12 m take 0–2 field joints. "
                          "Field welding limited to orbital TIG, friction stir and laser.", 9, "ACCENT3", False)]:
    head += [{"deleteText": {"objectId": oid, "textRange": {"type": "ALL"}}}, {"insertText": {"objectId": oid, "text": t, "insertionIndex": 0}},
             {"updateTextStyle": {"objectId": oid, "textRange": {"type": "ALL"}, "style": {"fontSize": {"magnitude": sz, "unit": "PT"}, "bold": b,
              "foregroundColor": {"opaqueColor": {"themeColor": c}}}, "fields": "fontSize,bold,foregroundColor"}}]
# order: head, then shapes, then text styling
allr = head + shapes + reqs
half = len(head) + len(shapes) // 2
for i, part in enumerate([allr[:half], allr[half:len(head) + len(shapes)], allr[len(head) + len(shapes):]]):
    json.dump(part, open(f"/home/claude/slides/flow/flow_{i}.json", "w"), ensure_ascii=False, separators=(",", ":"))
    print(i, len(part), len(json.dumps(part, ensure_ascii=False, separators=(",", ":"))))
