import json
S="jsd05d_slide"; T="jsd05d_tab"
R=[{"duplicateObject":{"objectId":"jsd10b_slide","objectIds":{"jsd10b_slide":S,"jsd10b_kicker":"jsd05d_kicker","jsd10b_title":"jsd05d_title","jsd10b_foot":"jsd05d_foot","jsd10b_num":"jsd05d_num","jsd10b_tab":"jsd05d_x1","jsd10b_band":"jsd05d_x2"}}},
   {"deleteObject":{"objectId":"jsd05d_x1"}},{"deleteObject":{"objectId":"jsd05d_x2"}},
   {"updateSlidesPosition":{"slideObjectIds":[S],"insertionIndex":11}}]
def rep(a,b): R.append({"replaceAllText":{"containsText":{"text":a,"matchCase":True},"replaceText":b,"pageObjectIds":[S]}})
rep("IN-SPACE DEEP DIVE · 10b/10 · WHOLE-TUBE RADIATOR RISKS","IN-SPACE DEEP DIVE · 5d/10 · DEPLOYMENT AND SPIN")
rep("The whole tube radiates evenly at full power; part load and cold starts carry the risk","Rim thrusters spin it up; spin tensions the vanes but can't unfold or stiffen them")
rep("Side calculations for this page only (1 MW high spin: 67.5 °C, 1.1 kW per tube, 3.8 rpm), using space_tea's ammonia properties (props.py), flooding limit (envelope.py) and view-factor method (viewfactor.py). Part-load temperatures are rough (rotation-averaged Earth heat, fins ignored). Models unchanged.",
    "Own estimates for the 1 MW high-spin design (22.5 t, half on the 20.9 m rim, 3.8 rpm): spin inertia ~6.4 million kg·m², hydrazine 220 s, electric 1,500 s. The model today has two hydrazine spin-ups (107.5 kg) and 0.5% of mass for spin control; no Sun-tracking propellant or deployment mast. Models unchanged.")
hdr=["What spins it up","Spin-up time","Propellant per spin-up","Verdict"]
rows=[("Hydrazine thrusters on the rim (4 × 22 N)","~23 min","~55 kg","Simple; the model's assumption"),
      ("Electric thrusters on the rim, own solar power","7 h at 100 kW; 1.5 days at 20 kW","~8 kg xenon or krypton","Least propellant; arrays first"),
      ("Reaction wheels or control moment gyros","–","–","No: ~500 ISS-size gyros"),
      ("Magnetic torquers","years","–","Fine trim only"),
      ("Spun by the upper stage before release","–","–","No: stowed it would need ~900 rpm")]
W=[2450000,1900000,1500000,2379600]
R.append({"createTable":{"objectId":T,"elementProperties":{"pageObjectId":S,"size":{"width":{"magnitude":8229600,"unit":"EMU"},"height":{"magnitude":1300000,"unit":"EMU"}},"transform":{"scaleX":1,"scaleY":1,"translateX":457200,"translateY":1330000,"unit":"EMU"}},"rows":6,"columns":4}})
for c,w in enumerate(W): R.append({"updateTableColumnProperties":{"objectId":T,"columnIndices":[c],"tableColumnProperties":{"columnWidth":{"magnitude":w,"unit":"EMU"}},"fields":"columnWidth"}})
R.append({"updateTableRowProperties":{"objectId":T,"rowIndices":list(range(6)),"tableRowProperties":{"minRowHeight":{"magnitude":180000,"unit":"EMU"}},"fields":"minRowHeight"}})
for ri,row in enumerate([hdr]+[list(r) for r in rows]):
    for ci,txt in enumerate(row):
        loc={"rowIndex":ri,"columnIndex":ci}
        R.append({"insertText":{"objectId":T,"cellLocation":loc,"text":txt}})
        if ri==0: col,bold,fill="LIGHT1",True,"DARK2"
        else:
            col,bold,fill="DARK1",ci==0,"LIGHT1"
            if ci==3 and ri in (1,2): col,bold,fill="ACCENT1",True,"ACCENT4"
        R.append({"updateTextStyle":{"objectId":T,"cellLocation":loc,"textRange":{"type":"ALL"},"style":{"fontFamily":"Arial","fontSize":{"magnitude":8.5 if ri else 9,"unit":"PT"},"bold":bold,"foregroundColor":{"opaqueColor":{"themeColor":col}}},"fields":"fontFamily,fontSize,bold,foregroundColor"}})
        R.append({"updateTableCellProperties":{"objectId":T,"tableRange":{"location":loc,"rowSpan":1,"columnSpan":1},"tableCellProperties":{"tableCellBackgroundFill":{"solidFill":{"color":{"themeColor":fill}}},"contentAlignment":"MIDDLE"},"fields":"tableCellBackgroundFill.solidFill.color,contentAlignment"}})
