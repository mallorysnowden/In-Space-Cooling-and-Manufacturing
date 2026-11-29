import math, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, FancyArrowPatch
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":6})
DARK="#1D2733"; TEAL="#0E7C86"; ORG="#D9693A"; GRAY="#5F6B78"; LTEAL="#E3F2F3"; LGRAY="#C9CED4"; NAVY="#2B4C7E"; RED="#B8432F"
# stowed package (concept)
TUBE=11.9; EVAP=1.0; PW=1.2; ST=0.93; DECK=2.0; NROLL=6; RROLL=0.2; LROLL=10.0
STACK_H = DECK + TUBE

# ---------------------------------------------------------------- A: how a vane folds
def fold(fn):
    fig = plt.figure(figsize=(9.0, 1.15), dpi=300)
    # panel 1: deployed vane face-on (tubes vertical)
    ax = fig.add_axes([0.0, 0.02, 0.36, 0.96]); ax.set_aspect("equal"); ax.axis("off")
    H=36.6
    ax.add_patch(Rectangle((0,EVAP),H,TUBE-EVAP,fc=LTEAL,ec=TEAL,lw=0.5))
    ax.add_patch(Rectangle((0,0),H,EVAP,fc=ORG,ec="none"))
    ax.add_patch(Rectangle((0,-1.2),H,1.2,fc=DARK,ec="none"))
    for x in np.arange(0.6,H,0.6): ax.plot([x,x],[EVAP,TUBE],color=TEAL,lw=0.15)
    for x in np.arange(1.2,H,1.2): ax.plot([x,x],[-1.2,TUBE+0.4],color=ORG,lw=0.35,ls=(0,(2,1.5)))
    ax.text(H/2,TUBE+1.0,"One deployed vane: 36.6 m along the spin axis × 11.9 m tubes (radial)",ha="center",va="bottom",fontsize=6,color=DARK)
    ax.text(H/2,-1.9,"fold lines every 1.2 m → 31 panels of 10 tubes; compute (dark) along the tip",ha="center",va="top",fontsize=5.6,color=GRAY)
    ax.set_xlim(-3,H+3); ax.set_ylim(-4.6,TUBE+3.2)
    # panel 2: accordion, plan view
    ax = fig.add_axes([0.37, 0.05, 0.17, 0.9]); ax.set_aspect("equal"); ax.axis("off")
    n=9; ang=math.radians(35); x=0; pts=[(0,0)]
    for i in range(n):
        x += PW*math.cos(ang); y = PW*math.sin(ang)*(i%2==0)
        pts.append((x, PW*math.sin(ang) if i%2==0 else 0))
    pts=np.array(pts); ax.plot(pts[:,0],pts[:,1],color=TEAL,lw=1.2)
    ax.plot(pts[:,0],pts[:,1],"o",ms=1.6,color=ORG)
    ax.text(pts[-1,0]/2,1.6,"accordion fold (looking down the tubes)",ha="center",fontsize=5.8,color=DARK)
    ax.text(pts[-1,0]/2,-0.9,"hinges run along the tubes;\nno tube is bent or cut",ha="center",va="top",fontsize=5.6,color=GRAY)
    ax.set_xlim(-0.5,pts[-1,0]+0.5); ax.set_ylim(-2.4,2.4)
    # panel 3: stowed stack (side + end)
    ax = fig.add_axes([0.55, 0.02, 0.15, 0.96]); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((0,0),PW,TUBE,fc=TEAL,ec=DARK,lw=0.4)); ax.add_patch(Rectangle((0,0),PW,EVAP,fc=ORG,ec="none"))
    for k in range(1,8): ax.plot([0,PW],[k*1.4,k*1.4],color="white",lw=0.2)
    ax.add_patch(Rectangle((PW+0.6,0),ST,TUBE,fc=TEAL,ec=DARK,lw=0.4)); ax.add_patch(Rectangle((PW+0.6,0),ST,EVAP,fc=ORG,ec="none"))
    for k in range(1,31): ax.plot([PW+0.6+k*ST/31]*2,[0,TUBE],color="white",lw=0.12)
    ax.text(PW+0.3+ST/2+0.3,TUBE+0.5,"stowed vane",ha="center",va="bottom",fontsize=6,color=DARK)
    ax.text(PW+3.0,TUBE*0.62,"1.2 m wide\n0.93 m thick\n(31 × 30 mm)\n11.9 m tall",ha="left",va="center",fontsize=5.6,color=GRAY)
    ax.set_xlim(-0.3,7.5); ax.set_ylim(-0.5,TUBE+2.2)
    # panel 4: stowed vehicle, top view (in a 4.6 m circle)
    ax = fig.add_axes([0.71, 0.04, 0.29, 0.92]); ax.set_aspect("equal"); ax.axis("off")
    plan(ax, 4.6, labels=True)
    fig.savefig(fn, dpi=300, facecolor="white"); plt.close(fig)

