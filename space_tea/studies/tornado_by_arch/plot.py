"""Plot the two tornadoes side by side (same $/kW axis) from tornado_<case>.csv."""
import csv, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
CK = sys.argv[1] if len(sys.argv) > 1 else "stampede"
TOP = 10
LOW_C, HIGH_C, TXT, TXT2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
SKIP = {"ts.hub_radius_m", "ts.a_rim_max_g"}  # hub: a design choice; rim-g cap: replaced by the spin-rate row below
FORCE = ("spin.rate", "solar.usd_per_w")    # always shown in both panels, even where they have no effect
# Spin rate (spin_rows.py, 1 MW): the rim-gravity cap sets how fast the vehicle may spin; the optimiser picks the
# cheapest design under it, hub re-optimised. 0.1 g cap = the low-spin design (~2 rpm), 1.5 g cap lets it reach ~8.4 rpm.
SPIN = {"stampede": (4186.0, 3315.2, "2–8 rpm (rim ≤0.1–1.5 g)")}
NOTE = {("spin.rate", "pumped_loop"): "n/a: does not spin", ("solar.usd_per_w", "spun_ts"): "no effect: no pumps to power"}
LABEL = {
    "it.t_return_c": "Chip coolant return temp. (55–80 °C)",
    "panel.struct_kg_m2_spun": "Panel structure mass (0.3–1.2 kg/m²)",
    "panel.struct_kg_m2_fixed": "Panel structure mass (0.5–1.5 kg/m²)",
    "panel.deploy_frac_spun": "Deployment mechanism (10–35% of panel)",
    "panel.deploy_frac_fixed": "Deployment mechanism (15–40% of panel)",
    "panel.struct_usd_per_kg": "Panel structure cost ($75–400/kg)",
    "ts.a_rim_max_g": "Max gravity allowed at rim (0.2–1.5 g)",
    "ts.design_c": "Tube design temperature (70–95 °C)",
    "ts.flight_qa_usd_per_tube": "Flight testing per tube ($100–600)",
    "spin.fso_usd_per_terminal": "Despun laser terminal ($20k–200k each)",
    "ts.evap_interface_kg_per_kw": "Cold-plate interface mass (0.15–0.8 kg/kW)",
    "env.view_eff_spun": "Radiator view of cold space (0.90–0.98)",
    "panel.coat_kg_m2_side": "Coating mass (0.08–0.25 kg/m² per side)",
    "pl.pump_kg_per_kw": "Pump package mass (0.25–2 kg/kW)",
    "solar.usd_per_w": "Solar PV cost ($5–50/W = $5k–50k/kW)",
    "mmod.flux_0p3mm": "Micrometeoroid hit rate (0.001–0.01 /m²/yr)",
    "it.dt_glide": "Coolant temp. drop in the loop (5–15 K)",
    "pl.pump_usd_per_loop": "Pump cost ($30k–250k per loop)",
    "pl.dp_kpa": "Loop pressure drop (150–400 kPa)",
    "pl.pump_redundancy": "Pump redundancy (1–2×)",
    "pl.pump_eff": "Pump efficiency (25–55%)",
}
rows = list(csv.DictReader(open(HERE / f"tornado_{CK}.csv")))
_b = {a: next(r["base"] for r in rows if r["arch"] == a) for a in ("spun_ts", "pumped_loop")}
lo_s, hi_s, LABEL["spin.rate"] = SPIN[CK][0], SPIN[CK][1], "Spin rate " + SPIN[CK][2]
rows += [dict(arch="spun_ts", input="spin.rate", base=_b["spun_ts"], at_low=lo_s, at_high=hi_s, swing=abs(hi_s - lo_s)),
         dict(arch="pumped_loop", input="spin.rate", base=_b["pumped_loop"], at_low=_b["pumped_loop"], at_high=_b["pumped_loop"], swing=0.0)]
