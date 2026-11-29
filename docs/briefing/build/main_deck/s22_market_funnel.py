"""29 Nov 2026: market takeaway on main-deck slide 22 (s22v2_slide): deployed compute -> share that could spin -> our win
rate -> effective capture, as a narrowing stack in the empty right column. Figures from tea/space_radiators (base inputs)."""
import json
E = 12700
P = "s22v2_slide"
r = []


def box(oid, x, y, w, h, fill, lines, text_color, outline=None, shape="RECTANGLE"):
    r.append({"createShape": {"objectId": oid, "shapeType": shape, "elementProperties": {"pageObjectId": P,
              "size": {"width": {"magnitude": w * E, "unit": "EMU"}, "height": {"magnitude": h * E, "unit": "EMU"}},
              "transform": {"scaleX": 1, "scaleY": 1, "translateX": x * E, "translateY": y * E, "unit": "EMU"}}}})
    sp = {"contentAlignment": "MIDDLE"}
    fields = ["contentAlignment"]
    if fill:
        sp["shapeBackgroundFill"] = {"solidFill": {"color": {"themeColor": fill}}}; fields.append("shapeBackgroundFill.solidFill.color")
    else:
        sp["shapeBackgroundFill"] = {"propertyState": "NOT_RENDERED"}; fields.append("shapeBackgroundFill.propertyState")
    if outline:
        sp["outline"] = {"outlineFill": {"solidFill": {"color": {"themeColor": outline}}}, "weight": {"magnitude": 1.25, "unit": "PT"}}
        fields += ["outline.outlineFill.solidFill.color", "outline.weight"]
    else:
        sp["outline"] = {"propertyState": "NOT_RENDERED"}; fields.append("outline.propertyState")
    r.append({"updateShapeProperties": {"objectId": oid, "shapeProperties": sp, "fields": ",".join(fields)}})
    text = "\n".join(t for t, _, _ in lines)
    r.append({"insertText": {"objectId": oid, "text": text, "insertionIndex": 0}})
    r.append({"updateTextStyle": {"objectId": oid, "textRange": {"type": "ALL"}, "style": {"fontFamily": "Arial",
              "foregroundColor": {"opaqueColor": {"themeColor": text_color}}}, "fields": "fontFamily,foregroundColor"}})
    i = 0
    for t, size, bold in lines:
        r.append({"updateTextStyle": {"objectId": oid, "textRange": {"type": "FIXED_RANGE", "startIndex": i, "endIndex": i + len(t)},
                  "style": {"fontSize": {"magnitude": size, "unit": "PT"}, "bold": bold}, "fields": "fontSize,bold"}})
        i += len(t) + 1
    r.append({"updateParagraphStyle": {"objectId": oid, "textRange": {"type": "ALL"}, "style": {"alignment": "CENTER" if fill or outline else "START",
              "spaceAbove": {"magnitude": 0, "unit": "PT"}, "spaceBelow": {"magnitude": 1, "unit": "PT"}, "lineSpacing": 100},
              "fields": "alignment,spaceAbove,spaceBelow,lineSpacing"}})


X0, W0 = 452, 232
box("s22m_hdr", X0, 92, W0, 18, None, [("Market takeaway", 10.5, True)], "ACCENT1")
steps = [("s22m_1", 232, "DARK2", "LIGHT1", None, "3 GW/yr of orbital compute by 2041", "80 MW in 2030, +40%/yr (ABI: ~1.5 GW by 2035)"),
         ("s22m_2", 208, "ACCENT1", "LIGHT1", None, "× ~29% could spin", "1 MW 60% · 500 kW 25% · 100 kW 10%"),
         ("s22m_3", 184, "ACCENT4", "DARK1", None, "× 40% we win", "ramps 5% → 40% over 4 years"),
         ("s22m_4", 160, "ACCENT5", "DARK1", "ACCENT2", "≈ 12% effective capture", "~350 MW/yr, ~$400M revenue in 2041")]
y = 113
for oid, w, fill, tc, ol, big, small in steps:
    box(oid, X0 + (W0 - w) / 2, y, w, 44, fill, [(big, 11, True), (small, 8, False)], tc, ol)
    y += 48
json.dump(r, open("s22_market_funnel.json", "w"), ensure_ascii=False)
print(len(r), y)
