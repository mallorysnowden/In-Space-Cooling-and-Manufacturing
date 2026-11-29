import math, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyArrowPatch, Arc, Polygon
from mpl_toolkits.mplot3d.art3d import Poly3DCollection, Line3DCollection
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":7})
DARK="#1D2733"; TEAL="#0E7C86"; ORG="#D9693A"; GRAY="#5F6B78"; LTEAL="#E3F2F3"; LORG="#FBEDE5"; LGRAY="#C9CED4"
RC, RI, RO, H, NV = 0.5, 9.0, 20.9, 36.6, 3
REV = RO-1.0
W_IN, H_IN, DPI = 2.95, 2.75, 300

# ---------- 1. end view along the spin axis ----------
fig, ax = plt.subplots(figsize=(W_IN, H_IN), dpi=DPI)
ax.set_aspect("equal"); ax.axis("off")
for r, lab in ((RI, "vane roots, 9 m"), (RO, "rim, 20.9 m")):
    ax.add_patch(Circle((0,0), r, fill=False, ls=(0,(3,3)), lw=0.6, ec=LGRAY))
for k in range(NV):
    a = math.radians(90 + 120*k); c, s = math.cos(a), math.sin(a)
    # hub frame: zig-zag truss from core to vane root
    n = 9; pts = []
    for i in range(n+1):
        r = RC + (RI-RC)*i/n; off = 0.55*(1 if i % 2 else -1)
        pts.append((r*c - off*s, r*s + off*c))
    ax.plot(*zip(*pts), color=GRAY, lw=0.6)
    ax.plot([RC*c, RI*c], [RC*s, RI*s], color=GRAY, lw=0.6)
    ax.plot([RI*c, REV*c], [RI*s, REV*s], color=TEAL, lw=3.2, solid_capstyle="butt")
    ax.plot([REV*c, RO*c], [REV*s, RO*s], color=ORG, lw=3.2, solid_capstyle="butt")
    # rack at the tip (tangential block)
    L, T = 3.2, 1.0
    cx, cy = (RO+T/2)*c, (RO+T/2)*s
    corners = [(-L/2,-T/2),(L/2,-T/2),(L/2,T/2),(-L/2,T/2)]
    poly = [(cx + u*(-s) + v*c, cy + u*c + v*s) for u, v in corners]
    ax.add_patch(Polygon(poly, closed=True, fc=DARK, ec=DARK))
ax.add_patch(Circle((0,0), 1.4, fc=DARK, ec=DARK, zorder=5))
ax.add_patch(Arc((0,0), 2*24.0, 2*24.0, theta1=-5, theta2=35, lw=0.9, color=GRAY))
ax.annotate("", xy=(24.0*math.cos(math.radians(37)), 24.0*math.sin(math.radians(37))),
            xytext=(24.0*math.cos(math.radians(30)), 24.0*math.sin(math.radians(30))),
            arrowprops=dict(arrowstyle="-|>", color=GRAY, lw=0.9, mutation_scale=7))
ax.text(24.8, 4.0, "spin\n3.8\nrpm", color=GRAY, ha="left", fontsize=6.3)
ax.text(0, -2.8, "core: bus,\ndespun optics", ha="center", va="top", fontsize=5.8, color=DARK)
a = math.radians(90); 
ax.text(1.2, 14.5, "radiating vane\n(tubes run in/out)", color=TEAL, fontsize=6.3, va="center", ha="left")
ax.text(1.2, 5.0, "hub frame\n(no radiator)", color=GRAY, fontsize=6.3, va="center", ha="left")
ax.text(2.4, RO+0.6, "racks on the rim", color=DARK, fontsize=6.3, va="center", ha="left")
a2 = math.radians(210)
ax.text(RI*math.cos(a2)+0.3, RI*math.sin(a2)+1.4, "0.15 g at the root", color=GRAY, fontsize=6.3, ha="right")
ax.text(RO*math.cos(a2)+1.0, RO*math.sin(a2)-3.3, "0.34 g at the rim", color=ORG, fontsize=6.3, ha="left")
ax.text(-25.5, -22.5, "rim 20.9 m · vane roots 9 m", color=GRAY, fontsize=5.8, ha="left")
ax.set_xlim(-27, 31); ax.set_ylim(-25, 25.5)
fig.subplots_adjust(0,0,1,1); fig.savefig("v1_end_view.png", dpi=DPI, facecolor="white"); plt.close(fig)

