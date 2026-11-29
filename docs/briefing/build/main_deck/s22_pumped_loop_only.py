"""29 Nov 2026: main 'Project Siphon' deck, a new version of slide 22 (in-space design / business case) placed right after the
original. Pumped loop is the only alternative now: the ÷ rows compare with the pumped loop alone (no HP / loop-heat-pipe tags),
the PL/HP legend goes, and Mallory's new Pros / Cons / Validate text is kept, laid out without overlaps."""
import csv, json

E = 12700
SRC = "h497c228a04432341_0_124"
N = "s22v2"
ids = {SRC: f"{N}_slide", "h497c228a04432341_0_125": f"{N}_kicker", "h497c228a04432341_0_126": f"{N}_title",
       "h497c228a04432341_0_127": f"{N}_num", "h497c228a04432341_0_128": f"{N}_foot", "h497c228a04432341_0_130": f"{N}_val",
       "h497c228a04432341_0_131": f"{N}_band", "h497c228a04432341_0_132": f"{N}_tab", "h497c228a04432341_0_133": f"{N}_leg",
       "h497c228a04432341_0_148": f"{N}_pros", "h497c228a04432341_0_149": f"{N}_cons"}
TAB = f"{N}_tab"
ROOT = "/home/claude/in-space-cooling-and-manufacturing/space_tea/outputs/"
T = {(r["design"], int(float(r["launch_usd_per_kg"])), r["case"]): r for r in csv.DictReader(open(ROOT + "two_designs.csv"))}
S = {(int(float(r["launch_usd_per_kg"])), r["case"]): r for r in csv.DictReader(open(ROOT + "launch_sweep.csv"))}
KEYS = ("suncatcher", "mid500", "stampede")
ratio = lambda L, c: float(T[("high_spin", L, c)]["installed_usd_per_kw"]) / float(S[(L, c)]["pumped_loop_usd_per_kw"])

r = [{"duplicateObject": {"objectId": SRC, "objectIds": ids}}, {"deleteObject": {"objectId": f"{N}_leg"}}]


def xf(oid, x, y, w, h):
    r.append({"updatePageElementTransform": {"objectId": oid, "applyMode": "ABSOLUTE", "transform": {
        "scaleX": w * E / 3e6, "scaleY": h * E / 3e6, "shearX": 0, "shearY": 0, "translateX": x * E, "translateY": y * E, "unit": "EMU"}}})


def color(c):
    return {"opaqueColor": {"themeColor": c}}


# ---- table: compare with the pumped loop only
for j, w in enumerate((170, 76, 76, 76)):
    r.append({"updateTableColumnProperties": {"objectId": TAB, "columnIndices": [j], "tableColumnProperties": {
        "columnWidth": {"magnitude": w * E, "unit": "EMU"}}, "fields": "columnWidth"}})
r.append({"replaceAllText": {"containsText": {"text": "÷ best alternative's", "matchCase": True}, "replaceText": "÷ pumped loop's",
                             "pageObjectIds": [f"{N}_slide"]}})
for i, L in enumerate((100, 500, 3600), start=5):
    for j, c in enumerate(KEYS, start=1):
        loc = {"rowIndex": i, "columnIndex": j}
        r += [{"deleteText": {"objectId": TAB, "cellLocation": loc, "textRange": {"type": "ALL"}}},
              {"insertText": {"objectId": TAB, "cellLocation": loc, "text": f"{ratio(L, c):.2f}", "insertionIndex": 0}},
              {"updateTextStyle": {"objectId": TAB, "cellLocation": loc, "textRange": {"type": "ALL"},
                                   "style": {"fontSize": {"magnitude": 9.5, "unit": "PT"}, "bold": False}, "fields": "fontSize,bold"}},
              {"updateParagraphStyle": {"objectId": TAB, "cellLocation": loc, "textRange": {"type": "ALL"},
                                        "style": {"alignment": "CENTER"}, "fields": "alignment"}}]
        assert ratio(L, c) < 1
r.append({"updateTableCellProperties": {"objectId": TAB, "tableRange": {"location": {"rowIndex": 5, "columnIndex": 1}, "rowSpan": 3, "columnSpan": 3},
                                        "tableCellProperties": {"tableCellBackgroundFill": {"solidFill": {"color": {"themeColor": "ACCENT4"}}}},
                                        "fields": "tableCellBackgroundFill.solidFill.color"}})


