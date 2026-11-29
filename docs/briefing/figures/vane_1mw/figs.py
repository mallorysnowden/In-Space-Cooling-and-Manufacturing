import math, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Polygon, Arc, FancyBboxPatch
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":6})
DARK="#1D2733"; TEAL="#0E7C86"; ORG="#D9693A"; GRAY="#5F6B78"; LTEAL="#E3F2F3"; LGRAY="#C9CED4"; NAVY="#2B4C7E"
RC, RI, RO, H, NV = 0.5, 9.0, 20.9, 36.6, 3; REV = RO-1.0
FS=(2.95,1.64); DPI=300

def end_view(fn):
    fig, ax = plt.subplots(figsize=FS, dpi=DPI); ax.set_aspect("equal"); ax.axis("off")
    for r in (RI, RO): ax.add_patch(Circle((0,0), r, fill=False, ls=(0,(3,3)), lw=0.5, ec=LGRAY))
    for k in range(NV):
        a = math.radians(90+120*k); c, s = math.cos(a), math.sin(a)
        pts=[]
        for i in range(10):
            r=RC+(RI-RC)*i/9; off=0.6*(1 if i%2 else -1); pts.append((r*c-off*s, r*s+off*c))
        ax.plot(*zip(*pts), color=GRAY, lw=0.5)
        ax.plot([RI*c, REV*c],[RI*s, REV*s], color=TEAL, lw=2.6, solid_capstyle="butt")
        ax.plot([REV*c, RO*c],[REV*s, RO*s], color=ORG, lw=2.6, solid_capstyle="butt")
        L,T=3.4,1.1; cx,cy=(RO+T/2)*c,(RO+T/2)*s
        ax.add_patch(Polygon([(cx+u*(-s)+v*c, cy+u*c+v*s) for u,v in ((-L/2,-T/2),(L/2,-T/2),(L/2,T/2),(-L/2,T/2))], fc=DARK, ec=DARK))
    ax.add_patch(Circle((0,0),1.5,fc=DARK,ec=DARK,zorder=5))
    ax.add_patch(Arc((0,0),2*24.5,2*24.5,theta1=-10,theta2=30,lw=0.8,color=GRAY))
    ax.annotate("",xy=(24.5*math.cos(math.radians(32)),24.5*math.sin(math.radians(32))),xytext=(24.5*math.cos(math.radians(25)),24.5*math.sin(math.radians(25))),
                arrowprops=dict(arrowstyle="-|>",color=GRAY,lw=0.8,mutation_scale=6))
    X=27.5
    ax.text(X, 17, "3.8 rpm", color=GRAY, fontsize=6)
    ax.text(-X, 19, "racks on the rim\n20.9 m, 0.34 g", color=DARK, fontsize=6, ha="right", va="center")
    ax.text(-X, 6, "radiating vanes\n9–20.9 m", color=TEAL, fontsize=6, ha="right", va="center")
    ax.text(-X, -6, "hub frame\n0.5–9 m, 0.15 g", color=GRAY, fontsize=6, ha="right", va="center")
    ax.text(X, 1.5, "core: bus,\ndespun optics", color=DARK, fontsize=6, ha="left", va="center")
    ax.plot([X-0.5, 1.8],[1.5, 0.3], color=LGRAY, lw=0.4)
    ax.plot([-X+0.5, -2],[19, 21.5],color=LGRAY,lw=0.4); ax.plot([-X+0.5,-0.6],[6,14],color=LGRAY,lw=0.4)
    ax.plot([-X+0.5,-0.9],[-6,4.5],color=LGRAY,lw=0.4)
    ax.set_xlim(-54, 51); ax.set_ylim(-24.5, 24.5)
    fig.subplots_adjust(0,0,1,1); fig.savefig(fn, dpi=DPI, facecolor="white"); plt.close(fig)

def side_view(fn):
    fig, ax = plt.subplots(figsize=FS, dpi=DPI); ax.axis("off"); ax.set_aspect("equal")
    ax.plot([-2.5, H+1.5],[0,0], color=GRAY, lw=0.6, ls=(0,(6,2,1,2)))
    ax.text(-3.0, 0, "Sun", ha="right", va="center", color=ORG, fontsize=6, fontweight="bold")
    ax.add_patch(Rectangle((0,0),H,RC,fc=DARK,ec="none"))
    ax.add_patch(Rectangle((0,RC),H,RI-RC,fc="white",ec=GRAY,lw=0.4))
    xs=np.linspace(0,H,9)
    for i in range(8): ax.plot([xs[i],xs[i+1]],[RC,RI] if i%2==0 else [RI,RC],color=GRAY,lw=0.4)
    for x in xs: ax.plot([x,x],[RC,RI],color=GRAY,lw=0.4)
    ax.text(H/2,(RC+RI)/2,"hub frame (structure only)",ha="center",va="center",fontsize=5.6,color=GRAY,bbox=dict(fc="white",ec="none",pad=0.5))
    ax.add_patch(Rectangle((0,RI),H,REV-RI,fc=LTEAL,ec=TEAL,lw=0.5))
    for x in np.arange(0.6,H,1.2): ax.plot([x,x],[RI,RO],color=TEAL,lw=0.3)
    ax.add_patch(Rectangle((0,REV),H,1.0,fc=ORG,ec="none"))
    ax.add_patch(Rectangle((0,RO),H,1.6,fc=DARK,ec="none"))
    ax.text(H/2,RO+0.8,"racks along the vane tip",ha="center",va="center",color="white",fontsize=5.4)
    ax.text(H+0.8,REV+0.3,"1 m\nevaporator",ha="left",va="center",color=ORG,fontsize=5.6)
    ax.text(H+0.8,(RI+REV)/2-0.5,"10.9 m\nradiating",ha="left",va="center",color=TEAL,fontsize=5.6)
    ax.text(H+0.8,(RC+RI)/2,"9 m",ha="left",va="center",color=GRAY,fontsize=5.6)
    xt=30.0
    ax.annotate("",xy=(xt-0.9,RI+1.0),xytext=(xt-0.9,REV-0.3),arrowprops=dict(arrowstyle="-|>",color=DARK,lw=0.7,mutation_scale=5))
    ax.annotate("",xy=(xt+0.9,REV-0.3),xytext=(xt+0.9,RI+1.0),arrowprops=dict(arrowstyle="-|>",color=ORG,lw=0.7,mutation_scale=5))
    ax.text(xt-1.5,(RI+REV)/2,"vapor in",rotation=90,ha="right",va="center",fontsize=5.4,color=DARK)
    ax.text(xt+1.5,(RI+REV)/2,"liquid out",rotation=90,ha="left",va="center",fontsize=5.4,color=ORG)
    ax.text(12.0,(RI+REV)/2,"305 tubes, 0.12 m apart",ha="center",va="center",fontsize=5.8,color=DARK,bbox=dict(fc=LTEAL,ec="none",pad=0.6))
    ax.annotate("",xy=(0,RO+2.8),xytext=(H,RO+2.8),arrowprops=dict(arrowstyle="<->",color=GRAY,lw=0.5,mutation_scale=4))
    ax.text(H/2,RO+3.1,"vane height 36.6 m (along the spin axis)",ha="center",va="bottom",fontsize=5.6,color=GRAY)
    ax.set_xlim(-8, H+9.5); ax.set_ylim(-1.5, RO+6.5)
    fig.subplots_adjust(0,0,1,1); fig.savefig(fn, dpi=DPI, facecolor="white"); plt.close(fig)

