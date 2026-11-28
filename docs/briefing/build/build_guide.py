"""Reading-guide slide (after the cover) for the briefing deck. Writes guide.json (request list)."""
import json
import sys

sys.path.insert(0, "/home/claude/slides")
from sb import Slide, replace_text

P = "guide"
reqs = [{"duplicateObject": {"objectId": "tpl_space", "objectIds": {
    "tpl_space": f"{P}_slide", "tpls_kicker": f"{P}_kicker", "tpls_title": f"{P}_title",
    "tpls_num": f"{P}_num", "tpls_foot": f"{P}_foot"}}}]
reqs += replace_text(f"{P}_kicker", "BRIEFING · HOW TO READ THIS DECK")
reqs += replace_text(f"{P}_title", "Read each summary, then its ten deep dives: about 90 seconds a slide")
reqs += replace_text(f"{P}_foot", "Every number comes from the In-Space-Cooling-and-Manufacturing repo, branch work/integration "
                     "(space_tea, tea/space_radiators, factory_tea). Pages 3–4 and 15–17 are copies of backup-deck slides 27–28 and 34–36. "
                     "Builder notes with sources per slide: slides/briefing/in_space_notes.md, manufacturing_notes.md.")

space = ["Scope: installed $/kW incl. launch, three anchor loads",
         "Architectures: what moves the ammonia",
         "Environment and radiator area per kW",
         "Spun-tube physics: flooding sets the spin",
         "Two spin designs side by side",
         "Mass and cost stack at 1 MW",
         "Launch price and the spin tax",
         "Assumptions register and sensitivity",
         "Business TEA: market, ramp, NPV",
         "How much to trust it; validation ladder"]
mfg = ["Scope: five products, index definition",
       "Trade 1: common vs unique",
       "Trade 2: material and wall thickness",
       "Trade 3: extrusion make vs buy",
       "Trade 4: NH₃ vs CO₂",
       "Trades 5–6: factory vs field, field welding",
       "Trade 6: technique per process step",
       "Factory cost build-up, pooling, FOAK",
       "Assumptions register and sensitivity",
       "Into the app TEAs; how much to trust it"]

s = Slide(f"{P}_slide")
LS = 118  # line spacing %
for k, (x, head, sub, items, first) in enumerate([
        (36, "In-space  ·  pages 3–14  ·  ~15 min", "Summaries: radiator trade (3); design, TEA, validation (4)", space, 5),
        (372, "Manufacturing  ·  pages 15–27  ·  ~15 min", "Summaries: trades (15); cost index (16); two lines (17)", mfg, 18)]):
    s.text(f"{P}_h{k}", x, 106, 312, 22, [(head, {"bold": True})], size=13, color_="ACCENT1")
    s.text(f"{P}_s{k}", x, 127, 312, 20, sub, size=10, color_="ACCENT3")
    s.text(f"{P}_n{k}", x, 148, 30, 150, "\n".join(str(first + i) for i in range(10)), size=10.5, color_="ACCENT1",
           align="END", line_spacing=LS)
    s.text(f"{P}_i{k}", x + 28, 148, 284, 150, "\n".join(items), size=10.5, line_spacing=LS)
s.text(f"{P}_band", 36, 304, 648, 44,
       [("Page 28 ", {"bold": True}),
        ("lists what the deep dives turned up: the fixes already made to backup-deck slides 27, 28 and 36, "
         "and the open discrepancies to decide on.", {})], size=11.5, fill="ACCENT4", valign="MIDDLE", kind="ROUND_RECTANGLE")
reqs += s.reqs
# guide goes right after the cover
reqs.append({"updateSlidesPosition": {"slideObjectIds": [f"{P}_slide"], "insertionIndex": 1}})
json.dump(reqs, open("/home/claude/slides/briefing/guide.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(reqs), len(json.dumps(reqs, ensure_ascii=False, separators=(",", ":"))))
