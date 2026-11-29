"""29 Nov 2026: in-space summary slides for the new spun-thermosiphon layout (compute on the rim, spokes only, vane
count set by stable spin). Writes request batches for
  * both decks' copies of the two summary pages (spc1, spc2): briefing unrounded, comparison deck rounded;
  * the comparison deck's version-2 pages (v2n, v2i2) and version-3 page (v3i).
Numbers come from space_tea/outputs and results/space_radiators{,_lowspin,_best_per_class}/summary.md.

Usage: python3 build_space_summary.py  -> /home/claude/slides/round/space_{briefing,comparison}.json
"""
from __future__ import annotations

import csv
import json
import math
import re
from pathlib import Path

REPO = Path("/home/claude/in-space-cooling-and-manufacturing")
OUT = REPO / "space_tea" / "outputs"
E = 12700


def rows(n):
    with open(OUT / n) as f:
        return list(csv.DictReader(f))


TS = {(r["case"], r["arch"]): r for r in rows("trade_summary.csv")}
TWO = {(r["design"], int(r["launch_usd_per_kg"]), r["case"]): r for r in rows("two_designs.csv")}
SWEEP = {(int(r["launch_usd_per_kg"]), r["case"]): r for r in rows("launch_sweep.csv")}
SCEN = rows("scenarios.csv")
KEYS = ("suncatcher", "mid500", "stampede")
LBLS = {"suncatcher": "100 kW", "mid500": "500 kW", "stampede": "1 MW"}


def head(path):
    t = (REPO / path).read_text()
    h = dict(re.findall(r"^\| ([^|]+?) \| ([^|]+?) \|$", t.split("## Customer")[0], re.M))
    cash = re.findall(r"^\| (\d+) \| (R&D|commercial) \| ([^|]+) \|", t, re.M)
    first = next(2026 + int(y) for y, ph, rev in cash if rev.strip() != "$0")
    return h, first


HI, FY_HI = head("results/space_radiators/summary.md")
LO, FY_LO = head("results/space_radiators_lowspin/summary.md")
BP, _ = head("results/space_radiators_best_per_class/summary.md")


def money_m(x):
    return float(x.strip().replace("$", "").replace("M", "").replace(",", ""))


def r2(x):
    """At most 2 significant figures, last one 0 or 5 (Mallory's rounding rule for the comparison deck)."""
    if x == 0:
        return 0
    s = -1 if x < 0 else 1
    x = abs(x)
    m = 10 ** (math.floor(math.log10(x)) - 1)
    cands = [k * m for k in range(10, 100, 5)] + [100 * m]
    return s * min(cands, key=lambda c: (abs(c - x), c))


def usd(x, rounded, tilde=True):
    if rounded:
        return f"{'~' if tilde else ''}${r2(x):,.0f}"
    return f"${x:,.0f}"


def npv(x, rounded):
    v = money_m(x)
    if rounded:
        v = r2(v)
    return f"{'−' if v < 0 else '+'}${abs(v):.0f}M"


def length(x, rounded):
    return f"~{r2(x):g} m" if rounded else f"{x:.1f} m"


def mm(x, rounded):
    return f"{r2(x):g} mm" if rounded else f"{x:g} mm"


def rpm(x, rounded):
    return f"{float(f'{x:.1g}'):g} rpm" if rounded else f"{x:.1f} rpm"


# ------------------------------------------------------------------ request helpers
def set_text(oid, runs, size, color=None, cell=None):
    """runs: [(text, bold)]; replaces all text of a shape (or a table cell) and styles it."""
    loc = {"cellLocation": {"rowIndex": cell[0], "columnIndex": cell[1]}} if cell else {}
    text = "".join(t for t, _ in runs)
    out = [{"deleteText": {"objectId": oid, **loc, "textRange": {"type": "ALL"}}},
           {"insertText": {"objectId": oid, **loc, "text": text, "insertionIndex": 0}}]
    st = {"fontFamily": "Arial", "fontSize": {"magnitude": size, "unit": "PT"}, "bold": False}
    f = "fontFamily,fontSize,bold"
    if color:
        st["foregroundColor"] = {"opaqueColor": {"themeColor": color}}
        f += ",foregroundColor"
    out.append({"updateTextStyle": {"objectId": oid, **loc, "textRange": {"type": "ALL"}, "style": st, "fields": f}})
    i = 0
    for t, b in runs:
        n = len(t.encode("utf-16-le")) // 2
        if b and n:
            out.append({"updateTextStyle": {"objectId": oid, **loc, "textRange": {"type": "FIXED_RANGE", "startIndex": i, "endIndex": i + n},
                                            "style": {"bold": True}, "fields": "bold"}})
        i += n
    return out


