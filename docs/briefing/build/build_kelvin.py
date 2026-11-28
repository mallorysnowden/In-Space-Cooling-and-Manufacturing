"""Kelvin-wave preview slides (28 Nov 2026).
Backup deck: new slide 4 (duplicate of slide 3 'THE GLOBAL PROBLEM', right after it).
Briefing deck: new manufacturing deep-dive context page (duplicate of mfd10, before the review page),
plus page-number fixes for the +1 shift in the backup deck. Writes main.json and brief.json."""
import json, sys
sys.path.insert(0, "/home/claude/slides")
from sb import Slide, replace_text, E

def styled(oid, parts, size=None):
    """Replace all text; parts = [(text, style_dict)]. Clears bold first, then applies per-run styles."""
    full = "".join(t for t, _ in parts)
    r = [{"deleteText": {"objectId": oid, "textRange": {"type": "ALL"}}},
         {"insertText": {"objectId": oid, "text": full, "insertionIndex": 0}},
         {"updateTextStyle": {"objectId": oid, "textRange": {"type": "ALL"}, "style": {"bold": False, **({"fontSize": {"magnitude": size, "unit": "PT"}} if size else {})},
                              "fields": "bold" + (",fontSize" if size else "")}}]
    i = 0
    for t, st in parts:
        n = len(t.encode("utf-16-le")) // 2
        if st:
            style, fields = {}, []
            if st.get("bold"): style["bold"] = True; fields.append("bold")
            if "color" in st: style["foregroundColor"] = {"opaqueColor": {"themeColor": st["color"]}}; fields.append("foregroundColor")
            r.append({"updateTextStyle": {"objectId": oid, "textRange": {"type": "FIXED_RANGE", "startIndex": i, "endIndex": i + n}, "style": style, "fields": ",".join(fields)}})
        i += n
    return r

def move(oid, x_emu, y_emu, sx, sy):
    return {"updatePageElementTransform": {"objectId": oid, "applyMode": "ABSOLUTE", "transform": {
        "scaleX": sx, "scaleY": sy, "shearX": 0, "shearY": 0, "translateX": x_emu, "translateY": y_emu, "unit": "EMU"}}}

GIF_TITLE = "Video: Long Beach berm building + Pacifica Pier collapse"
GIF_HINT = "\nInsert the GIF here (Insert › Image › Upload from computer), fit it to this box, then delete this box."

# ---------------------------------------------------------------- backup deck, new slide 4
m = []
ids = {"p3": "kw_slide", "p3_i2": "kw_kicker", "p3_i3": "kw_title", "p3_i4": "kw_x1", "p3_i5": "kw_x2", "p3_i7": "kw_x3",
       "p3_i8": "kw_n1", "p3_i9": "kw_c1", "p3_i12": "kw_n2", "p3_i13": "kw_c2", "p3_i14": "kw_foot", "p3_i25": "kw_num",
       "h6f1e9b929d0fcd23_1_0": "kw_n3", "h6f1e9b929d0fcd23_1_1": "kw_c3", "h6f1e9b929d0fcd23_1_3": "kw_x4"}
m.append({"duplicateObject": {"objectId": "p3", "objectIds": ids}})
m += [{"deleteObject": {"objectId": f"kw_x{k}"}} for k in (1, 2, 3, 4)]
m += replace_text("kw_kicker", "THE GLOBAL PROBLEM · 2026, A SMALL PREVIEW")
m += replace_text("kw_title", "In 2026, storms riding a few extra inches of sea broke West Coast defenses")
# three numbers, centered over three equal captions
cap_w = 0.5278
for k, (num, cap, cap_x, nsx) in enumerate([("6–8 in", "extra sea level for weeks, Oct 2026¹", 1768448 - 178448, 0.5278),
                                           ("2×", "flood risk for every 2–4 in of higher sea level²", 3616393, 0.5465),
                                           ("~2 ft", "of sea-level rise held by Thwaites alone, for good³", 5839360, 0.5795)], 1):
    cc = cap_x + cap_w * 3e6 / 2
    m += replace_text(f"kw_n{k}", num)
    m.append({"updateParagraphStyle": {"objectId": f"kw_n{k}", "textRange": {"type": "ALL"}, "style": {"alignment": "CENTER"}, "fields": "alignment"}})
    ny = {1: 3637388.395, 2: 3628883.93, 3: 3631608.93}[k]
    m.append(move(f"kw_n{k}", round(cc - nsx * 3e6 / 2), ny, nsx, 0.1676))
    m += replace_text(f"kw_c{k}", cap)
    cy = {1: 4108214.14, 2: 4108207.14, 3: 4110925.3625}[k]
    m.append(move(f"kw_c{k}", cap_x, cy, cap_w, 0.2151))
