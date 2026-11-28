"""Apply fact-check rows #5-#15 (review/factcheck.md) to the in-space deep dives, regenerating only the changed elements from build_isd.py."""
import json, sys
sys.argv = ['x']
import importlib.util
spec = importlib.util.spec_from_file_location('b', '/home/claude/slides/briefing/build_isd.py')
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
CACHE = {}
def reqs(n):
    if n not in CACHE:
        CACHE[n] = b.clean(b.SLIDES[n]())
    return CACHE[n]
def cell(n, tab, r, c):
    loc = {"rowIndex": r, "columnIndex": c}
    out = [{"deleteText": {"objectId": tab, "cellLocation": loc, "textRange": {"type": "ALL"}}}]
    for q in reqs(n):
        k = next(iter(q))
        if k in ("insertText", "updateTextStyle", "updateParagraphStyle") and q[k]["objectId"] == tab and q[k].get("cellLocation") == loc:
            out.append(q)
    return out
def text(n, oid):
    out = [{"deleteText": {"objectId": oid, "textRange": {"type": "ALL"}}}]
    for q in reqs(n):
        k = next(iter(q))
        if k in ("insertText", "updateTextStyle", "updateParagraphStyle") and q[k]["objectId"] == oid and "cellLocation" not in q[k]:
            out.append(q)
    return out
def create(n, oid):
    out = []
    for q in reqs(n):
        k = next(iter(q)); v = q[k]
        if v.get("objectId") == oid and k != "deleteText":
            out.append(q)
    return out
def colw(n, tab):
    return [q for q in reqs(n) if "updateTableColumnProperties" in q and q["updateTableColumnProperties"]["objectId"] == tab]
def move(oid, dy):
    return {"updatePageElementTransform": {"objectId": oid, "applyMode": "RELATIVE", "transform": {
        "scaleX": 1, "scaleY": 1, "translateX": 0, "translateY": round(dy * 12700), "unit": "EMU"}}}
R = []
R += cell(1, "isd01_tab", 1, 5)
R += cell(3, "isd03_env", 0, 0) + text(3, "isd03_cal") + text(3, "isd03_foot")
R += text(4, "isd04_lim")
R += text(6, "isd06_txt")
R += cell(7, "isd07_be", 1, 1)
R += cell(8, "isd08_tab", 1, 0) + text(8, "isd08_nxt")
R += text(10, "isd10_title") + cell(10, "isd10_kill", 1, 0) + colw(10, "isd10_kill") + create(10, "isd10_kn")
R += [move("isd10_vcap", 8)] + [move(f"isd10_st{i}", 6) for i in range(4)] + [move(f"isd10_ar{i}", 6) for i in range(3)]
R += text(10, "isd10_trust")
for k, bb in enumerate(b.batches(R, 9000), 1):
    t = json.dumps(bb, separators=(',', ':'))
    open(f'/home/claude/slides/briefing/fix_{k}.json', 'w').write(t)
    print(k, len(bb), len(t))
