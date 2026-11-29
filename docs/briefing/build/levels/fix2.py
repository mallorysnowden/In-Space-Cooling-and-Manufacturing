"""V2 in-space slides, 29 Nov 2026: v2n drops the 'Structural role' row (the band covers it) and trims text;
v2i2 becomes high-spin only: a 7 x 4 table (one column per load, one cost-ratio row per launch price) plus a PL / HP legend."""
import json, sys
sys.path.insert(0, "/home/claude/slides"); sys.path.insert(0, "/home/claude/slides/versions")
from sb import Slide, E
from compact import compact
import build_space_summary as b

r = [{"deleteTableRow": {"tableObjectId": "v2n_tab", "cellLocation": {"rowIndex": 5, "columnIndex": 0}}},
     {"updatePageElementTransform": {"objectId": "v2n_band", "applyMode": "ABSOLUTE", "transform": {
         "scaleX": 1.8532, "scaleY": 52 * E / 3e6, "shearX": 0, "shearY": 0, "translateX": 3127075, "translateY": 276 * E, "unit": "EMU"}}},
     {"deleteObject": {"objectId": "v2i2_tab"}}]
V = b.v2i2()
key = lambda q: next(iter(q))
tabtxt = {(q["insertText"]["cellLocation"]["rowIndex"], q["insertText"]["cellLocation"]["columnIndex"]): q["insertText"]["text"]
          for q in V if key(q) == "insertText" and q["insertText"]["objectId"] == "v2i2_tab"}
cells = [[tabtxt[(i, j)] for j in range(4)] for i in range(7)]
s = Slide("v2i2_slide")
s.table("v2i2_tab", 36, 106, [176, 80, 80, 80], [22] * 7, cells, size=9.5, header_size=9.5)
s.shape("v2i2_leg", "TEXT_BOX", 36, 288, 648, 26)
r += s.reqs
for oid, y in (("v2i2_kill", 106), ("v2i2_val", 200)):
    r.append({"updatePageElementTransform": {"objectId": oid, "applyMode": "ABSOLUTE", "transform": {
        "scaleX": 220 * E / 3e6, "scaleY": 0.3641, "shearX": 0, "shearY": 0, "translateX": 464 * E, "translateY": y * E, "unit": "EMU"}}})
for q in V:
    k = key(q); oid = q[k].get("objectId")
    if oid == "v2i2_tab" and k not in ("updateParagraphStyle", "updateTableCellProperties"):
        continue
    if oid == "v2i2_leg" and k == "deleteText":
        continue
    r.append(q)
# after the render check: band and footnote moved down to clear the full-width legend
r += [b.box("v2i2_band", 36, 322, 648, 38.0), b.box("v2i2_foot", 36, 362, 626, 36)]
keep = {"v2n_cap", "v2n_band", "v2n_foot"}
for q in b.v2n():
    k = key(q); d = q[k]; oid = d.get("objectId")
    if oid in keep or (oid == "v2n_tab" and d.get("cellLocation", {}).get("rowIndex") == 0):
        r.append(q)
json.dump(compact(r), open("fix2.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(r), len(json.dumps(compact(r), ensure_ascii=False)))