m += replace_text("kw_foot", "1. NPR/OPB (Oct 19, 2026), oceanographer Dillon Amaya, NC State.  2. AFP (Oct 3, 2026), Amaya: each 2–4 in of "
                  "background sea-level rise roughly doubles flood risk.  3. CIRES (2021), The threat from Thwaites; up to ~10 ft with "
                  "neighboring glaciers.  Events: LAist/Long Beach Post (Sep 2026); KTVU, ABC7 (Pacifica, Jun–Oct 2026).  Video: add source.")
s = Slide("kw_slide")
s.text("kw_gif", 36, 110, 298, 168, [(GIF_TITLE, {"bold": True, "color": "ACCENT1"}), (GIF_HINT, {})], size=11,
       align="CENTER", valign="MIDDLE", fill="ACCENT4", kind="RECTANGLE")
body = [("What happened this year\n", {"bold": True, "size": 12, "color": "ACCENT1"}),
        ("Kelvin waves from this year's strong El Niño lifted Southern California's sea ~6–8 in for weeks in October; more are due into early 2027.\n"
         "Long Beach: hurricane swells and king tides overtopped emergency sand berms and holed the seawall; ~20 homes were evacuated in September.\n"
         "Pacifica: the pier cracked and began slipping toward the sea in June; its café was demolished and crews are driving piles to stop a collapse.\n", {}),
        ("Storms did the damage; the higher water let them reach farther.", {"bold": True})]
s.text("kw_body", 350, 106, 334, 176, body, size=11)
head = len(body[0][0])
blen = len(body[1][0].encode("utf-16-le")) // 2
s.reqs.append({"createParagraphBullets": {"objectId": "kw_body", "textRange": {"type": "FIXED_RANGE", "startIndex": head, "endIndex": head + blen - 1},
                                          "bulletPreset": "BULLET_DISC_CIRCLE_SQUARE"}})
s.reqs.append({"updateParagraphStyle": {"objectId": "kw_body", "textRange": {"type": "ALL"}, "style": {"spaceAbove": {"magnitude": 3, "unit": "PT"}}, "fields": "spaceAbove"}})
m += s.reqs
# backup notes that cite slide numbers shift by one
m.append({"replaceAllText": {"containsText": {"text": "(slide 26's regime)", "matchCase": True}, "replaceText": "(slide 27's regime)"}})
json.dump(m, open("/home/claude/slides/kelvin/main.json", "w"), ensure_ascii=False)

# ---------------------------------------------------------------- briefing deck
b = []
ids = {"mfd10_slide": "kwd_slide", "mfd10_kicker": "kwd_kicker", "mfd10_title": "kwd_title", "mfd10_num": "kwd_num",
       "mfd10_foot": "kwd_foot", "mfd10_tab": "kwd_tab_old", "mfd10_c1": "kwd_c1", "mfd10_c2": "kwd_c2", "mfd10_c3": "kwd_c3"}
b.append({"duplicateObject": {"objectId": "mfd10_slide", "objectIds": ids}})
b.append({"deleteObject": {"objectId": "kwd_tab_old"}})
b += replace_text("kwd_kicker", "MANUFACTURING DEEP DIVE · CONTEXT · WHY GLACIER STABILIZATION")
b += replace_text("kwd_title", "Inches of higher water let 2026's storms reach farther; Thwaites alone adds ~2 ft for good")
b += replace_text("kwd_foot", "1. NPR/OPB (Oct 19, 2026), Dillon Amaya, NC State.  2. AFP (Oct 3, 2026), Amaya.  3. CIRES (2021), The threat from Thwaites.  "
                  "Events: KTVU, ABC7, Bay City News (Pacifica, Jun–Oct 2026); LAist/Long Beach Post, ABC7 (Long Beach, Sep 2026); "
                  "NPR (Tropical Storm Rachel, 5–6 waves, NOAA outlook).  Video: add source.")