def xsec(fn):
    # tube-fin element cross-section, mm. Fin thickness drawn 4x for visibility.
    OD, ID, P, TF = 19.05, 16.55, 120.0, 0.3; LAND_T, LAND_L = 1.2, 6.0; TD = TF*4
    fig, ax = plt.subplots(figsize=FS, dpi=DPI); ax.set_aspect("equal"); ax.axis("off")
    R, r = OD/2, ID/2
    # fin wings (sheet lapped on top of the lands, both sides)
    for sgn in (-1, 1):
        x0 = sgn*(R - 0.5); x1 = sgn*P/2
        ax.add_patch(Rectangle((min(x0,x1), LAND_T/2), abs(x1-x0), TD, fc="#B8C2CC", ec=GRAY, lw=0.3, zorder=3))
        # land (integral with the tube extrusion)
        ax.add_patch(Rectangle((min(sgn*R*0.9, sgn*(R+LAND_L)), -LAND_T/2), abs(R+LAND_L-R*0.9), LAND_T, fc="#8E9AA6", ec=GRAY, lw=0.3, zorder=2))
        # laser seam weld at the land tip
        ax.add_patch(Circle((sgn*(R+LAND_L-0.6), LAND_T/2+TD/2), 0.9, fc=ORG, ec="none", zorder=4))
        # white coating (both faces), drawn as thin lines on the fin
        ax.plot([sgn*(R+LAND_L+1), x1],[LAND_T/2+TD+0.35]*2, color="#E9EEF2", lw=1.2, zorder=4)
    ax.add_patch(Circle((0,0), R, fc="#8E9AA6", ec=GRAY, lw=0.4, zorder=5))
    ax.add_patch(Circle((0,0), r, fc="white", ec=GRAY, lw=0.3, zorder=6))
    ax.add_patch(Circle((0,0), r, fc="none", ec=TEAL, lw=1.6, zorder=7))   # condensate film (exaggerated)
    ax.text(0,0,"NH₃\nvapor",ha="center",va="center",fontsize=5.4,color=DARK,zorder=8)
    # dims & labels
    ax.annotate("",xy=(-P/2,-14),xytext=(P/2,-14),arrowprops=dict(arrowstyle="<->",color=GRAY,lw=0.5,mutation_scale=4))
    ax.text(0,-15.5,"120 mm wide element (tube pitch); wings 50.5 mm each side",ha="center",va="top",fontsize=5.6,color=GRAY)
    ax.text(-P/2, 10.5, "0.3 mm 6061-T6 fin sheet,\nwhite coating both faces", ha="left", va="bottom", fontsize=5.6, color=DARK)
    ax.text(P/2, 10.5, "19.05 × 1.25 mm 6061-T6 tube,\nextruded with two lands", ha="right", va="bottom", fontsize=5.6, color=DARK)
    ax.annotate("", xy=(R*0.7, R*0.7), xytext=(P/2-36, 10.4), arrowprops=dict(arrowstyle="-", color=LGRAY, lw=0.4))
    ax.text(R+LAND_L+2, -3.2, "laser seam weld", ha="left", va="top", fontsize=5.6, color=ORG)
    ax.text(-R-2, -6.5, "liquid film (thickened)", ha="right", va="top", fontsize=5.4, color=TEAL)
    ax.text(-P/2, -24.5, "Fin thickness drawn 4× for clarity; land size is an assumed detail.", ha="left", va="bottom", fontsize=5.0, color=GRAY)
    ax.set_xlim(-P/2-2, P/2+2); ax.set_ylim(-25.5, 19)
    fig.subplots_adjust(0,0,1,1); fig.savefig(fn, dpi=DPI, facecolor="white"); plt.close(fig)

if __name__ == "__main__":
    end_view("e1_end.png"); side_view("e2_side.png"); xsec("e3_xsec.png")
