"""Tiny request builder for Google Slides batchUpdate, in points, using the deck's theme colors."""
from __future__ import annotations

E = 12700  # EMU per pt


def _dim(w, h):
    return {"width": {"magnitude": round(w * E), "unit": "EMU"}, "height": {"magnitude": round(h * E), "unit": "EMU"}}


def _xf(x, y):
    return {"scaleX": 1, "scaleY": 1, "translateX": round(x * E), "translateY": round(y * E), "unit": "EMU"}


def color(c):
    """Theme color name (e.g. 'ACCENT1') or '#rrggbb'."""
    if c.startswith("#"):
        r, g, b = (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
        return {"rgbColor": {"red": r, "green": g, "blue": b}}
    return {"themeColor": c}


def fg(c):
    return {"opaqueColor": color(c)}


class Slide:
    def __init__(self, page_id: str):
        self.page = page_id
        self.reqs: list[dict] = []

    # ---- primitives -------------------------------------------------------------------------
    def shape(self, oid, kind, x, y, w, h, fill=None, valign=None):
        self.reqs.append({"createShape": {"objectId": oid, "shapeType": kind, "elementProperties": {
            "pageObjectId": self.page, "size": _dim(w, h), "transform": _xf(x, y)}}})
        props, fields = {"outline": {"propertyState": "NOT_RENDERED"}}, ["outline.propertyState"]
        if fill:
            props["shapeBackgroundFill"] = {"solidFill": {"color": color(fill), "alpha": 1}}
            fields.append("shapeBackgroundFill.solidFill.color")
            fields.append("shapeBackgroundFill.solidFill.alpha")
        else:
            props["shapeBackgroundFill"] = {"propertyState": "NOT_RENDERED"}
            fields.append("shapeBackgroundFill.propertyState")
        if valign:
            props["contentAlignment"] = valign
            fields.append("contentAlignment")
        self.reqs.append({"updateShapeProperties": {"objectId": oid, "shapeProperties": props, "fields": ",".join(fields)}})
        return oid

    def text(self, oid, x, y, w, h, runs, size=12, color_="DARK1", align="START", valign="TOP", fill=None,
             kind="TEXT_BOX", line_spacing=None, inset=None):
        """runs: str or list of (text, {"bold":bool,"size":pt,"color":c}) tuples."""
        self.shape(oid, kind, x, y, w, h, fill=fill, valign=valign)
        self.fill_text(oid, runs, size=size, color_=color_, align=align, line_spacing=line_spacing)
        return oid

    def fill_text(self, oid, runs, size=12, color_="DARK1", align="START", line_spacing=None, cell=None):
        if isinstance(runs, str):
            runs = [(runs, {})]
        full = "".join(t for t, _ in runs)
        loc = {"cellLocation": cell} if cell else {}
        base_bold = False
        if len(runs) == 1 and set(runs[0][1]) <= {"bold"}:
            base_bold = bool(runs[0][1].get("bold"))
            runs = [(runs[0][0], {})]
        self.reqs.append({"insertText": {"objectId": oid, **loc, "text": full, "insertionIndex": 0}})
        self.reqs.append({"updateTextStyle": {"objectId": oid, **loc, "textRange": {"type": "ALL"},
                                              "style": {"fontFamily": "Arial", "fontSize": {"magnitude": size, "unit": "PT"},
                                                        "bold": base_bold, **({} if color_ == "DARK1" else {"foregroundColor": fg(color_)})},
                                              "fields": "fontFamily,fontSize,bold" + ("" if color_ == "DARK1" else ",foregroundColor")}})
        i = 0
        for t, st in runs:
            n = len(t.encode("utf-16-le")) // 2
            if st and n:
                style, fields = {}, []
                if "bold" in st:
                    style["bold"] = st["bold"]; fields.append("bold")
                if "size" in st:
                    style["fontSize"] = {"magnitude": st["size"], "unit": "PT"}; fields.append("fontSize")
                if "color" in st:
                    style["foregroundColor"] = fg(st["color"]); fields.append("foregroundColor")
                self.reqs.append({"updateTextStyle": {"objectId": oid, **loc, "textRange": {"type": "FIXED_RANGE", "startIndex": i, "endIndex": i + n},
                                                      "style": style, "fields": ",".join(fields)}})
            i += n
        if cell and align == "START" and not line_spacing:
            return  # table cells default to START
        pstyle, pfields = {"alignment": align}, ["alignment"]
        if line_spacing:
            pstyle["lineSpacing"] = line_spacing; pfields.append("lineSpacing")
        self.reqs.append({"updateParagraphStyle": {"objectId": oid, **loc, "textRange": {"type": "ALL"},
                                                   "style": pstyle, "fields": ",".join(pfields)}})

    def line(self, oid, x1, y1, x2, y2, color_="ACCENT3", weight=1.0, dash="SOLID", end_arrow="NONE"):
        w, h = abs(x2 - x1), abs(y2 - y1)
        self.reqs.append({"createLine": {"objectId": oid, "category": "STRAIGHT", "elementProperties": {
            "pageObjectId": self.page, "size": _dim(max(w, 0.01), max(h, 0.01)), "transform": _xf(min(x1, x2), min(y1, y2))}}})
        self.reqs.append({"updateLineProperties": {"objectId": oid, "lineProperties": {
            "lineFill": {"solidFill": {"color": color(color_)}}, "weight": {"magnitude": weight, "unit": "PT"},
            "dashStyle": dash, "endArrow": end_arrow}, "fields": "lineFill,weight,dashStyle,endArrow"}})

    def table(self, oid, x, y, col_w, row_h, cells, header_fill="DARK2", header_color="LIGHT1", size=10,
              header_size=11, label_bold=True, fills=None, border="#D5DADF", valign="MIDDLE"):
        rows, cols = len(cells), len(cells[0])
        self.reqs.append({"createTable": {"objectId": oid, "rows": rows, "columns": cols, "elementProperties": {
            "pageObjectId": self.page, "size": _dim(sum(col_w), sum(row_h)), "transform": _xf(x, y)}}})
        for c, w in enumerate(col_w):
            self.reqs.append({"updateTableColumnProperties": {"objectId": oid, "columnIndices": [c],
                                                              "tableColumnProperties": {"columnWidth": {"magnitude": round(w * E), "unit": "EMU"}},
                                                              "fields": "columnWidth"}})
        for r, h in enumerate(row_h):
            self.reqs.append({"updateTableRowProperties": {"objectId": oid, "rowIndices": [r],
                                                           "tableRowProperties": {"minRowHeight": {"magnitude": round(h * E), "unit": "EMU"}},
                                                           "fields": "minRowHeight"}})
        # all cells white, then header fill, then highlight fills
        self.reqs.append({"updateTableCellProperties": {"objectId": oid, "tableRange": {"location": {"rowIndex": 0, "columnIndex": 0}, "rowSpan": rows, "columnSpan": cols},
                                                        "tableCellProperties": {"tableCellBackgroundFill": {"solidFill": {"color": color("LIGHT1")}}, "contentAlignment": valign},
                                                        "fields": "tableCellBackgroundFill.solidFill.color,contentAlignment"}})
        self.reqs.append({"updateTableCellProperties": {"objectId": oid, "tableRange": {"location": {"rowIndex": 0, "columnIndex": 0}, "rowSpan": 1, "columnSpan": cols},
                                                        "tableCellProperties": {"tableCellBackgroundFill": {"solidFill": {"color": color(header_fill)}}},
                                                        "fields": "tableCellBackgroundFill.solidFill.color"}})
        for (r, c), f in (fills or {}).items():
            self.reqs.append({"updateTableCellProperties": {"objectId": oid, "tableRange": {"location": {"rowIndex": r, "columnIndex": c}, "rowSpan": 1, "columnSpan": 1},
                                                            "tableCellProperties": {"tableCellBackgroundFill": {"solidFill": {"color": color(f)}}},
                                                            "fields": "tableCellBackgroundFill.solidFill.color"}})
        if border:
            self.reqs.append({"updateTableBorderProperties": {"objectId": oid, "tableRange": {"location": {"rowIndex": 0, "columnIndex": 0}, "rowSpan": rows, "columnSpan": cols},
                                                              "borderPosition": "ALL",
                                                              "tableBorderProperties": {"tableBorderFill": {"solidFill": {"color": color(border)}},
                                                                                        "weight": {"magnitude": 0.75, "unit": "PT"}, "dashStyle": "SOLID"},
                                                              "fields": "tableBorderFill,weight,dashStyle"}})
        for r, row in enumerate(cells):
            for c, val in enumerate(row):
                if val == "" or val is None:
                    continue
                if r == 0:
                    self.fill_text(oid, [(val, {"bold": True})], size=header_size, color_=header_color, cell={"rowIndex": r, "columnIndex": c})
                elif c == 0 and label_bold:
                    self.fill_text(oid, [(val, {"bold": True})], size=size, cell={"rowIndex": r, "columnIndex": c})
                else:
                    self.fill_text(oid, val, size=size, cell={"rowIndex": r, "columnIndex": c})


def replace_text(oid, new_text):
    """Replace all text in an existing box; the new text keeps the box's first-run style."""
    return [{"deleteText": {"objectId": oid, "textRange": {"type": "ALL"}}},
            {"insertText": {"objectId": oid, "text": new_text, "insertionIndex": 0}}]