def cell(tab, r, c, text, size=10, bold=False, align=None, color=None):
    out = set_text(tab, [(text, bold)], size, color=color, cell=(r, c))
    if align:
        out.append({"updateParagraphStyle": {"objectId": tab, "cellLocation": {"rowIndex": r, "columnIndex": c}, "textRange": {"type": "ALL"},
                                             "style": {"alignment": align}, "fields": "alignment"}})
    return out


def fill(tab, r, c, color):
    return {"updateTableCellProperties": {"objectId": tab, "tableRange": {"location": {"rowIndex": r, "columnIndex": c}, "rowSpan": 1, "columnSpan": 1},
                                          "tableCellProperties": {"tableCellBackgroundFill": {"solidFill": {"color": {"themeColor": color}}}},
                                          "fields": "tableCellBackgroundFill.solidFill.color"}}


def box(oid, x, y, w, h):
    return {"updatePageElementTransform": {"objectId": oid, "applyMode": "ABSOLUTE", "transform": {
        "scaleX": w * E / 3e6, "scaleY": h * E / 3e6, "shearX": 0, "shearY": 0, "translateX": x * E, "translateY": y * E, "unit": "EMU"}}}


def ratio(design, L, case):
    return float(TWO[(design, L, case)]["vs_best_alternative"])


# ------------------------------------------------------------------ shared numbers
h1, l1 = TWO[("high_spin", 500, "stampede")], TWO[("low_spin", 500, "stampede")]
h5, l5 = TWO[("high_spin", 500, "mid500")], TWO[("low_spin", 500, "mid500")]
pl5, lh5, ts5 = TS[("mid500", "pumped_loop")], TS[("mid500", "lhp")], TS[("mid500", "spun_ts")]
plm = [1 / (1 - float(TS[(c, "pumped_loop")]["capacity_lost_eol"])) - 1 for c in KEYS]
nodes = {r["case"]: float(r["ts_vs_best_alternative"]) for r in SCEN if r["scenario"].startswith("no despun")}
base = {r["case"]: float(r["ts_vs_best_alternative"]) for r in SCEN if r["scenario"].startswith("base")}
rpms_hi = [float(TWO[("high_spin", L, c)]["rpm"]) for L in (100, 200, 500, 3600) for c in KEYS]
rpms_lo = [float(TWO[("low_spin", L, c)]["rpm"]) for L in (100, 200, 500, 3600) for c in KEYS]
best100 = [min(ratio("high_spin", 100, c), ratio("low_spin", 100, c)) for c in KEYS]
HUB_HI = {c: float(TWO[("high_spin", 500, c)]["inboard_radius_m"]) for c in KEYS}
HUB_LO = {c: float(TWO[("low_spin", 500, c)]["inboard_radius_m"]) for c in KEYS}
HIGH_EVERYWHERE = all(ratio("high_spin", 500, c) <= ratio("low_spin", 500, c) for c in KEYS)


def hubtxt(x, rounded):
    return f"{r2(x):g}" if rounded else f"{x:g}"


def hub_rim(r, rounded):
    """'9 / 20.9 m' (hub / rim radius)."""
    hb, rim = float(r["inboard_radius_m"]), float(r["rim_radius_m"])
    return f"{hubtxt(hb, rounded)} / {length(rim, rounded).replace('~', '').replace(' m', '')} m" if rounded else f"{hb:g} / {rim:.1f} m"