for k, (t, body_) in enumerate([
        ("A bump, not a breaker", "A Kelvin wave is a slow bulge of warm water: ~6–8 in higher for a few weeks.¹ On its own it floods nothing; storms and high tides ride on top."),
        ("Small rise, big risk", "Rule of thumb: every 2–4 in of higher background sea level roughly doubles flood risk.² Berms, seawalls and piers built for yesterday's sea fail first."),
        ("The permanent version", "Thwaites alone holds ~2 ft of sea-level rise, up to ~10 ft if it pulls neighboring ice with it.³ The glacier case: backup-deck slides 24–26.")], 1):
    b += styled(f"kwd_c{k}", [(t + "\n", {"bold": True, "color": "ACCENT2" if k == 3 else "ACCENT1"}), (body_, {})])
d = Slide("kwd_slide")
d.text("kwd_gif", 36, 106, 248, 140, [(GIF_TITLE, {"bold": True, "color": "ACCENT1"}), (GIF_HINT, {})], size=10,
       align="CENTER", valign="MIDDLE", fill="ACCENT4", kind="RECTANGLE")
rows = [["When", "Where", "What happened in 2026"],
        ["Jun 4–9", "Pacifica", "Pier cracked at its shore end during high tides; closed, café demolished. Piles going in to stop a collapse."],
        ["Sep 7–9", "Long Beach", "Hurricane swells and king tides overtopped sand berms and holed the seawall; ~20 homes evacuated."],
        ["Early Oct", "Southern California", "Kelvin wave lifts the sea ~6–8 in for weeks; Tropical Storm Rachel's surge floods homes, worse for it."],
        ["Into 2027", "Whole West Coast", "Strong El Niño years bring 5–6 Kelvin waves; El Niño expected to stay strong into early 2027."]]
d.table("kwd_tab", 296, 106, [54, 74, 260], [18, 26, 26, 26, 26], rows, size=9, header_size=9.5)
b += d.reqs
# guide: list the new page, review page moves to 29, backup numbers shift +1
b.append({"replaceAllText": {"containsText": {"text": "pages 15–27", "matchCase": True}, "replaceText": "pages 15–28", "pageObjectIds": ["guide_slide"]}})
b.append({"insertText": {"objectId": "guide_n1", "text": "\n28", "insertionIndex": 29}})
b.append({"insertText": {"objectId": "guide_i1", "text": "\nWhy glacier: the 2026 coast preview", "insertionIndex": 346}})
band = [("Page 29 ", {"bold": True}), ("lists what the overnight review found: fixes made to the summary slides, and the open items for you to decide.", {})]
b += styled("guide_band2", band)
b.append(move("guide_band2", 457200, round(322 * E), 2.7432, round(26 * E / 3e6, 5)))
b.append({"replaceAllText": {"containsText": {"text": "backup-deck slides 27–28 and 34–36", "matchCase": True},
                             "replaceText": "backup-deck slides 28–29 and 35–37 (slide 4 there is the 2026 coast preview)"}})
for old, new in [("(backup slides 27, 28, 34–36)", "(backup slides 28, 29, 35–37)"), ("28: tubes", "29: tubes"), ("27: pumped", "28: pumped"),
                 ("35: cost", "36: cost"), ("34–36: all aluminum", "35–37: all aluminum"), ("27–28: loads", "28–29: loads"),
                 ("(slide 26's regime)", "(slide 27's regime)"), ("deck slides 23–25 (glacier)", "deck slides 24–26 (glacier)")]:
    b.append({"replaceAllText": {"containsText": {"text": old, "matchCase": True}, "replaceText": new}})
json.dump(b, open("/home/claude/slides/kelvin/brief.json", "w"), ensure_ascii=False)
print(len(m), len(b))
