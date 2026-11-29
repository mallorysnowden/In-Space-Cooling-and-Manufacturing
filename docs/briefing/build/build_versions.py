"""Comparison deck: summary slides at three levels of detail (28 Nov 2026).
Copy of the backup deck; keeps V1 = current slides, adds V2 (2+2) and V3 (1+1). Writes versions.json."""
import json, sys
sys.path.insert(0, "/home/claude/slides")
from sb import Slide, E

PID = "1euu_7L78JSZx67Mz3gFGPUlwMrcpPQAlO1oLHaneZHE"
KEEP = ["p1", "h6f1e9b929d0fcd23_1_952", "h6f1e9b929d0fcd23_1_437", "spc1_slide", "spc2_slide",
        "h6f1e9b929d0fcd23_1_492", "mfg1_slide", "mfg2_slide", "mfg3_slide"]
ALL = json.load(open("/home/claude/slides/versions/all_slides.json"))
r = []

def rat(old, new, page):
    return {"replaceAllText": {"containsText": {"text": old, "matchCase": True}, "replaceText": new, "pageObjectIds": [page]}}

def settext(oid, text, size, color=None, bold=False, align=None):
    out = [{"deleteText": {"objectId": oid, "textRange": {"type": "ALL"}}},
           {"insertText": {"objectId": oid, "text": text, "insertionIndex": 0}}]
    st = {"bold": bold, "fontSize": {"magnitude": size, "unit": "PT"}, "fontFamily": "Arial"}
    f = "bold,fontSize,fontFamily"
    if color:
        st["foregroundColor"] = {"opaqueColor": {"themeColor": color}} if not color.startswith("#") else \
            {"opaqueColor": {"rgbColor": {k: int(color[i:i+2], 16) / 255 for k, i in (("red", 1), ("green", 3), ("blue", 5))}}}
        f += ",foregroundColor"
    out.append({"updateTextStyle": {"objectId": oid, "textRange": {"type": "ALL"}, "style": st, "fields": f}})
    if align:
        out.append({"updateParagraphStyle": {"objectId": oid, "textRange": {"type": "ALL"}, "style": {"alignment": align}, "fields": "alignment"}})
    return out

FOOT = "#B7B7B7"

def card(s, oid, x, y, w, h, title, body, fill, tcolor, size=10.5):
    s.shape(oid, "ROUND_RECTANGLE", x, y, w, h, fill=fill, valign="MIDDLE")
    s.fill_text(oid, [(title + "\n", {"bold": True, "color": tcolor}), (body, {})], size=size)

def bullets(s, oid, x, y, w, h, head, items, size=11, closing=None):
    runs = ([(head + "\n", {"bold": True, "size": size + 1, "color": "ACCENT1"})] if head else []) + [("\n".join(items) + ("\n" if closing else ""), {})]
    if closing:
        runs.append((closing, {"bold": True}))
    s.text(oid, x, y, w, h, runs, size=size)
    start = len((head + "\n").encode("utf-16-le")) // 2 if head else 0
    n = len("\n".join(items).encode("utf-16-le")) // 2
    s.reqs.append({"createParagraphBullets": {"objectId": oid, "textRange": {"type": "FIXED_RANGE", "startIndex": start, "endIndex": start + n},
                                              "bulletPreset": "BULLET_DISC_CIRCLE_SQUARE"}})
    s.reqs.append({"updateParagraphStyle": {"objectId": oid, "textRange": {"type": "ALL"}, "style": {"spaceAbove": {"magnitude": 4, "unit": "PT"}}, "fields": "spaceAbove"}})

# ---------------- templates: dividers, V2 (from mfg3), V3 (from kw_slide)
for k in (2, 3):
    r.append({"duplicateObject": {"objectId": "h6f1e9b929d0fcd23_1_952", "objectIds": {
        "h6f1e9b929d0fcd23_1_952": f"div{k}_slide", "h6f1e9b929d0fcd23_1_954": f"div{k}_title"}}})
