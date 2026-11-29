import math, numpy as np
def mc(N,ri,ro,H,cap=None,n=200000,seed=3):
    rng=np.random.default_rng(seed); th=2*math.pi/N
    r=rng.uniform(ri,ro,n); z=rng.uniform(0,H,n); p=np.stack([r,np.zeros(n),z],1)
    u1,u2=rng.uniform(size=n),rng.uniform(size=n); s=np.sqrt(u1); phi=2*math.pi*u2
    d=np.stack([s*np.cos(phi),np.sqrt(1-u1),s*np.sin(phi)],1); b=np.zeros(n,bool)
    for k in range(1,N):
        a=k*th; nrm=np.array([-math.sin(a),math.cos(a),0.0]); dn=d@nrm
        with np.errstate(divide="ignore",invalid="ignore"): t=-(p@nrm)/dn
        q=p+t[:,None]*d; rr=q[:,0]*math.cos(a)+q[:,1]*math.sin(a)
        b|=(t>1e-9)&(rr>=ri)&(rr<=ro)&(q[:,2]>=0)&(q[:,2]<=H)
    A=d[:,0]**2+d[:,1]**2; B=2*(p[:,0]*d[:,0]+p[:,1]*d[:,1]); C=p[:,0]**2+p[:,1]**2-ri**2
    disc=B*B-4*A*C; ok=(disc>0)&(A>0)
    with np.errstate(divide="ignore",invalid="ignore"): t=np.where(ok,(-B-np.sqrt(np.where(ok,disc,0)))/(2*np.where(A>0,A,1)),-1.0)
    zz=p[:,2]+t*d[:,2]; b|=ok&(t>1e-9)&(zz>=0)&(zz<=H)
    if cap:
        zc,c0,c1=cap
        with np.errstate(divide="ignore",invalid="ignore"): t=(zc-p[:,2])/d[:,2]
        q=p+t[:,None]*d; rr=np.hypot(q[:,0],q[:,1])
        b|=(t>0)&(rr>=c0)&(rr<=c1)
    return 1-b.mean()
H=36.6
base=mc(3,9,20.9,H); capd=mc(3,9,20.9,H,(H+2.5,3.0,33.5))
print(round(base,3),round(capd,3),round(capd/base,3))
w=3.8046*2*math.pi/60; ro=math.sqrt(3500/math.pi+9); print(ro, w*w*ro/9.81)
