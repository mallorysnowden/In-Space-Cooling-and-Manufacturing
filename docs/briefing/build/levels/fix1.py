import json, sys
sys.path.insert(0, "/home/claude/slides"); sys.path.insert(0, "/home/claude/slides/versions")
from sb import Slide, E
from compact import compact
N="v2n"; r=[{"deleteObject":{"objectId":f"{N}_tab"}}]
s=Slide(f"{N}_slide")
rows=[["", "Spun thermosiphon", "Pumped NH₃ loop (ISS)", "Loop heat pipes"],
      ["Liquid moved by", "spin (2–5 rpm), no pumps", "pumps, accumulators", "capillary wicks"],
      ["Sealed units / MW", "~500–1,000 tubes", "8 valved zones", "~350 loops"],
      ["One debris hit", "1 tube vents (~0.1%)", "valves shut a zone (~12%)", "1 loop lost (~0.3%)"],
      ["Lost in 5 yr (P90)", "<1%", "~20%", "~2%"],
      ["Structural role", "tubes are the spokes", "hinged wings, flex hoses", "hinged wings"],
      ["Installed, $500/kg", "~$4,000/kW", "~$5,000/kW", "~$7,000/kW"]]
s.table(f"{N}_tab",250,106,[88,118,124,104],[22]*7,rows,size=8.5,header_size=8.5,fills={(k,1):"ACCENT4" for k in range(1,7)})
r+=s.reqs
r.append({"updateTextStyle":{"objectId":f"{N}_tab","cellLocation":{"rowIndex":6,"columnIndex":1},"textRange":{"type":"ALL"},"style":{"bold":True},"fields":"bold"}})
p1="Dual purpose: "; t1="the tubes already run hub to rim in tension, so they can double as the spokes. The model credits only lighter spin-stiffened panels (~0.75 kg/kW); dropping a separate spoke truss would be extra.\n"
p2="Fails quietly: "; t2="every tube is sealed, so a micrometeoroid hole vents ~0.1 kg of ammonia and the rest keep working. No valves or leak isolation."
txt=p1+t1+p2+t2
r+=[{"deleteText":{"objectId":f"{N}_band","textRange":{"type":"ALL"}}},
    {"insertText":{"objectId":f"{N}_band","text":txt,"insertionIndex":0}},
    {"updateTextStyle":{"objectId":f"{N}_band","textRange":{"type":"ALL"},"style":{"fontSize":{"magnitude":8.5,"unit":"PT"},"bold":False},"fields":"fontSize,bold"}},
    {"updateTextStyle":{"objectId":f"{N}_band","textRange":{"type":"FIXED_RANGE","startIndex":0,"endIndex":len(p1)},"style":{"bold":True},"fields":"bold"}},
    {"updateTextStyle":{"objectId":f"{N}_band","textRange":{"type":"FIXED_RANGE","startIndex":len(p1+t1),"endIndex":len(p1+t1+p2)},"style":{"bold":True},"fields":"bold"}},
    {"updateParagraphStyle":{"objectId":f"{N}_band","textRange":{"type":"ALL"},"style":{"spaceAbove":{"magnitude":3,"unit":"PT"},"lineSpacing":105,"alignment":"START"},"fields":"spaceAbove,lineSpacing,alignment"}},
    {"updatePageElementTransform":{"objectId":f"{N}_band","applyMode":"ABSOLUTE","transform":{"scaleX":434*E/3e6,"scaleY":66*E/3e6,"shearX":0,"shearY":0,"translateX":250*E,"translateY":288*E,"unit":"EMU"}}}]
# slide 12 table: smaller type, wider label column, shorter labels
t="v2i2_tab"
for rr in range(8):
    for c in range(3):
        r.append({"updateTextStyle":{"objectId":t,"cellLocation":{"rowIndex":rr,"columnIndex":c},"textRange":{"type":"ALL"},"style":{"fontSize":{"magnitude":9.5,"unit":"PT"}},"fields":"fontSize"}})
for c,w in enumerate([206,120,120]):
    r.append({"updateTableColumnProperties":{"objectId":t,"columnIndices":[c],"tableColumnProperties":{"columnWidth":{"magnitude":w*E,"unit":"EMU"}},"fields":"columnWidth"}})
rat=lambda a,b:{"replaceAllText":{"containsText":{"text":a,"matchCase":True},"replaceText":b,"pageObjectIds":["v2i2_slide"]}}
r+=[rat("÷ best alternative, 1 MW, $100 / $500","÷ best alt., 1 MW, $100 / $500 per kg"),
    rat("÷ best alternative, $100/kg, 100 kW → 1 MW","÷ best alt., $100/kg, 100 kW → 1 MW"),
    {"updateTextStyle":{"objectId":"v2i2_band","textRange":{"type":"ALL"},"style":{"fontSize":{"magnitude":9.5,"unit":"PT"}},"fields":"fontSize"}},
    {"updatePageElementTransform":{"objectId":"v2i2_band","applyMode":"ABSOLUTE","transform":{"scaleX":2.7432,"scaleY":38*E/3e6,"shearX":0,"shearY":0,"translateX":36*E,"translateY":318*E,"unit":"EMU"}}}]
json.dump(compact(r),open("fix1.json","w"),ensure_ascii=False,separators=(",",":"))
print(len(r))
