import math, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":7})
DARK="#1D2733"; TEAL=np.array([14,124,134])/255; ORG=np.array([217,105,58])/255; GRAY="#5F6B78"
RC, RI, RO, H, NV = 0.6, 9.0, 20.9, 36.6, 3; REV = RO-1.0; RK = 1.3
def make(el, az, fname, vane0=90):
    el, az = math.radians(el), math.radians(az)
    U = np.array([-math.sin(az), math.cos(az), 0])
    V = np.array([-math.sin(el)*math.cos(az), -math.sin(el)*math.sin(az), math.cos(el)])
    D = np.array([math.cos(el)*math.cos(az), math.cos(el)*math.sin(az), math.sin(el)])  # toward viewer
    pr = lambda p: (p@U, p@V)
    items = []   # (depth, kind, data)
    for k in range(NV):
        a = math.radians(vane0 + 120*k); e = np.array([math.cos(a), math.sin(a), 0]); n = np.array([-math.sin(a), math.cos(a), 0])
        P = lambda r, z, t=0.0: r*e + np.array([0,0,z]) + t*n
        shade = 0.55 + 0.45*abs(n@D)
        def quad(r0, r1, z0, z1, col, t=0.0, ec=None, lw=0.0):
            pts = [P(r0,z0,t),P(r1,z0,t),P(r1,z1,t),P(r0,z1,t)]
            c = np.mean(pts,0)@D
            items.append((c, "poly", ([pr(p) for p in pts], col, ec, lw)))
        nz = 14; zs = np.linspace(0, H, nz+1)
        rs = np.linspace(RI, REV, 6)
        for i in range(nz):
            for j in range(len(rs)-1):
                quad(rs[j], rs[j+1], zs[i], zs[i+1], np.clip(TEAL*shade+ (1-shade)*0.15,0,1))
            quad(REV, RO, zs[i], zs[i+1], np.clip(ORG*shade+(1-shade)*0.1,0,1))
            quad(RO, RO+RK, zs[i], zs[i+1], np.array([29,39,51])/255*(0.8+0.4*shade))
        # tube lines (radial) every 2.4 m
        for z in np.arange(1.2, H, 2.4):
            for j in range(len(rs)-1):
                zc = zs[min(int(z/(H/nz)), nz-1)]; zc2 = zc + H/nz
                c = np.mean([P(rs[j],zc),P(rs[j+1],zc),P(rs[j+1],zc2),P(rs[j],zc2)],0)@D
                p0, p1 = P(rs[j],z), P(rs[j+1],z)
                items.append((c + 1e-6, "line", ([pr(p0), pr(p1)], (1,1,1,0.7), 0.35)))
        # vane outline
        for (r0,z0,r1,z1) in ((RI,0,RO+RK,0),(RI,H,RO+RK,H),(RO+RK,0,RO+RK,H),(RI,0,RI,H)):
            p0, p1 = P(r0,z0), P(r1,z1)
            items.append(((p0+p1)/2@D + 0.02, "line", ([pr(p0), pr(p1)], DARK, 0.4)))
        # hub frame truss in the vane plane
        hz = np.linspace(0, H, 7)
        for i, z in enumerate(hz):
            segs = [(P(RC,z), P(RI,z))]
            if i < len(hz)-1:
                z2 = hz[i+1]; segs.append((P(RC,z), P(RI,z2)) if i % 2 == 0 else (P(RI,z), P(RC,z2)))
            for p0, p1 in segs:
                items.append(((p0+p1)/2@D, "line", ([pr(p0), pr(p1)], GRAY, 0.5)))
    fig, ax = plt.subplots(figsize=(2.95, 2.75), dpi=300); ax.set_aspect("equal"); ax.axis("off")
    # rim circles (top & bottom), drawn first, faint
    th = np.linspace(0, 2*math.pi, 120)
    for z in (0, H):
        pts = np.array([pr(np.array([RO*math.cos(t), RO*math.sin(t), z])) for t in th])
        ax.plot(pts[:,0], pts[:,1], color="#C9CED4", lw=0.5, ls=(0,(3,2)), zorder=0)
    # core cylinder + spin axis
    a0, a1 = pr(np.array([0,0,-5.0])), pr(np.array([0,0,H+5.0]))
    ax.plot([a0[0],a1[0]],[a0[1],a1[1]], color=GRAY, lw=0.6, ls=(0,(6,2,1,2)), zorder=1)
    items.sort(key=lambda t: t[0])
    zo = 2
    for _, kind, d in items:
        if kind == "poly":
            pts, col, ec, lw = d; ax.add_patch(Polygon(pts, closed=True, fc=col, ec=col, lw=0.2, zorder=zo))
        else:
            pts, col, lw = d; ax.plot([pts[0][0],pts[1][0]],[pts[0][1],pts[1][1]], color=col, lw=lw, zorder=zo)
        zo += 1
    s0, s1 = pr(np.array([0,0,H+5.0])), pr(np.array([0,0,H+13.0]))
    ax.annotate("", xy=s1, xytext=s0, arrowprops=dict(arrowstyle="-|>", color="#D9693A", lw=1.0, mutation_scale=7), zorder=zo+1)
    ax.text(s1[0]+1.2, s1[1]-1.0, "to Sun", color="#D9693A", fontsize=6.5, ha="left", va="center", fontweight="bold")
    # spin arc at top
    arc = np.array([pr(np.array([5*math.cos(t), 5*math.sin(t), H+3])) for t in np.linspace(0.3, 2.2, 30)])
    ax.plot(arc[:,0], arc[:,1], color=GRAY, lw=0.8, zorder=zo+1)
    ax.annotate("", xy=arc[-1], xytext=arc[-4], arrowprops=dict(arrowstyle="-|>", color=GRAY, lw=0.8, mutation_scale=6), zorder=zo+1)
    ax.text(s0[0]-1.5, s0[1]+2.5, "3.8 rpm", color=GRAY, fontsize=6, va="center", ha="right")
    ax.text(0.02, 0.02, "1 MW, high spin: 3 vanes × 36.6 m,\n9 m hub frame, 20.9 m rim, 911 tubes", transform=ax.transAxes, fontsize=5.8, color=DARK, va="bottom")
    ax.autoscale_view()
    x0,x1 = ax.get_xlim(); y0,y1 = ax.get_ylim()
    ax.set_xlim(x0-1, x1+1); ax.set_ylim(y0-5, y1+4)
    fig.subplots_adjust(0,0,1,1); fig.savefig(fname, dpi=300, facecolor="white"); plt.close(fig)
import sys
if __name__=="__main__":
    for el, az, v0 in ((30, -70, 75),):
        make(el, az, f"i_{el}_{az}_{v0}.png", v0)
    from PIL import Image
    ims=[Image.open(f) for f in ("i_28_-75_60.png","i_30_-70_75.png","i_26_-80_70.png")]
    g=Image.new('RGB',(sum(i.size[0] for i in ims),ims[0].size[1]),'white'); x=0
    for i in ims: g.paste(i,(x,0)); x+=i.size[0]
    g.save('i.png')