def spc1(rounded):
    R = []
    wins500 = [c for c in KEYS if ratio("high_spin", 500, c) < 1]
    tail = " and ".join(LBLS[c] for c in wins500)
    tail = "and at $500/kg" if len(wins500) == len(KEYS) else f"and {tail} at $500/kg"
    R += set_text("spc1_title", [(f"A spun thermosiphon wins all three loads at Starship prices {tail}", False)], 26)
    R += set_text("spc1_cap2", [("500 kW: installed $/kW including launch at $200/kg", True)], 12)
    sw = SWEEP[(200, "mid500")]
    pl, lh, hi = float(sw["pumped_loop_usd_per_kw"]), float(sw["lhp_usd_per_kw"]), float(TWO[("high_spin", 200, "mid500")]["installed_usd_per_kw"])
    lo = float(TWO[("low_spin", 200, "mid500")]["installed_usd_per_kw"])
    best = min(pl, lh)
    bars = [(pl, ""), (lh, ""), (hi, f" ({(hi / best - 1) * 100:+.0f}%)".replace("-", "−")), (lo, f" ({(lo / best - 1) * 100:+.0f}%)".replace("-", "−"))]
    for k, (val, pct) in enumerate(bars):
        w = val * 0.039
        y = 130 + 26 * k
        R.append(box(f"spc1_c{k}", 187, y + 5, w, 16))
        R.append(box(f"spc1_w{k}", 187 + w + 4, y, 58 if not pct else 110, 26))
        R += set_text(f"spc1_w{k}", [(usd(val, True) + pct, True)], 11)
    # ratio table: high / low at three launch prices
    labels = {100: "$100 (Starship Goal)", 500: "$500", 3600: "$3,500 (Falcon 9)" if rounded else "$3,600 (Falcon 9)"}
    for i, L in enumerate((100, 500, 3600), start=1):
        R += cell("spc1_tab", i, 0, labels[L], bold=True)
        for j, c in enumerate(KEYS, start=1):
            a, b = ratio("high_spin", L, c), ratio("low_spin", L, c)
            R += cell("spc1_tab", i, j, f"{a:.2f} / {b:.2f}", align="END")
            R.append(fill("spc1_tab", i, j, "ACCENT4" if min(a, b) < 1 else "LIGHT1"))
    tubes = int(h5["tubes_per_mw"])
    light1 = float(h1["kg_per_kw"]) < float(TS[("stampede", "pumped_loop")]["kg_per_kw"])
    R += set_text("spc1_r1", [("Cheapest hardware, and lighter at 500 kW" + (" and 1 MW: " if light1 else ": "), True),
                              (f"{usd(float(ts5['hw_usd_per_kw']), rounded)}/kW vs {usd(float(pl5['hw_usd_per_kw']), rounded)} for a pumped loop; "
                               f"{float(ts5['kg_per_kw']):.1f} vs {float(pl5['kg_per_kw']):.1f} kg/kW. Racks sit on the rim, so the chips boil the ammonia.", False)], 12)
    # Tube counts as a range over the 500 kW and 1 MW designs (both spin rates), per Mallory's rule.
    big = [TWO[(d, 500, c)] for d in ("high_spin", "low_spin") for c in ("mid500", "stampede")]
    tpm = [int(r["tubes_per_mw"]) for r in big]
    hit = [100 / int(r["n_tubes"]) for r in big]
    t_lo, t_hi = (r2(min(tpm)), r2(max(tpm))) if rounded else (min(tpm), max(tpm))
    hit_txt = f"{min(hit):.1f}–{max(hit):.1f}%" if rounded else f"{min(hit):.2f}–{max(hit):.2f}%"
    R += set_text("spc1_r2", [(f"{'~' if rounded else ''}{t_lo:,}–{t_hi:,} sealed tubes per MW, no shared vapor space: ", True),
                              (f"a debris strike on one tube costs {hit_txt} of capacity; a pumped loop with 8 valve zones needs "
                               f"{min(plm) * 100:.0f}–{max(plm) * 100:.0f}% extra area for the same risk.", False)], 12)
    R += set_text("spc1_r3", [("Spin tax: ", True),
                              (f"despinning four optical terminals (~$200k per satellite) cuts the 100 kW case's saving from "
                               f"~{(1 - nodes['suncatcher']) * 100:.0f}% to ~{(1 - base['suncatcher']) * 100:.0f}% at $500/kg. "
                               f"At 1 MW a {hubtxt(HUB_HI['stampede'], rounded)} m hub lets {int(h1['n_vanes'])} tall vanes stay spin-stable.", False)], 12)
    hr = f"{float(f'{min(rpms_hi):.1g}'):g}–{float(f'{max(rpms_hi):.1g}'):g} rpm" if rounded else f"{min(rpms_hi):.1f}–{max(rpms_hi):.1f} rpm"
    lr = "2 rpm" if rounded else f"{min(rpms_lo):.1f}–{max(rpms_lo):.1f} rpm"
    R += set_text("spc1_foot", [("Own analysis (space_tea): chips cooled directly at 70/60 °C; racks on the rim, spokes only, vanes set by stable spin; "
                                 "NOAK costs, P90 micrometeoroid margin, 5-yr life. "
                                 f"Hub radius optimized per load: high spin {hr}, hub {hubtxt(min(HUB_HI.values()), rounded)}–{hubtxt(max(HUB_HI.values()), rounded)} m; "
                                 f"low spin {lr}, hub {hubtxt(min(HUB_LO.values()), rounded)}–{hubtxt(max(HUB_LO.values()), rounded)} m. "
                                 "Loads like Google Suncatcher (100 kW), past SpaceX Starmind AI1 (500 kW), Cowboy Space Stampede (1 MW). "
                                 f"Falcon 9 ~{'$3,500' if rounded else '$3,600'}/kg (TechCrunch).", False)], 9, color="ACCENT3")
    return R