# ---------- 2. one vane, in its own plane ----------
fig, ax = plt.subplots(figsize=(W_IN, H_IN), dpi=DPI)
ax.axis("off"); ax.set_aspect("equal")
ax.plot([-3, H+1.5], [0,0], color=GRAY, lw=0.7, ls=(0,(6,2,1,2)))
ax.text(-3.2, 0, "Sun", ha="right", va="center", color=ORG, fontsize=6.5, fontweight="bold")
ax.text(H/2, -1.2, "spin axis (points at the Sun)", ha="center", va="top", color=GRAY, fontsize=6)
ax.add_patch(Rectangle((0, 0), H, RC, fc=DARK, ec="none"))
# hub frame truss
ax.add_patch(Rectangle((0, RC), H, RI-RC, fc="white", ec=GRAY, lw=0.5))
xs = np.linspace(0, H, 9)
for i in range(len(xs)-1):
    ax.plot([xs[i], xs[i+1]], [RC, RI] if i % 2 == 0 else [RI, RC], color=GRAY, lw=0.45)
for x in xs: ax.plot([x,x],[RC,RI], color=GRAY, lw=0.45)
ax.text(H/2, (RC+RI)/2+0.2, "hub frame, 0.5–9 m (structure only)", ha="center", va="center", fontsize=6, color=GRAY,
        bbox=dict(fc="white", ec="none", pad=0.6))
# radiating section
ax.add_patch(Rectangle((0, RI), H, REV-RI, fc=LTEAL, ec=TEAL, lw=0.6))
for x in np.arange(0.6, H, 1.2): ax.plot([x,x],[RI,RO], color=TEAL, lw=0.35)
ax.add_patch(Rectangle((0, REV), H, 1.0, fc=ORG, ec="none", alpha=0.9))
ax.add_patch(Rectangle((0, RO), H, 1.6, fc=DARK, ec="none"))
ax.text(H/2, RO+0.8, "compute racks along the vane tip", ha="center", va="center", color="white", fontsize=5.6)
ax.text(H+0.6, REV+0.2, "1 m\nevaporators", ha="left", va="center", color=ORG, fontsize=5.8)
ax.text(H+0.6, (RI+REV)/2-1, "radiator:\nrest of\neach 11.9 m\ntube", ha="left", va="center", color=TEAL, fontsize=5.8)
# flow arrows on one tube
xt = 30.0
ax.annotate("", xy=(xt-0.9, RI+1.2), xytext=(xt-0.9, REV-0.3), arrowprops=dict(arrowstyle="-|>", color=DARK, lw=0.8, mutation_scale=6))
ax.annotate("", xy=(xt+0.9, REV-0.3), xytext=(xt+0.9, RI+1.2), arrowprops=dict(arrowstyle="-|>", color=ORG, lw=0.8, mutation_scale=6))
ax.text(xt-1.5, (RI+REV)/2, "vapor in", rotation=90, ha="right", va="center", fontsize=5.8, color=DARK)
ax.text(xt+1.5, (RI+REV)/2, "liquid out", rotation=90, ha="left", va="center", fontsize=5.8, color=ORG)
ax.text(12.0, (RI+REV)/2, "305 tubes per vane\n0.12 m apart, 19 mm", ha="center", va="center", fontsize=6.3, color=DARK,
        bbox=dict(fc=LTEAL, ec="none", pad=0.8))