V2 = ["v2i1", "v2i2", "v2m1", "v2m2"]
for p in V2:
    r.append({"duplicateObject": {"objectId": "mfg3_slide", "objectIds": {
        "mfg3_slide": f"{p}_slide", "mfg3_kicker": f"{p}_kicker", "mfg3_title": f"{p}_title", "mfg3_num": f"{p}_num",
        "mfg3_tab": f"{p}_xtab", "mfg3_emph": f"{p}_xemph", "mfg3_foot": f"{p}_foot"}}})
    r += [{"deleteObject": {"objectId": f"{p}_xtab"}}, {"deleteObject": {"objectId": f"{p}_xemph"}}]
V3 = ["v3i", "v3m"]
for p in V3:
    ids = {"kw_slide": f"{p}_slide", "kw_gif": f"{p}_xgif", "kw_body": f"{p}_xbody", "kw_kicker": f"{p}_kicker", "kw_title": f"{p}_title",
           "kw_foot": f"{p}_foot", "kw_num": f"{p}_num"}
    for i in (1, 2, 3):
        ids[f"kw_n{i}"] = f"{p}_n{i}"; ids[f"kw_c{i}"] = f"{p}_c{i}"
    r.append({"duplicateObject": {"objectId": "kw_slide", "objectIds": ids}})
    r += [{"deleteObject": {"objectId": f"{p}_xgif"}}, {"deleteObject": {"objectId": f"{p}_xbody"}}]

# ---------------- delete everything not kept
for sid in ALL:
    if sid not in KEEP:
        r.append({"deleteObject": {"objectId": sid}})

# ---------------- cover and dividers
r.append(rat("Harnessing natural temperature differences to tackle climate change",
             "Summary slides at three levels of detail: full, intermediate and executive", "p1"))
DIV = {"h6f1e9b929d0fcd23_1_952": ("VERSION 1 · FULL DETAIL",
          "In-space: 3 slides (intro + 2 detail)  ·  Manufacturing: 4 slides (intro + 3 detail)\n"
          "The current backup-deck slides 27–29 and 34–37, unchanged."),
       "div2_slide": ("VERSION 2 · INTERMEDIATE",
          "In-space: 2 slides  ·  Manufacturing: 2 slides\nThe same numbers, condensed: each slide merges two of version 1."),
       "div3_slide": ("VERSION 3 · EXECUTIVE SUMMARY",
          "In-space: 1 slide  ·  Manufacturing: 1 slide\nThree headline numbers and three sentences each.")}
for k, (sid, (t, sub)) in enumerate(DIV.items()):
    r.append(rat("BACKUP SLIDES", t, sid))
    s = Slide(sid)
    s.text(f"div{k+1}_sub", 36, 230, 648, 60, sub, size=14, color_="ACCENT3")
    r += s.reqs
r.append(rat("(slide 27's regime)", "(the intro slide's regime)", "spc2_slide"))

# ---------------- V2 in-space 1: concept + radiator trade
p = "v2i1"; s = Slide(f"{p}_slide")
r.append(rat("APPENDIX · TWO-LINE FACTORY", "IN-SPACE · CONCEPT AND RADIATOR TRADE", f"{p}_slide"))
r.append(rat("Two lines beat one only because wells need steel; 6061 cuts glacier 26% vs today",
             "Spin the data center and sealed ammonia tubes beat pumped radiators at Starship prices", f"{p}_slide"))
bullets(s, f"{p}_how", 36, 106, 306, 190, "How it works", [
    "Spinning at 2–5 rpm puts 0.03–0.35 g along the radiator spokes: enough to return liquid ammonia with no pumps or wicks.",
    "~880 sealed 12 m tubes per MW, ~1 kW each: a debris strike costs ~0.1% of capacity, with no shared vapor space.",
    "Compared at 100 kW (early demos), 500 kW (next-generation satellite) and 1 MW (upper-stage class)."], size=11)
s.text(f"{p}_tcap", 360, 106, 324, 18, [("Thermosiphon cost ÷ best alternative, high spin", {"bold": True})], size=10.5)
s.table(f"{p}_tab", 360, 126, [114, 70, 70, 70], [22, 24, 24, 24],
        [["Launch $/kg", "100 kW", "500 kW", "1 MW"], ["$100 (Starship Goal)", "0.82", "0.77", "0.71"],
         ["$500", "0.98", "0.91", "0.86"], ["$3,600 (Falcon 9)", "1.19", "1.01", "0.95"]],
        size=10, header_size=10, fills={(1, 1): "ACCENT4", (1, 2): "ACCENT4", (1, 3): "ACCENT4", (2, 1): "ACCENT4", (2, 2): "ACCENT4",
                                        (2, 3): "ACCENT4", (3, 3): "ACCENT4"})