def spc2(rounded):
    R = []
    seg = "~10 m" if rounded else "12 m"
    lo_rpm, hi_rpm = min(rpms_lo + rpms_hi), max(rpms_lo + rpms_hi)
    span = f"{float(f'{lo_rpm:.1g}'):g}–{float(f'{hi_rpm:.1g}'):g} rpm"
    if HIGH_EVERYWHERE:
        ttl = f"{seg[0].upper()+seg[1:]} ammonia tubes work at {span}; with the hub sized per load, high spin pays back ({npv(HI['NPV'], rounded)} NPV)"
    else:
        ttl = f"Modeled {seg} ammonia tubes work at {span}; mixing both spin designs pays back ({npv(BP['NPV'], rounded)} NPV)"
    R += set_text("spc2_title", [(ttl, False)], 26)
    R.append({"insertTableRows": {"tableObjectId": "spc2_cmp", "cellLocation": {"rowIndex": 5, "columnIndex": 0}, "insertBelow": True, "number": 1}})
    tab = "spc2_cmp"
    def g(r):
        return f"{int(r['n_vanes'])} × {length(float(r['vane_height_m']), rounded).replace('~', '').replace(' m', '')} m; {float(r['view_spoke']):.2f}"
    body = [
        ("Spin; hub / rim radius", f"{rpm(float(h1['rpm']), rounded)}; {hub_rim(h1, rounded)}", f"{rpm(float(l1['rpm']), rounded)}; {hub_rim(l1, rounded)}"),
        ("Vanes × height; view", g(h1), g(l1)),
        ("Tube, kW per tube", f"{mm(float(h1['tube_od_mm']), rounded).replace('19.05', '19').replace('25.4', '25')}, {float(h1['kw_per_tube']):.1f} kW",
         f"{mm(float(l1['tube_od_mm']), rounded).replace('19.05', '19').replace('25.4', '25')}, {float(l1['kw_per_tube']):.1f} kW"),
        ("Mass at 1 MW", f"{float(h1['kg_per_kw']):.1f} kg/kW", f"{float(l1['kg_per_kw']):.1f} kg/kW"),
        ("÷ best alt., 1 MW, $100 / $500", f"{ratio('high_spin', 100, 'stampede'):.2f} / {ratio('high_spin', 500, 'stampede'):.2f}",
         f"{ratio('low_spin', 100, 'stampede'):.2f} / {ratio('low_spin', 500, 'stampede'):.2f}"),
        ("÷ best alt., 500 kW, $100 / $500", f"{ratio('high_spin', 100, 'mid500'):.2f} / {ratio('high_spin', 500, 'mid500'):.2f}",
         f"{ratio('low_spin', 100, 'mid500'):.2f} / {ratio('low_spin', 500, 'mid500'):.2f}"),
        ("NPV, chance NPV > 0", f"{npv(HI['NPV'], rounded)}, {HI['Probability NPV > 0 (Monte Carlo)']}",
         f"{npv(LO['NPV'], rounded)}, {LO['Probability NPV > 0 (Monte Carlo)']}"),
        ("Revenue in 2041", usd(money_m(HI["Revenue in final year"]), rounded).replace("$", "$") + "M",
         usd(money_m(LO["Revenue in final year"]), rounded) + "M"),
    ]
    for i, (a, b, c) in enumerate(body, start=1):
        R += cell(tab, i, 0, a, bold=True)
        R += cell(tab, i, 1, b, align="END")
        R += cell(tab, i, 2, c, align="END")
    R.append({"updateTableCellProperties": {"objectId": tab, "tableRange": {"location": {"rowIndex": 1, "columnIndex": 1}, "rowSpan": 8, "columnSpan": 1},
              "tableCellProperties": {"tableCellBackgroundFill": {"solidFill": {"color": {"themeColor": "ACCENT4"}}}},
              "fields": "tableCellBackgroundFill.solidFill.color"}})
    R.append({"updateTableCellProperties": {"objectId": tab, "tableRange": {"location": {"rowIndex": 1, "columnIndex": 0}, "rowSpan": 8, "columnSpan": 1},
              "tableCellProperties": {"tableCellBackgroundFill": {"solidFill": {"color": {"themeColor": "LIGHT1"}}}},
              "fields": "tableCellBackgroundFill.solidFill.color"}})
    R.append({"updateTableCellProperties": {"objectId": tab, "tableRange": {"location": {"rowIndex": 1, "columnIndex": 2}, "rowSpan": 8, "columnSpan": 1},
              "tableCellProperties": {"tableCellBackgroundFill": {"solidFill": {"color": {"themeColor": "LIGHT1"}}}},
              "fields": "tableCellBackgroundFill.solidFill.color"}})
    R.append({"updateTableRowProperties": {"objectId": tab, "rowIndices": list(range(9)), "tableRowProperties": {
        "minRowHeight": {"magnitude": 22 * E, "unit": "EMU"}}, "fields": "minRowHeight"}})
    if HIGH_EVERYWHERE:
        R += set_text("spc2_tp", [("High spin is cheaper at every load. ", True),
                                  (f"Its NPV is {npv(HI['NPV'], rounded)} ({HI['Probability NPV > 0 (Monte Carlo)']} chance > 0); low spin, which keeps the "
                                   f"whole tube ≤ 0.1 g, loses ({npv(LO['NPV'], rounded)}). A bigger hub mainly helps 1 MW.", False)], 11)
    else:
        R += set_text("spc2_tp", [("Both bounds beat the incumbent at Starship prices. ", True),
                                  (f"Alone, high spin {npv(HI['NPV'], rounded)} ({HI['Probability NPV > 0 (Monte Carlo)']}) and low spin "
                                   f"{npv(LO['NPV'], rounded)}; each where cheaper: {npv(BP['NPV'], rounded)}, {BP['Probability NPV > 0 (Monte Carlo)']}.", False)], 11)
    bore = "~15 mm" if rounded else f"{float(ts5['tube_id_mm']):.1f} mm"
    pred = float(ts5["kw_per_tube"]) / 0.6
    R += set_text("spc2_kt", [("Kill if ", True),
                              (f"a spun rig floods below ~1 kW per {bore} tube at {float(ts5['a_evap_g']):.2f} g (half the predicted "
                               f"{'~' + str(round(pred)) if rounded else f'{pred:.1f}'} kW), or if under a quarter of orbital compute can spin", False)], 11)
    head_kpa = float(ts5["centrifugal_head_kpa"])
    R += set_text("spc2_foot", [("Own analysis (space_tea, tea/space_radiators). Hub radius optimized per load and launch price (1 MW: "
                                 f"{hubtxt(HUB_HI['stampede'], rounded)} m high spin, {hubtxt(HUB_LO['stampede'], rounded)} m low spin); low spin keeps the whole "
                                 f"spoke ≤ 0.1 g with {'25' if rounded else '25.4'} mm tubes. Flooding: Kutateladze and "
                                 f"Wallis correlations with g → ω²r, at 60% of the limit. Pumping head from spin ~{head_kpa:.0f} kPa, never binds. "
                                 f"{seg.replace('~', '~')} sealed tubes fit Starship and New Glenn fairings. Market: ABI Research (1.54 GW in orbit by 2035).", False)],
                         9, color="ACCENT3")
    return R


