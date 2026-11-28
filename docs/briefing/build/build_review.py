"""Closing slide: what the overnight review fixed and what is left open. Plus guide-slide band/footnote fixes.
Writes review.json."""
import json
import sys

sys.path.insert(0, "/home/claude/slides")
from sb import Slide, replace_text

P = "rev"
reqs = [{"duplicateObject": {"objectId": "tpl_mfg", "objectIds": {
    "tpl_mfg": f"{P}_slide", "tplm_kicker": f"{P}_kicker", "tplm_title": f"{P}_title",
    "tplm_num": f"{P}_num", "tplm_foot": f"{P}_foot"}}}]
reqs += replace_text(f"{P}_kicker", "BRIEFING · WHAT THE OVERNIGHT REVIEW FOUND")
reqs += replace_text(f"{P}_title", "Four summary slides corrected in both decks; seven items left for you to decide")
reqs += replace_text(f"{P}_foot", "Independent fact-check of all 25 content slides against the repo: 1 high, 9 medium and 20 low findings, "
                     "all fixed here. Numbers matched the repo within rounding; findings were mostly labels and framing. "
                     "Details: docs/briefing/factcheck.md and the builder notes in the repo.")

fixed = ("Fixed in both decks (backup slides 27, 28, 35, 36)", [
    "27: pumped-loop MMOD penalty 15–23% (was ~20%); “no shared vapor space” replaces “no single point of failure” "
    "(rim coolant lines are shared); high spin 4.9–5.2 rpm.",
    "28: tubes “modeled” (flooding under spin is unmeasured); pumping head ~14 kPa, 0.6× an LHP wick; "
    "kill below ~1 kW, half the predicted 1.9 kW.",
    "35: cost 1.6–2.1×, or 1.9–2.6× with margin, which brackets 2.5× (wells 2.57×).",
    "36: Al wells fail only if fusion-welded (27 mm was the search cap; friction-stir ~22 mm passes); "
    "the glacier −17% comes from 6061, not line two; capex on toll extrusion."])
open_ = ("Open: decide, or fix in the repo", [
    "Kill-metric basis: the TEA divides our cost by the incumbent’s price (0.82, pass); cost ÷ cost is 0.86, which fails ≤ 0.85.",
    "Low spin is ~17% heavier, not 20%, without the 1.5 mm wall round-up (estimate); its $378 tube is not in factory_tea outputs.",
    "Market ramp gives 1.31 GW in orbit by 2035 vs ABI’s 1.54 GW (15% low).",
    "The index is costed on 6063; on 6061 the ice-bank ratio is 1.80× (vs 1.72×) while $/unit falls.",
    "Job shops do 7 of 8 ice-bank steps in the index; owning all: 1.78×; permafrost alone 10.7×.",
    "Stale notes: glacier fusion wall 5.3 mm (not 5.1); CO₂ ice bank 6.55 MPa (not ~8); NH₃ liquid density ~15% low.",
    "The backup deck’s $9.7k permafrost unit is not reproduced (case A: $11.0k)."])

s = Slide(f"{P}_slide")
for k, (x, fill, tcolor, (title, items)) in enumerate([(36, "ACCENT6", "ACCENT1", fixed), (366, "ACCENT5", "ACCENT2", open_)]):
    oid = f"{P}_c{k}"
    s.shape(oid, "ROUND_RECTANGLE", x, 108, 318, 244, fill=fill, valign="TOP")
    body = "\n".join(items)
    runs = [(title + "\n", {"bold": True, "size": 12, "color": tcolor}), (body, {})]
    s.fill_text(oid, runs, size=10, line_spacing=100)
    start = len((title + "\n").encode("utf-16-le")) // 2
    end = start + len(body.encode("utf-16-le")) // 2
    s.reqs.append({"createParagraphBullets": {"objectId": oid, "textRange": {"type": "FIXED_RANGE", "startIndex": start, "endIndex": end},
                                              "bulletPreset": "BULLET_DISC_CIRCLE_SQUARE"}})
    s.reqs.append({"updateParagraphStyle": {"objectId": oid, "textRange": {"type": "FIXED_RANGE", "startIndex": start, "endIndex": end},
                                            "style": {"spaceAbove": {"magnitude": 3, "unit": "PT"}}, "fields": "spaceAbove"}})
reqs += s.reqs
# final position set during the final ordering pass

# guide slide: lower the band, update band text and footnote
g = Slide("guide_slide")
reqs.append({"deleteObject": {"objectId": "guide_band"}})
g.text("guide_band2", 36, 312, 648, 40,
       [("Page 28 ", {"bold": True}),
        ("lists what the overnight review found: fixes already made to backup-deck slides 27, 28, 35 and 36, "
         "and the open items for you to decide.", {})], size=11.5, fill="ACCENT4", valign="MIDDLE", kind="ROUND_RECTANGLE")
reqs += g.reqs
reqs += replace_text("guide_foot", "Every number comes from the In-Space-Cooling-and-Manufacturing repo, branch work/integration "
                     "(space_tea, tea/space_radiators, factory_tea). Pages 3–4 and 15–17 are copies of backup-deck slides 27–28 and 34–36. "
                     "Per-slide sources, decisions and the fact-check: docs/briefing/ in that repo.")
json.dump(reqs, open("/home/claude/slides/briefing/review.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(reqs), len(json.dumps(reqs, ensure_ascii=False, separators=(",", ":"))))