s.text(f"{p}_note", 360, 236, 324, 58, [("Cheapest hardware, not lightest: ", {"bold": True}),
        ("$816/kW vs $1,395/kW for a pumped loop at 1 MW. Shaded: thermosiphon cheaper.", {})], size=10.5)
s.text(f"{p}_band", 36, 302, 648, 46, [("Spin tax: ", {"bold": True}),
        ("despinning four laser crosslinks (~$200k per satellite) erases most of the 100 kW saving at $500/kg; "
         "the 1 MW upper-stage case, with no crosslinks, fits best.", {})], size=11, fill="ACCENT4", kind="ROUND_RECTANGLE", valign="MIDDLE")
r += s.reqs
r += settext(f"{p}_foot", "Own analysis (space_tea): installed $/kW including launch, NOAK factory costs, 5-yr life, dawn-dusk orbit; best "
             "alternative = cheaper of a pumped NH₃ loop and loop heat pipes. High spin 4.9–5.2 rpm. Loads: 100 kW like early demos "
             "(Google Suncatcher); 500 kW next-generation satellite; 1 MW like Cowboy Space Stampede.", 9, "ACCENT3")

# ---------------- V2 in-space 2: design, business case, validation
p = "v2i2"; s = Slide(f"{p}_slide")
r.append(rat("APPENDIX · TWO-LINE FACTORY", "IN-SPACE · DESIGN, BUSINESS CASE AND VALIDATION", f"{p}_slide"))
r.append(rat("Two lines beat one only because wells need steel; 6061 cuts glacier 26% vs today",
             "Two spin rates bound the design; only the faster, lighter one pays back", f"{p}_slide"))
s.table(f"{p}_tab", 36, 106, [170, 115, 115], [22, 24, 24, 24, 24, 24, 24],
        [["1 MW", "High spin", "Low spin"], ["Spin, rim radius", "4.9 rpm, 13.9 m", "2.1 rpm, 16.9 m"],
         ["Mass", "6.7 kg/kW", "8.0 kg/kW"], ["÷ best alternative, $100 / $500", "0.71 / 0.86", "0.79 / 1.01"],
         ["NPV, chance NPV > 0", "+$42M, 57%", "−$54M, 27%"], ["Revenue in 2041", "$392M", "$328M"], ["First sales", "2032", "2037"]],
        size=10.5, header_size=10.5, fills={(4, 1): "ACCENT4", (4, 2): "ACCENT5"})
card(s, f"{p}_kill", 452, 106, 232, 86, "Kill if",
     "a spun test tube floods below ~1 kW (half the predicted 1.9 kW), or under a quarter of orbital compute can spin.", "ACCENT5", "ACCENT2")
card(s, f"{p}_val", 452, 200, 232, 86, "Validate, cheapest first",
     "Tilted-tube flooding rig → turntable → in-orbit demo on a rideshare or hosted-payload flight.", "ACCENT6", "ACCENT1")
s.text(f"{p}_band", 36, 302, 648, 46, [("Both designs beat the incumbent at Starship prices. ", {"bold": True}),
        ("A vehicle limited to ~0.1 g waits until ~2037 and does not pay back within 15 years.", {})],
       size=11, fill="ACCENT4", kind="ROUND_RECTANGLE", valign="MIDDLE")
r += s.reqs
r += settext(f"{p}_foot", "Own analysis (space_tea, tea/space_radiators). Low spin keeps the whole spoke ≤ 0.1 g; its 25 mm tube makes it heavier. "
             "Flooding: Kutateladze and Wallis correlations with g → ω²r, at 60% of the limit. 12 m sealed tubes fit Starship and New Glenn "
             "fairings. Market: ABI Research (1.54 GW in orbit by 2035).", 9, "ACCENT3")

# ---------------- V2 manufacturing 1: one factory, two alloys
p = "v2m1"; s = Slide(f"{p}_slide")
r.append(rat("APPENDIX · TWO-LINE FACTORY", "MANUFACTURING · ONE FACTORY, TWO ALLOYS", f"{p}_slide"))
r.append(rat("Two lines beat one only because wells need steel; 6061 cuts glacier 26% vs today",
             "One aluminum factory makes four of five products; only wells need a steel line", f"{p}_slide"))