base = {a: float(next(r for r in rows if r["arch"] == a)["base"]) for a in ("spun_ts", "pumped_loop")}
TITLES = {"spun_ts": "Spun thermosiphon (high spin)", "pumped_loop": "Pumped ammonia loop"}
CASE = {"stampede": "1 MW", "mid500": "500 kW", "suncatcher": "100 kW"}[CK]

plt.rcParams.update({"text.parse_math": False, "font.family": "DejaVu Sans", "font.size": 9.5, "text.color": TXT, "axes.labelcolor": TXT2,
                     "xtick.color": TXT2, "ytick.color": TXT})
fig, axes = plt.subplots(1, 2, figsize=(15, 7.0), sharex=True)
fig.subplots_adjust(left=0.205, right=0.985, wspace=0.78, top=0.74, bottom=0.13)
for ax, arch in zip(axes, ("spun_ts", "pumped_loop")):
    rr = [r for r in rows if r["arch"] == arch and r["input"] not in SKIP and r["swing"] != "nan"]
    rr = sorted(rr, key=lambda r: -float(r["swing"]))
    top = rr[:TOP] + [r for r in rr[TOP:] if r["input"] in FORCE]
    rr = sorted(top, key=lambda r: -float(r["swing"]))[::-1]
    b = base[arch]
    for i, r in enumerate(rr):
        lo, hi = float(r["at_low"]), float(r["at_high"])
        if (r["input"], arch) in NOTE:
            ax.text(b + 40, i, NOTE[(r["input"], arch)], va="center", ha="left", fontsize=8, color=TXT2, style="italic", zorder=5,
                    bbox=dict(facecolor="white", edgecolor="none", pad=0.6, alpha=0.9))
            continue
        for val, col in ((lo, LOW_C), (hi, HIGH_C)):
            ax.barh(i, val - b, left=b, height=0.62, color=col, edgecolor="white", linewidth=1.5, zorder=3)
            ax.text(val + (25 if val >= b else -25), i, f"${val:,.0f}", va="center", ha="left" if val >= b else "right",
                    fontsize=8, color=TXT2, zorder=5,
                    bbox=dict(facecolor="white", edgecolor="none", pad=0.6, alpha=0.9))
    ax.set_yticks(range(len(rr)), [LABEL.get(r["input"], r["input"]) for r in rr])
    ax.set_ylim(-0.8, len(rr) - 0.2)
    ax.axvline(b, color=TXT, lw=1.2, zorder=4)
    other = base["pumped_loop" if arch == "spun_ts" else "spun_ts"]
    ax.axvline(other, color=TXT2, lw=1.2, ls=(0, (4, 3)), zorder=2)
    ax.text(other, len(rr) - 0.35, ("pumped loop" if arch == "spun_ts" else "thermosiphon") + f" base ${other:,.0f}",
            ha="center", va="bottom", fontsize=8, color=TXT2)
    ax.set_title(f"{TITLES[arch]}\nbase ${b:,.0f}/kW", loc="left", fontsize=11, fontweight="bold", color=TXT, pad=16)
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Installed cost, $ per kW (hardware + launch)")
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
axes[0].set_xlim(2800, 5800)
fig.suptitle(f"What moves installed cost most: {CASE}, $500/kg launch", x=0.015, y=0.985, ha="left", fontsize=14, fontweight="bold")
fig.text(0.015, 0.905, "Each input swung across its low–high range, all else at base. Launch price is left out "
         "(it moves both the most; see the launch-price rows on the slide).", fontsize=9, color=TXT2)
h = [plt.Rectangle((0, 0), 1, 1, color=LOW_C), plt.Rectangle((0, 0), 1, 1, color=HIGH_C),
     plt.Line2D([], [], color=TXT, lw=1.2), plt.Line2D([], [], color=TXT2, lw=1.2, ls=(0, (4, 3)))]
fig.legend(h, ["Input at low end of range", "Input at high end of range", "Base case", "Other option's base"],
           loc="lower left", ncol=4, frameon=False, bbox_to_anchor=(0.01, 0.0), fontsize=9)
out = HERE / f"tornado_{CK}.png"
fig.savefig(out, dpi=170, facecolor="white")
print(out)