# ------------------------------------------------------------------ comparison deck: version 2 and 3
def v2n():
    R = []
    pl_lost = [float(TS[(c, "pumped_loop")]["capacity_lost_eol"]) for c in KEYS]
    tubes = sorted(int(TWO[("high_spin", 500, c)]["tubes_per_mw"]) for c in KEYS)
    R += cell("v2n_tab", 0, 2, "Pumped NH₃ loop (PL)", size=8.5, bold=True, color="LIGHT1")
    R += cell("v2n_tab", 0, 3, "Loop heat pipes (HP)", size=8.5, bold=True, color="LIGHT1")
    rows_ = [("Liquid moved by", f"spin ({span_rpm()}), no pumps", "pumps, accumulators", "capillary wicks"),
             ("Sealed units / MW", f"~{r2(tubes[0]):,}–{r2(tubes[-1]):,} tubes", "8 valved zones", f"~{r2(int(float(lh5['independent_units'])) * 2):,} loops"),
             ("One debris hit", "1 tube vents (~0.1%)", "valves shut a zone (~12%)", "1 loop lost (~0.3%)"),
             ("Lost in 5 yr (P90)", "<1%", f"~{min(pl_lost) * 100:.0f}–{max(pl_lost) * 100:.0f}%", "~2%"),
             ("Installed, 500 kW, $500/kg", usd(float(ts5["usd_per_kw"]), True) + "/kW", usd(float(pl5["usd_per_kw"]), True) + "/kW",
              usd(float(lh5["usd_per_kw"]), True) + "/kW")]
    last = len(rows_)
    for i, row in enumerate(rows_, start=1):
        for j, t in enumerate(row):
            R += cell("v2n_tab", i, j, t, size=8.5, bold=(j == 0 or (i == last and j == 1)))
    R += set_text("v2n_cap", [(f"Concept animation: sealed tubes double as tension spokes (~{r2(tubes[0]):,}–{r2(tubes[-1]):,} per MW)", False)], 8,
                  color="ACCENT3")
    R += set_text("v2n_band", [("Dual purpose: ", True),
                               ("the tubes run hub to rim in tension, so they are also the spokes (the model credits only ~0.75 kg/kW of lighter panels).\n", False),
                               ("Fails gracefully: ", True),
                               ("a debris hole vents one sealed tube (~0.1 kg of ammonia); the rest keep working, with no valves.", False)], 8.5)
    R += set_text("v2n_foot", [("Own analysis (space_tea): 500 kW, 5-yr life, 90th-percentile micrometeoroid margin; chips cooled directly; pumped loop "
                                f"ISS-style (2 loops × 4 valved zones). Mass: {float(ts5['kg_per_kw']):.1f} / {float(pl5['kg_per_kw']):.1f} / "
                                f"{float(lh5['kg_per_kw']):.1f} kg/kW (thermosiphon / PL / HP).", False)], 8, color="ACCENT3")
    return R