ax.annotate("", xy=(0, RO+3.0), xytext=(H, RO+3.0), arrowprops=dict(arrowstyle="<->", color=GRAY, lw=0.6, mutation_scale=5))
ax.text(H/2, RO+3.4, "vane height 36.6 m", ha="center", va="bottom", fontsize=6.3, color=GRAY)
ax.set_xlim(-7.5, H+11.0); ax.set_ylim(-4.0, RO+7.0)
fig.subplots_adjust(0,0,1,1); fig.savefig("v2_vane_side.png", dpi=DPI, facecolor="white"); plt.close(fig)

# ---------- 3. 3D schematic ----------
fig = plt.figure(figsize=(W_IN, H_IN), dpi=DPI)
ax = fig.add_axes([-0.12,-0.12,1.24,1.24], projection="3d")
ax.set_axis_off()
polys, cols, lines, lcols, lws = [], [], [], [], []
for k in range(NV):
    a = math.radians(30 + 120*k); c, s = math.cos(a), math.sin(a)
    P = lambda r, z: (r*c, r*s, z)
    polys.append([P(RI,0),P(REV,0),P(REV,H),P(RI,H)]); cols.append((14/255,124/255,134/255,0.80))
    polys.append([P(REV,0),P(RO,0),P(RO,H),P(REV,H)]); cols.append((217/255,105/255,58/255,0.95))
    t = 1.2; n = (-s, c)
    for dz in (0,):
        pass
    # rack slab at the tip: a thin box (outer face + edge)
    polys.append([P(RO,0),P(RO+1.2,0),P(RO+1.2,H),P(RO,H)]); cols.append((29/255,39/255,51/255,1.0))
    # tube lines (every ~2.5 m shown)
    for z in np.arange(1.5, H, 2.5):
        lines.append([P(RI,z),P(REV,z)]); lcols.append((1,1,1,0.85)); lws.append(0.45)
    # hub frame truss
    zs = np.linspace(0, H, 7)
    for i, z in enumerate(zs):
        lines.append([P(RC,z),P(RI,z)]); lcols.append(GRAY); lws.append(0.5)
        if i < len(zs)-1:
            z2 = zs[i+1]
            lines.append([P(RC,z),P(RI,z2)] if i % 2 == 0 else [P(RI,z),P(RC,z2)]); lcols.append(GRAY); lws.append(0.4)
    lines.append([P(RI,0),P(RI,H)]); lcols.append(GRAY); lws.append(0.5)
pc = Poly3DCollection(polys, facecolors=cols, edgecolors=(0,0,0,0.25), linewidths=0.3)
ax.add_collection3d(pc)
ax.add_collection3d(Line3DCollection(lines, colors=lcols, linewidths=lws))
# core cylinder
th = np.linspace(0, 2*math.pi, 30)
for z in (0, H): ax.plot(RC*np.cos(th)*2.2, RC*np.sin(th)*2.2, z, color=DARK, lw=0.8)
ax.plot([0,0],[0,0],[-6, H+12], color=GRAY, lw=0.7, ls=(0,(6,2,1,2)))
ax.quiver(0,0,H+6, 0,0,7, color=ORG, lw=1.0, arrow_length_ratio=0.35)
ax.text(0,0,H+14, "to Sun", color=ORG, fontsize=6.5, ha="center", fontweight="bold")
th2 = np.linspace(0.2, 1.6, 30)
ax.plot(5*np.cos(th2), 5*np.sin(th2), H+3, color=GRAY, lw=0.8)
ax.text(6, 3, H+5, "3.8 rpm", color=GRAY, fontsize=6)
ax.text2D(0.03, 0.04, "1 MW, high spin: 3 vanes × 36.6 m,\n9 m hub, 20.9 m rim, 911 tubes", transform=ax.transAxes,
          fontsize=6, color=DARK, va="bottom")
ax.set_xlim(-22, 22); ax.set_ylim(-22, 22); ax.set_zlim(-4, H+16)
ax.set_box_aspect((44, 44, H+20))
ax.view_init(elev=18, azim=-62)
fig.savefig("v3_3d.png", dpi=DPI, facecolor="white"); plt.close(fig)
print("ok")
