import math, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":6})
DARK="#1D2733"; GRAY="#5F6B78"; ORGH="#D9693A"
TEAL=np.array([14,124,134])/255; ORG=np.array([217,105,58])/255; NAVY=np.array([43,76,126])/255
RC, RI, RO, H, NV = 0.6, 9.0, 20.9, 36.6, 3; REV = RO-1.0; RK = 1.3
A_IN, A_OUT, A_Z = 3.0, 33.5, H+2.5
def make(fn, with_array=False, el=30, az=-70, vane0=75, figsize=(2.95,1.64)):
    el, az = math.radians(el), math.radians(az)
    U = np.array([-math.sin(az), math.cos(az), 0]); V = np.array([-math.sin(el)*math.cos(az), -math.sin(el)*math.sin(az), math.cos(el)])
    D = np.array([math.cos(el)*math.cos(az), math.cos(el)*math.sin(az), math.sin(el)])
    pr = lambda p: (p@U, p@V)
    items = []
    def addpoly(pts, col, lw=0.2, ec=None):
        items.append((np.mean(pts,0)@D, "poly", ([pr(p) for p in pts], col, ec if ec is not None else col, lw)))
    def addline(p0, p1, col, lw, depth=None):
        items.append(((p0+p1)/2@D if depth is None else depth, "line", ([pr(p0), pr(p1)], col, lw)))
    for k in range(NV):
        a = math.radians(vane0+120*k); e = np.array([math.cos(a), math.sin(a), 0]); n = np.array([-math.sin(a), math.cos(a), 0])
        P = lambda r, z: r*e + np.array([0,0,z])
        sh = 0.55 + 0.45*abs(n@D)
        nz=14; zs=np.linspace(0,H,nz+1); rs=np.linspace(RI,REV,6)
        for i in range(nz):
            for j in range(5): addpoly([P(rs[j],zs[i]),P(rs[j+1],zs[i]),P(rs[j+1],zs[i+1]),P(rs[j],zs[i+1])], np.clip(TEAL*sh+(1-sh)*0.15,0,1))
            addpoly([P(REV,zs[i]),P(RO,zs[i]),P(RO,zs[i+1]),P(REV,zs[i+1])], np.clip(ORG*sh+(1-sh)*0.1,0,1))
            addpoly([P(RO,zs[i]),P(RO+RK,zs[i]),P(RO+RK,zs[i+1]),P(RO,zs[i+1])], np.array([29,39,51])/255*(0.8+0.4*sh))
        for z in np.arange(1.2,H,2.4):
            for j in range(5):
                i=min(int(z/(H/nz)),nz-1); c=np.mean([P(rs[j],zs[i]),P(rs[j+1],zs[i+1])],0)@D
                addline(P(rs[j],z),P(rs[j+1],z),(1,1,1,0.7),0.3,c+1e-6)
        for (r0,z0,r1,z1) in ((RI,0,RO+RK,0),(RI,H,RO+RK,H),(RO+RK,0,RO+RK,H),(RI,0,RI,H)):
            addline(P(r0,z0),P(r1,z1),DARK,0.35)
        hz=np.linspace(0,H,7)
        for i,z in enumerate(hz):
            addline(P(RC,z),P(RI,z),GRAY,0.45)
            if i<6:
                z2=hz[i+1]; p0,p1=(P(RC,z),P(RI,z2)) if i%2==0 else (P(RI,z),P(RC,z2)); addline(p0,p1,GRAY,0.4)
        if with_array:   # struts from the vane top tip to the array inner edge
            addline(P(RO+RK,H), P(RO+RK,A_Z), GRAY, 0.5)
            addline(P(RI,H), P(RI,A_Z), GRAY, 0.4)
    if with_array:
        nth, nr = 144, 8; ths=np.linspace(0,2*math.pi,nth+1); rr=np.linspace(A_IN,A_OUT,nr+1)
        for i in range(nth):
            for j in range(nr):
                q=[np.array([rr[j]*math.cos(ths[i]),rr[j]*math.sin(ths[i]),A_Z]),np.array([rr[j+1]*math.cos(ths[i]),rr[j+1]*math.sin(ths[i]),A_Z]),
                   np.array([rr[j+1]*math.cos(ths[i+1]),rr[j+1]*math.sin(ths[i+1]),A_Z]),np.array([rr[j]*math.cos(ths[i+1]),rr[j]*math.sin(ths[i+1]),A_Z])]
                addpoly(q, NAVY*(0.85+0.15*((i//6)%2)), lw=0.1)
        for t in np.linspace(0,2*math.pi,7)[:-1]:   # radial booms in the array
            p0=np.array([A_IN*math.cos(t),A_IN*math.sin(t),A_Z+0.05]); p1=np.array([A_OUT*math.cos(t),A_OUT*math.sin(t),A_Z+0.05])
            addline(p0,p1,"#9FB3C8",0.4)
    fig, ax = plt.subplots(figsize=figsize, dpi=300); ax.set_aspect("equal"); ax.axis("off")
    th=np.linspace(0,2*math.pi,120)
    for z in (0,H):
        pts=np.array([pr(np.array([RO*math.cos(t),RO*math.sin(t),z])) for t in th]); ax.plot(pts[:,0],pts[:,1],color="#C9CED4",lw=0.4,ls=(0,(3,2)),zorder=0)
    a0,a1=pr(np.array([0,0,-5.0])),pr(np.array([0,0,H+5.0])); ax.plot([a0[0],a1[0]],[a0[1],a1[1]],color=GRAY,lw=0.5,ls=(0,(6,2,1,2)),zorder=1)
    items.sort(key=lambda t:t[0]); zo=2
    for _,kind,d in items:
        if kind=="poly":
            pts,col,ec,lw=d; ax.add_patch(Polygon(pts,closed=True,fc=col,ec=ec,lw=lw,zorder=zo))
        else:
            pts,col,lw=d; ax.plot([pts[0][0],pts[1][0]],[pts[0][1],pts[1][1]],color=col,lw=lw,zorder=zo)
        zo+=1
    ztop = (A_Z if with_array else H)
    s0,s1=pr(np.array([0,0,ztop+4.0])),pr(np.array([0,0,ztop+14.0]))
    ax.annotate("",xy=s1,xytext=s0,arrowprops=dict(arrowstyle="-|>",color=ORGH,lw=0.9,mutation_scale=6),zorder=zo+1)
    ax.text(s1[0]+1.5,s1[1]-1.5,"to Sun",color=ORGH,fontsize=6,ha="left",va="center",fontweight="bold",zorder=zo+2,
            bbox=dict(fc="white",ec="none",pad=0.4) if with_array else None)
    x0,x1=ax.get_xlim(); y0,y1=ax.get_ylim()
    ax.autoscale_view()
    return fig, ax, pr, zo
def finish(fig, ax, fn, labels, pad=(1,1,2,3)):
    x0,x1=ax.get_xlim(); y0,y1=ax.get_ylim()
    ax.set_xlim(x0-pad[0],x1+pad[1]); ax.set_ylim(y0-pad[2],y1+pad[3])
    for (x,y,t,kw) in labels: ax.text(x,y,t,transform=ax.transAxes,**kw)
    fig.subplots_adjust(0,0,1,1); fig.savefig(fn,dpi=300,facecolor="white"); plt.close(fig)
if __name__=="__main__":
    fig,ax,pr,zo=make("e4_3d.png")
    finish(fig,ax,"e4_3d.png",[(0.02,0.04,"3 vanes × 36.6 m\n9 m hub frame\n20.9 m rim\n911 tubes",dict(fontsize=5.8,color=DARK,va="bottom")),
                               (0.98,0.04,"3.8 rpm about\nthe spin axis",dict(fontsize=5.8,color=GRAY,va="bottom",ha="right"))],pad=(30,22,1,2))
    fig,ax,pr,zo=make("e5_3d_solar.png",with_array=True)
    finish(fig,ax,"e5_3d_solar.png",[(0.01,0.04,"array disk ≈ 3,500 m²\n3–33.5 m radius,\nshading the vanes",dict(fontsize=5.8,color="#2B4C7E",va="bottom"))],pad=(16,6,1,2))
