"""29 Nov 2026, follow-up on v2i2: header says the spin range ("High spin (4–6 rpm)"); a merged row 4 states what the ratio
rows divide (thermosiphon installed $/kW ÷ best alternative's, hardware + launch); launch rows relabeled "$X/kg launch";
legend, band and footnote moved down to fit. Text comes from build_space_summary.v2i2(). Applied by hand on 29 Nov."""
import sys
sys.path.insert(0, "/home/claude/slides")
import build_space_summary as b
r = [{"insertTableRows": {"tableObjectId": "v2i2_tab", "cellLocation": {"rowIndex": 3, "columnIndex": 0}, "insertBelow": True, "number": 1}},
     {"mergeTableCells": {"objectId": "v2i2_tab", "tableRange": {"location": {"rowIndex": 4, "columnIndex": 0}, "rowSpan": 1, "columnSpan": 4}}},
     b.box("v2i2_leg", 36, 314, 648, 15), b.box("v2i2_band", 36, 330, 648, 34), b.box("v2i2_foot", 36, 368, 626, 24)]
r += [q for q in b.v2i2() if not (next(iter(q)) == "deleteText" and q["deleteText"].get("cellLocation") == {"rowIndex": 4, "columnIndex": 0})]