s.table(f"{p}_tab", 36, 106, [100, 150, 128, 140, 130], [22, 26, 26, 26, 26, 26],
        [["Product", "Material", "Where it is sealed", "Field joints", "Cost ÷ raw material"],
         ["Cold storage", "6061 Al, 80 mm tube", "Factory", "None", "1.8×"],
         ["Permafrost", "6061 Al, 80 mm tube", "Factory", "0–2", "2.1× (3.0× alone)"],
         ["In-space", "6061 Al, 19 mm tube + fin", "Factory, flight grade", "None on orbit", "$370 per tube"],
         ["Glacier", "6061 Al, 80 mm tube", "On the ice", "83 per 1 km unit", "1.6×"],
         ["Geothermal wells", "L80 steel well pipe", "At the wellhead", "249 per well", "2.1×"]],
        size=10, header_size=10, fills={(5, 1): "ACCENT5", (5, 0): "ACCENT5"})
s.text(f"{p}_band", 36, 290, 648, 54, [("Shared by all five: ", {"bold": True}),
        ("ammonia, 12 m segments, bought (contract-extruded) tube, friction-welded end caps, one leak-test and charging line. "
         "Buy extrusion until ~4,200 t/yr; the plan is ~3,400 t/yr. Field welds: orbital TIG, friction stir or laser only.", {})],
       size=11, fill="ACCENT4", kind="ROUND_RECTANGLE", valign="MIDDLE")
r += s.reqs
r += settext(f"{p}_foot", "Own analysis (factory_tea). Cost ÷ raw material is NOAK factory-gate cost at US 2026 prices, excluding overhead, margin, "
             "freight and installation. Walls set by pressure or collapse: wells per geowell_tea case B (3 km deep); glacier by ~9 MPa of ice "
             "at 1 km. L80 wins wells because 6061 would need a 27 mm wall to resist collapse.", 9, "ACCENT3")

# ---------------- V2 manufacturing 2: cost and impact
p = "v2m2"; s = Slide(f"{p}_slide")
r.append(rat("APPENDIX · TWO-LINE FACTORY", "MANUFACTURING · COST AND IMPACT ON EACH APPLICATION", f"{p}_slide"))
r.append(rat("Two lines beat one only because wells need steel; 6061 cuts glacier 26% vs today",
             "Factory cost brackets the 2.5× assumed; 6061 cuts the glacier unit 26%", f"{p}_slide"))
s.table(f"{p}_tab", 36, 106, [112, 120, 168], [22, 28, 28, 28, 28, 28],
        [["Application", "With this factory", "vs today's cost model"], ["Cold storage", "$159/MWh", "$170 → −6% (chillers $259)"],
         ["Wells (L80)", "$110/MWh", "$107 → +3% (propane $76)"], ["Permafrost", "$10.8k per unit", "$11.0k → −3%"],
         ["Glacier", "$60.5k per 1 km unit", "$81.6k → −26%"], ["In-space", "$4,159/kW", "$4,154 → +0.1%"]],
        size=10.5, header_size=10.5, fills={(4, 2): "ACCENT4", (4, 1): "ACCENT4"})
card(s, f"{p}_c1", 452, 106, 232, 76, "Cost level",
     "1.6–2.1× raw material at scale (NOAK); 2.0–2.6× with overhead and margin, bracketing 2.5×. FOAK 4.1–6.6×.", "ACCENT6", "ACCENT1", size=10)
card(s, f"{p}_c2", 452, 190, 232, 76, "Two lines, not one",
     "Only wells need steel. ~$38M capex either way on bought extrusion; the steel line adds a crew ($8.1M vs $7.2M/yr fixed).", "ACCENT6", "ACCENT1", size=10)
card(s, f"{p}_c3", 452, 274, 232, 72, "Glacier limit is field welding",
     "83 friction-stir joints per unit: ~22 stations for 10 seasons at Thwaites.", "ACCENT5", "ACCENT2", size=10)
