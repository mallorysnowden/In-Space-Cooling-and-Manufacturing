"""29 Nov 2026: comparison deck, version 2 (intermediate), two short in-space pages copied from the deep dive
(briefing pages 5b '1 MW layout' and 5c 'Stowing for launch'). Same pictures (already link-shared Drive PNGs), far less text.
Each page starts as a duplicate of v2i2_slide (kicker, title, page number, footnote kept; the rest deleted)."""
import json, sys
sys.path.insert(0, "/home/claude/slides")
from sb import Slide, E

U = "https://drive.google.com/uc?export=download&id="
IMG = {"sun": "1zOru6my-ulT3WfhJCvogfBqnQtlyYHlL", "side": "1JbIYw59PtT7SEffkcILS3ShsHUN-XGGw", "xsec": "1-N1KstCG8I8C4XcSb_iEOG-HbYgUNGKE",
       "iso": "1OQ4efUEn1vVjYRtW31K7W_zG3RIw6Ct3", "iso_pv": "1lFdI5ViX6_u7YRUutGBHMUF6CPBi2ApK", "fold": "1fOZma80L_mBRzyou7e9ybdEPl1Lj9tR2",
       "f9": "1UWdioOOKNRmhpl8LXUFH5q4yGa7K5pbD", "tr": "1FtQ0eMM9RnxNavkQkCrMgZpEZmE9-95W", "ng": "1CV2vT5Wg74fo1jY62LbN32Myc49fA87v",
       "ss": "16G-fcBs8XKga7XwrKNDIHbMxxfNPXWLc"}
r = []


def dup(n):
    r.append({"duplicateObject": {"objectId": "v2i2_slide", "objectIds": {
        "v2i2_slide": f"{n}_slide", "v2i2_kicker": f"{n}_kicker", "v2i2_title": f"{n}_title", "v2i2_num": f"{n}_num", "v2i2_foot": f"{n}_foot",
        "v2i2_tab": f"{n}_x1", "v2i2_kill": f"{n}_x2", "v2i2_val": f"{n}_x3", "v2i2_band": f"{n}_x4", "v2i2_leg": f"{n}_x5"}}})
    r.extend({"deleteObject": {"objectId": f"{n}_x{k}"}} for k in range(1, 6))


def rat(page, a, b):
    r.append({"replaceAllText": {"containsText": {"text": a, "matchCase": True}, "replaceText": b, "pageObjectIds": [page]}})


def img(page, oid, key, x, y, w, h):
    r.append({"createImage": {"objectId": oid, "url": U + IMG[key], "elementProperties": {"pageObjectId": page,
              "size": {"width": {"magnitude": round(w * E), "unit": "EMU"}, "height": {"magnitude": round(h * E), "unit": "EMU"}},
              "transform": {"scaleX": 1, "scaleY": 1, "translateX": round(x * E), "translateY": round(y * E), "unit": "EMU"}}}})


KICK = "IN-SPACE · DESIGN, BUSINESS CASE AND VALIDATION"
TITLE = "High spin with the hub sized per load beats the best alternative in 8 of 9 cases and pays back"
FOOT = ("Own analysis (space_tea, tea/space_radiators). Chips cooled directly; racks on the rim; hub optimized per load. Flooding: Kutateladze "
        "and Wallis, g → ω²r, 60% of the limit. Market: ABI Research (1.54 GW in orbit by 2035).")

# ---------------- layout page
N = "v2l"; P = f"{N}_slide"
dup(N)
rat(P, KICK, "IN-SPACE · 1 MW LAYOUT")
rat(P, TITLE, "1 MW: 3 vanes, 9 m hub frame, ~20 m rim")
rat(P, FOOT, "1 MW, high spin, $500/kg launch (space_tea). The solar array (~3,500 m²) is not in the cost model.")
s = Slide(P)
W, H = 208.63, 115.98           # deep-dive image size, pt
X = [36, 255.69, 475.37]
for k, (cap, key, x, y) in enumerate([("View from the Sun", "sun", X[0], 74), ("One vane, side on", "side", X[1], 74),
                                      ("Tube cross-section", "xsec", X[2], 74), ("3D", "iso", X[0], 211.8),
                                      ("3D with the solar array", "iso_pv", X[1], 211.8)], start=1):
    s.text(f"{N}_k{k}", x, y, W, 16, [(cap, {"bold": True})], size=9.5)
    img(P, f"{N}_p{k}", key, x, y + 20.5, W, H)
s.text(f"{N}_txt", X[2], 216, W, 128, [("Sealed tubes: ", {"bold": True}), ("each boils at the rim and radiates along the vane.\n", {}),
                                       ("Winged tube: ", {"bold": True}), ("extruded tube, thin fin welded on.\n", {}),
                                       ("Solar array: ", {"bold": True}), ("a ring outside the rim, so the vanes keep their view of cold space.", {})],
       size=10, line_spacing=115)
s.reqs.append({"updateParagraphStyle": {"objectId": f"{N}_txt", "textRange": {"type": "ALL"}, "style": {"spaceBelow": {"magnitude": 6, "unit": "PT"}},
                                        "fields": "spaceBelow"}})
r += s.reqs

# ---------------- stowage page
N = "v2s"; P = f"{N}_slide"
dup(N)
rat(P, KICK, "IN-SPACE · STOWING FOR LAUNCH")
rat(P, TITLE, "Folded 1 MW stack (~15 m) fits three rockets")
rat(P, FOOT, "Packaging concept, not a design. Fairing sizes from launch-provider guides; nose shapes approximate.")
s = Slide(P)
s.text(f"{N}_cap1", 36, 69.3, 648, 16, [("Each vane folds like an accordion, parallel to its sealed tubes", {"bold": True})], size=9.5)
img(P, f"{N}_fold", "fold", 36, 89, 648, 82.8)
s.text(f"{N}_cap2", 36, 175, 648, 16, [("In each fairing, to one scale", {"bold": True}), (" (orange dots: top of the stack)", {})], size=9.5)
VX = [36, 199.4, 362.8, 526.2]
txt = [("Falcon 9", [("Standard fairing: too short.\n", {}), ("Extended: fits", {"bold": True}), (", mass marginal.", {})]),
       ("Terran R", [("Usable height not yet published.", {})]),
       ("New Glenn", [("Fits", {"bold": True}), (", mass to spare.", {})]),
       ("Starship", [("Fits.", {"bold": True})])]
for k, (key, (name, body)) in enumerate(zip(("f9", "tr", "ng", "ss"), txt), start=1):
    img(P, f"{N}_v{k}", key, VX[k - 1], 195, 66.92, 161.18)
    s.text(f"{N}_t{k}", VX[k - 1] + 70, 205, 90, 80, [(name + "\n", {"bold": True, "size": 10.5})] + body, size=9.5)
r += s.reqs

# ---------------- order and divider
r += [{"updateSlidesPosition": {"slideObjectIds": ["v2l_slide"], "insertionIndex": 12}},
      {"updateSlidesPosition": {"slideObjectIds": ["v2s_slide"], "insertionIndex": 13}}]
rat("div2_slide", "In-space: 2 slides", "In-space: 4 slides")
rat("div2_slide", "The same numbers, condensed: each slide merges two of version 1.",
    "The same numbers, condensed; the two extra in-space pages summarize the deep dive's layout and stowage.")
json.dump(r, open("v2_layout_stow.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(r), len(json.dumps(r, ensure_ascii=False)))
