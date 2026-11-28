import json, sys
sys.path.insert(0, "/home/claude/slides")
from sb import Slide, E

def table(oid, page, x, y, colw, rowh, cells, size, hsize, fills=None, style_only=False):
    R, C = len(cells), len(cells[0])
    q = []
    if not style_only:
        q.append({"createTable": {"objectId": oid, "rows": R, "columns": C, "elementProperties": {"pageObjectId": page,
              "size": {"width": {"magnitude": round(sum(colw) * E), "unit": "EMU"}, "height": {"magnitude": round(sum(rowh) * E), "unit": "EMU"}},
              "transform": {"scaleX": 1, "scaleY": 1, "translateX": round(x * E), "translateY": round(y * E), "unit": "EMU"}}}})
        byw = {}
        for i, w in enumerate(colw): byw.setdefault(w, []).append(i)
        for w, idx in byw.items():
            q.append({"updateTableColumnProperties": {"objectId": oid, "columnIndices": idx, "tableColumnProperties": {"columnWidth": {"magnitude": round(w * E), "unit": "EMU"}}, "fields": "columnWidth"}})
        byh = {}
        for i, h in enumerate(rowh): byh.setdefault(h, []).append(i)
        for h, idx in byh.items():
            q.append({"updateTableRowProperties": {"objectId": oid, "rowIndices": idx, "tableRowProperties": {"minRowHeight": {"magnitude": round(h * E), "unit": "EMU"}}, "fields": "minRowHeight"}})
        def fill(r, c, rs, cs, col, extra=None):
            props = {"tableCellBackgroundFill": {"solidFill": {"color": {"themeColor": col}}}}
            f = "tableCellBackgroundFill.solidFill.color"
            if extra: props["contentAlignment"] = "MIDDLE"; f += ",contentAlignment"
            return {"updateTableCellProperties": {"objectId": oid, "tableRange": {"location": {"rowIndex": r, "columnIndex": c}, "rowSpan": rs, "columnSpan": cs}, "tableCellProperties": props, "fields": f}}
        q.append(fill(0, 0, R, C, "LIGHT1", True)); q.append(fill(0, 0, 1, C, "DARK2"))
        for (r, c), col in (fills or {}).items(): q.append(fill(r, c, 1, 1, col))
        q.append({"updateTableBorderProperties": {"objectId": oid, "tableRange": {"location": {"rowIndex": 0, "columnIndex": 0}, "rowSpan": R, "columnSpan": C}, "borderPosition": "ALL",
                  "tableBorderProperties": {"tableBorderFill": {"solidFill": {"color": {"rgbColor": {"red": 0.835, "green": 0.855, "blue": 0.875}}}}, "weight": {"magnitude": 0.75, "unit": "PT"}, "dashStyle": "SOLID"}, "fields": "tableBorderFill,weight,dashStyle"}})
        for r, row in enumerate(cells):
            for c, v in enumerate(row):
                q.append({"insertText": {"objectId": oid, "cellLocation": {"rowIndex": r, "columnIndex": c}, "text": v, "insertionIndex": 0}})
    for r, row in enumerate(cells):
        for c, v in enumerate(row):
            st = {"fontSize": {"magnitude": hsize if r == 0 else size, "unit": "PT"}, "bold": r == 0 or c == 0}
            f = "fontSize,bold"
            if r == 0: st["foregroundColor"] = {"opaqueColor": {"themeColor": "LIGHT1"}}; f += ",foregroundColor"
            q.append({"updateTextStyle": {"objectId": oid, "cellLocation": {"rowIndex": r, "columnIndex": c}, "textRange": {"type": "ALL"}, "style": st, "fields": f}})
    return q

def compact(reqs):
    out = []
    for q in reqs:
        if "updateParagraphStyle" in q and q["updateParagraphStyle"]["style"] == {"alignment": "START"}: continue
        u = q.get("updateTextStyle")
        if u and "fontFamily" in u["style"]:
            u["style"].pop("fontFamily"); u["fields"] = u["fields"].replace("fontFamily,", "").replace(",fontFamily", "")
        out.append(q)
    return out
