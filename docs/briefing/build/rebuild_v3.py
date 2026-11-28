"""Rebuild in place: delete each isdNN slide's body elements (keep kicker/title/num/foot) and recreate from build_isd.py."""
import json, sys
sys.argv = ['x']
import importlib.util
spec = importlib.util.spec_from_file_location('b', '/home/claude/slides/briefing/build_isd.py')
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
OLD = {1: "tab tcap in out fu", 2: "tab shared", 3: "env res cal", 4: "cap tab lim tn", 5: "tab note cap spin sn",
       6: "g1 g2 tab txt sum", 7: "cap tab alt be tax", 8: "tab nxt", 9: "in out be",
       10: "kill vcap st0 ar0 st1 ar1 st2 ar2 st3 trust kn"}
want = [int(a) for a in sys.argv_in] if False else None
for n in range(1, 11):
    sid = f"isd{n:02d}"
    reqs = [{"deleteObject": {"objectId": f"{sid}_{o}"}} for o in OLD[n].split()]
    reqs += [r for r in b.clean(b.SLIDES[n]()) if "duplicateObject" not in r]
    for k, bb in enumerate(b.batches(reqs, 9500), 1):
        t = json.dumps(bb, separators=(',', ':'))
        open(f'/home/claude/slides/briefing/rb{n:02d}_{k}.json', 'w').write(t)
        print(n, k, len(bb), len(t))