def span_rpm():
    lo_rpm, hi_rpm = min(rpms_lo + rpms_hi), max(rpms_lo + rpms_hi)
    return f"{float(f'{lo_rpm:.1g}'):g}–{float(f'{hi_rpm:.1g}'):g} rpm"


LAUNCH = (100, 500, 3600)


def alt_of(L, c):
    """Cheaper incumbent at this launch price and load: PL = pumped ammonia loop, HP = loop heat pipes."""
    s = SWEEP[(L, c)]
    return "PL" if float(s["pumped_loop_usd_per_kw"]) < float(s["lhp_usd_per_kw"]) else "HP"


def launch_lbl(L):
    return f"{usd(L, True, tilde=L == 3600)}/kg" + (" (Falcon 9)" if L == 3600 else "")


def v2i2():
    """High spin only: one column per load, one cost-ratio row per launch price (table v2i2_tab is 8 x 4; row 4 merged)."""
    R = []
    tab = "v2i2_tab"
    hs = {c: TWO[("high_spin", 500, c)] for c in KEYS}
    wins = sum(ratio("high_spin", L, c) < 1 for L in LAUNCH for c in KEYS)
    R += set_text("v2i2_title", [(f"High spin with the hub sized per load beats the best alternative in {wins} of {len(LAUNCH) * len(KEYS)} cases "
                                  "and pays back", False)], 26)
    rpms = sorted(float(f"{float(hs[c]['rpm']):.1g}") for c in KEYS)
    R += cell(tab, 0, 0, f"High spin ({rpms[0]:g}–{rpms[-1]:g} rpm)", size=9.5, bold=True, color="LIGHT1")
    for j, c in enumerate(KEYS, start=1):
        R += cell(tab, 0, j, LBLS[c], size=9.5, bold=True, align="CENTER", color="LIGHT1")
    body = [("Spin", [rpm(float(hs[c]["rpm"]), True) for c in KEYS]),
            ("Hub / rim radius", [hub_rim(hs[c], True) for c in KEYS]),
            ("Mass", [f"{float(hs[c]['kg_per_kw']):.1f} kg/kW" for c in KEYS])]
    for i, (lbl, vals) in enumerate(body, start=1):
        R += cell(tab, i, 0, lbl, size=9.5, bold=True)
        for j, v in enumerate(vals, start=1):
            R += cell(tab, i, j, v, size=9.5, align="CENTER")
    # row 4: cells 0-3 merged; says what the ratio rows divide
    R += set_text(tab, [("Thermosiphon installed $/kW ÷ best alternative's", True), (" (hardware + launch)", False)],
                  9, cell=(4, 0))
    for i, L in enumerate(LAUNCH, start=5):
        R += cell(tab, i, 0, f"{launch_lbl(L).replace('/kg', '/kg launch')}", size=9.5, bold=True)
        for j, c in enumerate(KEYS, start=1):
            R += cell(tab, i, j, f"{ratio('high_spin', L, c):.2f} ({alt_of(L, c)})", size=9.5, align="CENTER")
            R.append(fill(tab, i, j, "ACCENT4" if ratio("high_spin", L, c) < 1 else "ACCENT5"))
    d = [ratio("low_spin", L, c) - ratio("high_spin", L, c) for L in LAUNCH for c in KEYS]
    R += set_text("v2i2_leg", [("PL", True), (" = pumped ammonia loop, ", False), ("HP", True),
                               (" = loop heat pipes; below 1 (teal) = thermosiphon cheaper. "
                                f"Lower spin (~2 rpm) adds {min(d):.2f}–{max(d):.2f}: the numbers shift, not the picture.", False)],
                    8, color="ACCENT3")
    pred = float(ts5["kw_per_tube"]) / 0.6
    R += set_text("v2i2_kill", [("Kill if\n", True), (f"a spun test tube floods below ~1 kW (half the predicted ~{round(pred)} kW), or under a quarter of "
                                                     "orbital compute can spin.", False)], 10)
    R[-2]["updateTextStyle"]["style"]["foregroundColor"] = {"opaqueColor": {"themeColor": "DARK1"}}
    R += set_text("v2i2_band", [("Pays back: ", True),
                                (f"{npv(HI['NPV'], True)} NPV ({HI['Probability NPV > 0 (Monte Carlo)']} chance > 0), first sales {FY_HI}, "
                                 f"{usd(money_m(HI['Revenue in final year']), True)}M revenue in 2041. The edge is hardware cost "
                                 f"({usd(float(ts5['hw_usd_per_kw']), True)}/kW vs {usd(float(pl5['hw_usd_per_kw']), True)} for a pumped loop at 500 kW), "
                                 "more than mass.", False)], 9.5)
    R += set_text("v2i2_foot", [("Own analysis (space_tea, tea/space_radiators). Chips cooled directly; racks on the rim; hub optimized per load. "
                                 "Flooding: Kutateladze and Wallis, g → ω²r, 60% of the limit. Market: ABI Research (1.54 GW in orbit by 2035).",
                                 False)], 8, color="ACCENT3")
    return R