cards=[("Keeping the axis on the Sun (not in the model)",
        "The Sun drifts ~1° a day; turning 2.6 million N·m·s of spin to follow it takes ~0.5 N·m, all the time (gravity adds a similar amount when the Sun is off the orbit's pole). Electric thrusters on the rim: ~25 mN, ~50 kg a year. Hydrazine: ~350 kg a year. Magnetic torquers would need ~17,000 A·m².","ACCENT5"),
       ("What spin does, and doesn't",
        "Does: pulls the tubes and hub frame into tension (~55 N per tube, ~3% of the pressure stress), helps swing the stacks out, can spin-deploy the solar ring. Doesn't: unfold the vanes along the axis (a mast must), stiffen them along the axis, or give more than a soft ~once-per-turn sway (~0.06 Hz).","ACCENT4"),
       ("Sequence",
        "1 Separate, steady, point the axis at the Sun. 2 Booms swing the stacks out to 9 m. 3 Mast unfolds the vanes to 36.6 m; latch. 4 Deploy the solar ring. 5 Spin up; damp wobble, trim balance. 6 Ramp compute slowly. Until then the vanes run cold: first start is the frozen-restart case.","ACCENT4")]
CW=2680000; GAP=94800
for k,(h,b,fill) in enumerate(cards):
    oid=f"jsd05d_c{k+1}"; x=457200+k*(CW+GAP)
    R.append({"createShape":{"objectId":oid,"shapeType":"RECTANGLE","elementProperties":{"pageObjectId":S,"size":{"width":{"magnitude":CW,"unit":"EMU"},"height":{"magnitude":1480000,"unit":"EMU"}},"transform":{"scaleX":1,"scaleY":1,"translateX":x,"translateY":2990000,"unit":"EMU"}}}})
    R.append({"updateShapeProperties":{"objectId":oid,"shapeProperties":{"shapeBackgroundFill":{"solidFill":{"color":{"themeColor":fill}}},"outline":{"propertyState":"NOT_RENDERED"},"contentAlignment":"TOP"},"fields":"shapeBackgroundFill.solidFill.color,outline.propertyState,contentAlignment"}})
    txt=h+"\n"+b
    R.append({"insertText":{"objectId":oid,"text":txt}})
    R.append({"updateTextStyle":{"objectId":oid,"textRange":{"type":"ALL"},"style":{"fontFamily":"Arial","fontSize":{"magnitude":8.5,"unit":"PT"},"bold":False,"foregroundColor":{"opaqueColor":{"themeColor":"DARK1"}}},"fields":"fontFamily,fontSize,bold,foregroundColor"}})
    R.append({"updateTextStyle":{"objectId":oid,"textRange":{"type":"FIXED_RANGE","startIndex":0,"endIndex":len(h)},"style":{"bold":True,"fontSize":{"magnitude":9.5,"unit":"PT"}},"fields":"bold,fontSize"}})
    R.append({"updateParagraphStyle":{"objectId":oid,"textRange":{"type":"ALL"},"style":{"alignment":"START","spaceBelow":{"magnitude":3,"unit":"PT"}},"fields":"alignment,spaceBelow"}})
    # bold "Does:" / "Doesn't:" and step numbers
    if k==1:
        for w in ("Does:","Doesn't:"):
            i=txt.index(w); R.append({"updateTextStyle":{"objectId":oid,"textRange":{"type":"FIXED_RANGE","startIndex":i,"endIndex":i+len(w)},"style":{"bold":True},"fields":"bold"}})
    if k==2:
        for n in "123456":
            i=txt.index(n+" ",len(h)); R.append({"updateTextStyle":{"objectId":oid,"textRange":{"type":"FIXED_RANGE","startIndex":i,"endIndex":i+1},"style":{"bold":True,"foregroundColor":{"opaqueColor":{"themeColor":"ACCENT1"}}},"fields":"bold,foregroundColor"}})
json.dump(R,open('req.json','w'),ensure_ascii=False); print(len(R),len(json.dumps(R,ensure_ascii=False)))