def plan(ax, D, labels=False, cx=0.0, cy=0.0):
    R=D/2
    ax.add_patch(Circle((cx,cy),R,fc="white",ec=GRAY,lw=0.6,ls=(0,(3,2))))
    ax.add_patch(Circle((cx,cy),0.45,fc=DARK,ec="none"))      # mast canister / core
    for k in range(3):
        a=math.radians(90+120*k); c,s=math.cos(a),math.sin(a); rc=0.55+ST/2+0.05
        # rectangle long side tangential (PW), short side radial (ST)
        corners=[(-PW/2,-ST/2),(PW/2,-ST/2),(PW/2,ST/2),(-PW/2,ST/2)]
        X=[cx+rc*c+u*(-s)+v*c for u,v in corners]; Y=[cy+rc*s+u*c+v*s for u,v in corners]
        ax.add_patch(Polygon(list(zip(X,Y)),fc=TEAL,ec=DARK,lw=0.3))
    for k in range(NROLL):
        a=math.radians(30+60*k); r=1.75
        ax.add_patch(Circle((cx+r*math.cos(a),cy+r*math.sin(a)),RROLL,fc=NAVY,ec="none"))
    if labels:
        ax.text(cx+R+0.3,cy+1.6,"3 vane stacks",color=TEAL,fontsize=5.8,va="center")
        ax.text(cx+R+0.3,cy+0.55,"6 array rolls\n(~3,500 m², 0.4 m × 10 m)",color=NAVY,fontsize=5.6,va="center")
        ax.text(cx+R+0.3,cy-0.75,"mast canister & bus\n(core)",color=DARK,fontsize=5.6,va="center")
        ax.text(cx+R+0.3,cy-1.8,"circle: Falcon 9 usable\n4.6 m",color=GRAY,fontsize=5.6,va="center")
        ax.text(cx,cy+R+0.35,"stowed vehicle, top view",ha="center",va="bottom",fontsize=6,color=DARK)
        ax.set_xlim(cx-R-0.2,cx+R+4.9); ax.set_ylim(cy-R-0.3,cy+R+1.0)

# ---------------------------------------------------------------- B: fairings to one scale
def ogive(r, z0, h, n=40):
    t=np.linspace(0,1,n); return [(r*math.sqrt(max(1-tt**2,0)), z0+h*tt) for tt in t]
def envelope(ax, x0, D, zc, ztop, style="solid", col=GRAY, cone=None):
    R=D/2; L=[(x0-R,0),(x0-R,zc)]
    if cone is None:
        prof=ogive(R,zc,ztop-zc)
    else:   # straight taper to cone[0] diameter at ztop
        prof=[(R,zc),(cone/2,ztop)]
    right=[(x0+r,z) for r,z in prof]; left=[(x0-r,z) for r,z in prof[::-1]]
    pts=[(x0-R,0),(x0+R,0),(x0+R,zc)]+right+left+[(x0-R,0)]
    pts=np.array(pts); ax.plot(pts[:,0],pts[:,1],color=col,lw=0.8,ls=style)
def width_at(D,zc,ztop,z,cone=None):
    R=D/2
    if z<=zc: return D
    if cone is None:
        t=(z-zc)/(ztop-zc); return 2*R*math.sqrt(max(1-t*t,0))
    return D-(D-cone)*(z-zc)/(ztop-zc)
def stack(ax, x0, z0=0.4):
    ax.add_patch(Rectangle((x0-0.3-0.6, 0), 1.8, 0.4, fc=GRAY, ec="none"))       # adapter
    ax.add_patch(Rectangle((x0-1.7, z0), 3.4, DECK, fc=DARK, ec="none"))          # bus + compute deck
    zt=z0+DECK
    for dx,w,c in ((-1.1,ST,0.75),(0.0,PW,1.0),(1.1,ST,0.75)):
        ax.add_patch(Rectangle((x0+dx-w/2, zt), w, TUBE, fc=TEAL, ec=DARK, lw=0.3, alpha=c))
        ax.add_patch(Rectangle((x0+dx-w/2, zt), w, EVAP, fc=ORG, ec="none"))
    for dx in (-1.75,1.75):
        ax.add_patch(Rectangle((x0+dx-RROLL, zt+0.3), 2*RROLL, LROLL, fc=NAVY, ec="none"))
    return zt+TUBE
def one(fn, kind):
    W_IN,H_IN=0.93,2.24; span=23.6; wspan=W_IN/H_IN*span
    fig, ax = plt.subplots(figsize=(W_IN,H_IN), dpi=300); ax.set_aspect("equal"); ax.axis("off")
    x0=0.0
    if kind=="f9":
        envelope(ax, x0, 4.6, 6.7, 11.0, style=(0,(3,2)), col=RED)
        envelope(ax, x0, 4.6, 6.7+5.2, 11.0+5.2)
    elif kind=="tr":
        for xx in (-2.7,2.7): ax.plot([xx,xx],[0,15.5],color=GRAY,lw=0.6,ls=(0,(1,1.5)))
        ax.plot([-2.7,2.7],[0,0],color=GRAY,lw=0.6)
        ax.text(0,16.0,"usable\nheight ?",ha="center",va="bottom",fontsize=5.6,color=GRAY)
    elif kind=="ng":
        envelope(ax, x0, 6.35, 12.5, 18.5)
    elif kind=="ss":
        envelope(ax, x0, 8.0, 9.0, 17.24, cone=2.0)
    stack(ax, x0)
    ax.plot([-wspan/2,wspan/2],[STACK_H+0.4]*2,color=ORG,lw=0.4,ls=(0,(1,1.5)))
    if kind=="f9":
        ax.annotate("",xy=(-wspan/2+0.4,0),xytext=(-wspan/2+0.4,10),arrowprops=dict(arrowstyle="<->",color=GRAY,lw=0.5,mutation_scale=4))
        ax.text(-wspan/2+0.6,5,"10 m",rotation=90,ha="left",va="center",fontsize=5.4,color=GRAY)
    ax.set_xlim(-wspan/2,wspan/2); ax.set_ylim(-0.6,span-0.6)
    fig.subplots_adjust(0,0,1,1); fig.savefig(fn, dpi=300, facecolor="white"); plt.close(fig)

if __name__=="__main__":
    fold("s1_fold.png")
    for k in ("f9","tr","ng","ss"): one(f"s2_{k}.png", k)