s.text(f"{p}_note", 36, 290, 400, 56, [("Glacier −26% ", {"bold": True}),
        ("comes from 6061 and friction-stir joints (3.5 mm wall), not from the second line.", {})], size=11)
r += s.reqs
r += settext(f"{p}_foot", "Own analysis (factory_tea, base volumes, price level = factory cost × 1.25). Today = each application's cost model at 2.5× "
             "on its own materials. Cold storage: icebank_tea, North Dakota 100 MW; wells: geowell_tea case B NOAK; permafrost: case A; "
             "glacier: hardware + field joints + freight, excluding drilling; in-space: 1 MW at $500/kg.", 9, "ACCENT3")

# ---------------- V3 executive: in-space, manufacturing
def v3(p, kicker, title, nums, items, foot):
    s = Slide(f"{p}_slide")
    out = settext(f"{p}_kicker", kicker, 11, "ACCENT1", True) + settext(f"{p}_title", title, 26, "DARK1", True)
    for i, (n, c) in enumerate(nums, 1):
        out += settext(f"{p}_n{i}", n, 28, "ACCENT2", True, "CENTER") + settext(f"{p}_c{i}", c, 13, "DARK1", False, "CENTER")
    bullets(s, f"{p}_body", 36, 108, 648, 172, None, items, size=13)
    out += s.reqs + settext(f"{p}_foot", foot, 9, FOOT)
    return out

r += v3("v3i", "IN-SPACE · EXECUTIVE SUMMARY", "Spinning data centers can use passive ammonia radiators that cost 18–29% less",
        [("−18 to −29%", "installed cost vs best alternative at $100/kg launch"), ("+$42M", "NPV, faster-spin product (57% chance > 0)"),
         ("2032", "first sales if the faster spin is accepted")],
        ["How: spinning at ~5 rpm gives enough g for sealed 12 m ammonia tubes to return liquid with no pumps; ~880 tubes per MW.",
         "Catch: the saving shrinks at higher launch prices ($500/kg: 2–14%) and disappears for satellites that must stay at ≤ 0.1 g or despin laser crosslinks.",
         "Next: a tilted-tube flooding rig, then a turntable. Kill if a tube floods below ~1 kW."],
        "Own analysis (space_tea, tea/space_radiators). High spin 4.9–5.2 rpm; 100 kW–1 MW loads; installed $/kW including launch, NOAK factory "
        "costs; best alternative = pumped ammonia loop or loop heat pipes. Low spin (≤ 0.1 g): NPV −$54M.")
r += v3("v3m", "MANUFACTURING · EXECUTIVE SUMMARY", "One shared aluminum factory builds four of five products at about 2× raw material",
        [("1.6–2.1×", "factory cost ÷ raw material at scale (2.5× assumed)"), ("~$38M", "factory capex, buying extruded tube"),
         ("−26%", "glacier unit cost vs today's model")],
        ["Two alloys: 6061 aluminum for cold storage, permafrost, glacier and in-space; L80 steel for geothermal wells, where collapse sets the wall.",
         "Cold storage, permafrost and in-space units are sealed in the factory and ship ready to install; wells (249 joints) and glacier units (83) are welded in the field.",
         "Glacier scale is limited by field welding, not the factory: ~22 orbital friction-stir stations for 10 seasons at Thwaites."],
        "Own analysis (factory_tea). NOAK factory-gate cost ÷ raw material at US 2026 prices; 2.5× is the cost level the application models assume. "
        "Glacier vs today's model at 2.5× with 6063; the saving comes from 6061 and friction-stir joints.")

# ---------------- final order
ORDER = ["p1", "h6f1e9b929d0fcd23_1_952", "h6f1e9b929d0fcd23_1_437", "spc1_slide", "spc2_slide", "h6f1e9b929d0fcd23_1_492",
         "mfg1_slide", "mfg2_slide", "mfg3_slide", "div2_slide", "v2i1_slide", "v2i2_slide", "v2m1_slide", "v2m2_slide",
         "div3_slide", "v3i_slide", "v3m_slide"]
r.append({"updateSlidesPosition": {"slideObjectIds": ORDER, "insertionIndex": 0}})
json.dump(r, open("/home/claude/slides/versions/versions.json", "w"), ensure_ascii=False)
print(len(r), len(json.dumps(r)))