def v3i():
    R = []
    lo_pct, hi_pct = (1 - max(best100)) * 100, (1 - min(best100)) * 100
    rng = f"{r2(lo_pct):g}–{r2(hi_pct):g}%"
    R += set_text("v3i_title", [(f"Spinning data centers can use passive ammonia radiators that cost {rng} less", False)], 26)
    R += set_text("v3i_body", [
        ("How: put the racks on the rim, size the hub to the load and spin at 2–6 rpm; the chips boil ammonia in ~10 m sealed tubes that "
         "radiate and return the liquid with no pumps.\n", False),
        (f"Catch: at $500/kg it still wins {' and '.join(LBLS[c] for c in KEYS if ratio('high_spin', 500, c) < 0.9)} by ~15%; despinning laser "
         "crosslinks cuts the 100 kW saving to ~5%.\n", False),
        ("Next: a tilted-tube flooding rig, then a turntable. Kill if a tube floods below ~1 kW.", False)], 14)
    R += set_text("v3i_n1", [(rng, True)], 30, color="ACCENT2")  # no minus sign: "−20–30%" wraps at 30 pt
    R += set_text("v3i_c1", [("lower installed cost at $100/kg launch", False)], 11, color="DARK1")
    best = HI if HIGH_EVERYWHERE else BP
    R += set_text("v3i_n2", [(npv(best["NPV"], True), True)], 30, color="ACCENT2")
    R += set_text("v3i_c2", [((f"NPV, high spin ({HI['Probability NPV > 0 (Monte Carlo)']} chance > 0)" if HIGH_EVERYWHERE else
                               f"NPV, better spin design per vehicle ({BP['Probability NPV > 0 (Monte Carlo)']} chance > 0)"), False)], 11, color="DARK1")
    R += set_text("v3i_n3", [(str(FY_HI), True)], 30, color="ACCENT2")
    R += set_text("v3i_c3", [("first sales, high spin", False)], 11, color="DARK1")
    R += set_text("v3i_foot", [("Own analysis (space_tea, tea/space_radiators). Racks on the rim, spokes only; every option cools the chips directly; "
                                "100 kW–1 MW loads; installed $/kW including launch, NOAK factory costs; best alternative = pumped ammonia loop or loop "
                                f"heat pipes; hub radius optimized per load. Low spin: {npv(LO['NPV'], True)} NPV.", False)], 8, color="ACCENT3")
    return R


if __name__ == "__main__":
    out = Path("/home/claude/slides/round")
    b = spc1(False) + spc2(False)
    c = spc1(True) + spc2(True) + v2n() + v2i2() + v3i()

    def _new_row_ok(r):
        # The row inserted into spc2_cmp (index 6) starts empty; deleteText on empty text is rejected.
        d = r.get("deleteText")
        return not (d and d["objectId"] == "spc2_cmp" and d.get("cellLocation", {}).get("rowIndex") == 6)
    b, c = [r for r in b if _new_row_ok(r)], [r for r in c if _new_row_ok(r)]
    (out / "space_briefing.json").write_text(json.dumps(b, ensure_ascii=False))
    (out / "space_comparison.json").write_text(json.dumps(c, ensure_ascii=False))
    print(len(b), len(c))
    for r in b + c:
        k = next(iter(r))
        if k == "insertText":
            print(r[k].get("objectId"), r[k].get("cellLocation", ""), "|", r[k]["text"][:160])
