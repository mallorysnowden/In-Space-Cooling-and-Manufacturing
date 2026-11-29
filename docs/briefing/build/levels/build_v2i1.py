"""V2 in-space slide 1 rebuilt on a copy of backup slide 27 (keeps the animated data-center GIF), slide 2 edits,
and bullet spacing. 28 Nov 2026 evening."""
import json, sys
sys.path.insert(0, "/home/claude/slides"); sys.path.insert(0, "/home/claude/slides/versions")
from sb import Slide, E
from compact import compact
SRC = "h6f1e9b929d0fcd23_1_437"; N = "v2n"
r = [{"duplicateObject": {"objectId": SRC, "objectIds": {
    SRC: f"{N}_slide", "h6f1e9b929d0fcd23_1_810": f"{N}_kicker", "h6f1e9b929d0fcd23_1_811": f"{N}_title",
    "h6f1e9b929d0fcd23_1_828": f"{N}_x1", "h6f1e9b929d0fcd23_1_829": f"{N}_x2", "h6f1e9b929d0fcd23_1_830": f"{N}_x3",
    "h6f1e9b929d0fcd23_1_831": f"{N}_x4", "h6f1e9b929d0fcd23_1_832": f"{N}_x5", "h6f1e9b929d0fcd23_1_834": f"{N}_num",
    "h6f1e9b929d0fcd23_1_951": f"{N}_gif"}}}]
r += [{"deleteObject": {"objectId": f"{N}_x{k}"}} for k in range(1, 6)]
rat = lambda a, b: {"replaceAllText": {"containsText": {"text": a, "matchCase": True}, "replaceText": b, "pageObjectIds": [f"{N}_slide"]}}
r += [rat("BONUS · IN-SPACE THERMAL MANAGEMENT", "IN-SPACE · CONCEPT AND THE ALTERNATIVES"),
      rat("Spin a space data center and thermosiphons work in orbit",
          "Spin the data center and sealed ammonia tubes become both its radiator and its spokes")]
# GIF: keep displayed aspect (scaleX/scaleY = 1.1054), 228 pt tall at left
sy = 228 * E / 22500; sx = sy * 188.8333 / 170.8256
r.append({"updatePageElementTransform": {"objectId": f"{N}_gif", "applyMode": "ABSOLUTE", "transform": {
    "scaleX": round(sx, 4), "scaleY": round(sy, 4), "shearX": 0, "shearY": 0, "translateX": 36 * E, "translateY": 104 * E, "unit": "EMU"}}})
s = Slide(f"{N}_slide")
s.text(f"{N}_cap", 36, 334, 202, 20, [("The spokes are the radiator: ~500–1,000 sealed tubes per MW", {})], size=8, color_="ACCENT3")
rows = [["", "Spun thermosiphon (this concept)", "Pumped ammonia loop (today's standard, ISS)", "Loop heat pipes"],
        ["Moves the liquid with", "spin, 2–5 rpm; no moving parts", "pumps and accumulators", "capillary wicks"],
        ["Sealed units per MW", "~500–1,000 tubes", "2 loops, 8 valved zones", "~350 loops"],
        ["One debris hit", "one tube vents (~0.1%); nothing to close", "valves must shut a zone (~12%)", "one loop lost (~0.3%); no valves"],
        ["Lost over 5 yr (P90)", "<1%", "~20%", "~2%"],
        ["Structural role", "tubes are the spokes, in tension", "hinged wings; flex hoses at joints", "hinged wings"],
        ["Installed, 1 MW, $500/kg", "~$4,000/kW", "~$5,000/kW", "~$7,000/kW"]]
s.table(f"{N}_tab", 250, 106, [88, 124, 118, 104], [30, 26, 26, 30, 24, 26, 26], rows, size=9, header_size=9,
        fills={(k, 1): "ACCENT4" for k in range(1, 7)})
s.text(f"{N}_band", 250, 302, 434, 54, [("Dual purpose: ", {"bold": True}),
        ("the tubes already run hub to rim in tension, so they can be the spokes. The model credits only lighter, spin-stiffened "
         "panels (~0.75 kg/kW); a spoke truss the vehicle no longer needs would be extra.\n", {}),
        ("Fails quietly: ", {"bold": True}),
        ("each tube is sealed, so a micrometeoroid hole vents ~0.1 kg of ammonia and the rest keep working. No valves, leak sensors or isolation logic.", {})],
       size=9, fill="ACCENT4", kind="ROUND_RECTANGLE", valign="MIDDLE")
