"""29 Nov 2026, v2i2: row 3 "Gravity from spin, hub / rim" (a_inboard_g / a_rim_g, high spin, $500/kg) inserted below the
dimensions row; legend moved under the cards in the right column; band shortened to one line; footnote moved down.
Text comes from build_space_summary.v2i2(). Applied by hand on 29 Nov."""
import sys
sys.path.insert(0, "/home/claude/slides")
import build_space_summary as b
r = [{"insertTableRows": {"tableObjectId": "v2i2_tab", "cellLocation": {"rowIndex": 2, "columnIndex": 0}, "insertBelow": True, "number": 1}},
     b.box("v2i2_leg", 464, 292, 220, 48), b.box("v2i2_band", 36, 342, 648, 24), b.box("v2i2_foot", 36, 370, 626, 24)]
r += [q for q in b.v2i2() if not (next(iter(q)) == "deleteText" and q["deleteText"].get("cellLocation", {}).get("rowIndex") == 3)]