# ---- cards: Mallory's text, one card per heading, bullets, no overlap
def card(oid, title, title_color, lines, fill, x, y, w, h, body=9.5):
    text = title + "\n" + "\n".join(lines)
    r.append({"deleteText": {"objectId": oid, "textRange": {"type": "ALL"}}})
    r.append({"insertText": {"objectId": oid, "text": text, "insertionIndex": 0}})
    r.append({"updateTextStyle": {"objectId": oid, "textRange": {"type": "ALL"}, "style": {
        "fontSize": {"magnitude": body, "unit": "PT"}, "bold": False, "foregroundColor": color("DARK1")}, "fields": "fontSize,bold,foregroundColor"}})
    r.append({"updateTextStyle": {"objectId": oid, "textRange": {"type": "FIXED_RANGE", "startIndex": 0, "endIndex": len(title)}, "style": {
        "fontSize": {"magnitude": 10.5, "unit": "PT"}, "bold": True, "foregroundColor": color(title_color)}, "fields": "fontSize,bold,foregroundColor"}})
    r.append({"deleteParagraphBullets": {"objectId": oid, "textRange": {"type": "ALL"}}})
    r.append({"updateParagraphStyle": {"objectId": oid, "textRange": {"type": "ALL"}, "style": {
        "spaceAbove": {"magnitude": 0, "unit": "PT"}, "spaceBelow": {"magnitude": 2, "unit": "PT"}, "lineSpacing": 100},
        "fields": "spaceAbove,spaceBelow,lineSpacing"}})
    r.append({"createParagraphBullets": {"objectId": oid, "textRange": {"type": "FIXED_RANGE", "startIndex": len(title) + 1,
                                                                         "endIndex": len(text)}, "bulletPreset": "BULLET_DISC_CIRCLE_SQUARE"}})
    r.append({"updateShapeProperties": {"objectId": oid, "shapeProperties": {"shapeBackgroundFill": {"solidFill": {"color": {"themeColor": fill}}},
                                                                            "contentAlignment": "TOP"},
                                        "fields": "shapeBackgroundFill.solidFill.color,contentAlignment"}})
    xf(oid, x, y, w, h)


card(f"{N}_pros", "Pros", "ACCENT1", ["Passive, lower power draw", "Cheaper to make than a pumped loop",
                                     "Naturally segmented for meteor-strike isolation"], "ACCENT4", 446, 106, 238, 82)
card(f"{N}_cons", "Cons", "ACCENT2", ["Need to spin the entire data center",
                                     "\tAny communications hardware has to gimbal to correct for the spin",
                                     "This system can only cool data centers, unlike a pumped ammonia config (important during idle periods)",
                                     "Significant departure from the common product line"], "ACCENT5", 446, 194, 238, 118, body=9)

# ---- validate strip, pays-back band, footnote
V_T, V_B = "Validate, cheapest first:  ", "turntable to validate the critical g's for NH₃ return → in-orbit demo on a rideshare or hosted-payload flight."
r += [{"deleteText": {"objectId": f"{N}_val", "textRange": {"type": "ALL"}}},
      {"insertText": {"objectId": f"{N}_val", "text": V_T + V_B, "insertionIndex": 0}},
      {"updateTextStyle": {"objectId": f"{N}_val", "textRange": {"type": "ALL"}, "style": {
          "fontSize": {"magnitude": 9.5, "unit": "PT"}, "bold": False, "foregroundColor": color("DARK1")}, "fields": "fontSize,bold,foregroundColor"}},
      {"updateTextStyle": {"objectId": f"{N}_val", "textRange": {"type": "FIXED_RANGE", "startIndex": 0, "endIndex": len(V_T)}, "style": {
          "bold": True, "foregroundColor": color("ACCENT1")}, "fields": "bold,foregroundColor"}},
      {"updateShapeProperties": {"objectId": f"{N}_val", "shapeProperties": {"contentAlignment": "MIDDLE"}, "fields": "contentAlignment"}}]
xf(f"{N}_val", 36, 318, 648, 22)
xf(f"{N}_band", 36, 344, 648, 22)
xf(f"{N}_foot", 36, 370, 626, 24)
json.dump(r, open("s22_pumped_loop_only.json", "w"), ensure_ascii=False)
print(len(r), [f"{ratio(L, c):.2f}" for L in (100, 500, 3600) for c in KEYS])