s.reqs.append({"updateParagraphStyle": {"objectId": f"{N}_band", "textRange": {"type": "ALL"}, "style": {"spaceAbove": {"magnitude": 3, "unit": "PT"}, "lineSpacing": 105}, "fields": "spaceAbove,lineSpacing"}})
s.text(f"{N}_foot", 36, 360, 640, 30, [("Own analysis (space_tea): 1 MW, 5-yr life, 90th-percentile micrometeoroid margin; pumped loop modeled ISS-style "
        "(2 loops × 4 valve-isolated zones). Mass at 1 MW is a wash: 6.7 (thermosiphon), 6.8 (pumped loop), 6.6 (heat pipes) kg/kW. "
        "Animation: spun data center with radiator spokes.", {})], size=8, color_="ACCENT3")
r += s.reqs
# replace old slide 1 and put the new one in its place (after the version-2 divider)
r.append({"deleteObject": {"objectId": "v2i1_slide"}})
r.append({"updateSlidesPosition": {"slideObjectIds": [f"{N}_slide"], "insertionIndex": 11}})

# ---------------- slide 2: size-range row, mass verdict band, spacing
t = "v2i2_tab"
r.append({"insertTableRows": {"tableObjectId": t, "cellLocation": {"rowIndex": 3, "columnIndex": 0}, "insertBelow": True, "number": 1}})
for c, val in enumerate(["÷ best alternative, $100/kg, 100 kW → 1 MW", "0.82 → 0.71", "0.85 → 0.79"]):
    r.append({"insertText": {"objectId": t, "cellLocation": {"rowIndex": 4, "columnIndex": c}, "text": val, "insertionIndex": 0}})
    r.append({"updateTextStyle": {"objectId": t, "cellLocation": {"rowIndex": 4, "columnIndex": c}, "textRange": {"type": "ALL"},
              "style": {"fontSize": {"magnitude": 10.5, "unit": "PT"}, "bold": c == 0}, "fields": "fontSize,bold"}})
r.append({"replaceAllText": {"containsText": {"text": "÷ best alternative, $100 / $500", "matchCase": True},
                             "replaceText": "÷ best alternative, 1 MW, $100 / $500", "pageObjectIds": ["v2i2_slide"]}})
band = ("At high spin, mass is a wash at 500 kW–1 MW: ", "6.7 kg/kW vs 6.8 for a pumped loop and 6.6 for heat pipes. Only at 100 kW is it ~15–25% heavier, "
        "from despun laser terminals and coolant lines to the rim. The win is hardware cost: ~$800/kW vs ~$1,500 for a pumped loop.")
r += [{"deleteText": {"objectId": "v2i2_band", "textRange": {"type": "ALL"}}},
      {"insertText": {"objectId": "v2i2_band", "text": band[0] + band[1], "insertionIndex": 0}},
      {"updateTextStyle": {"objectId": "v2i2_band", "textRange": {"type": "ALL"}, "style": {"bold": False, "fontSize": {"magnitude": 10, "unit": "PT"}}, "fields": "bold,fontSize"}},
      {"updateTextStyle": {"objectId": "v2i2_band", "textRange": {"type": "FIXED_RANGE", "startIndex": 0, "endIndex": len(band[0])}, "style": {"bold": True}, "fields": "bold"}},
      {"updatePageElementTransform": {"objectId": "v2i2_band", "applyMode": "ABSOLUTE", "transform": {"scaleX": 648 * E / 3e6, "scaleY": 42 * E / 3e6, "shearX": 0, "shearY": 0,
       "translateX": 36 * E, "translateY": 314 * E, "unit": "EMU"}}}]
r.append({"updateTableRowProperties": {"objectId": t, "rowIndices": list(range(8)), "tableRowProperties": {"minRowHeight": {"magnitude": 21 * E, "unit": "EMU"}}, "fields": "minRowHeight"}})
# band was created 648 x 46 pt with scale 1 on a 3e6 base? use absolute size via scale from read later if needed
json.dump(compact(r), open("v2i1.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(r), len(json.dumps(compact(r), ensure_ascii=False, separators=(",", ":"))))
