"""Monte Carlo view factor to space for N radial vanes (planes containing the spin axis), r in [ri, ro], z in [0, H],
with a solid hub cylinder r<ri. Diffuse emission from both faces; a ray that hits another vane or the hub is blocked."""
import numpy as np
rng = np.random.default_rng(1)
def vf(N, ri, ro, H, n=400_000, hub=True, endcap=False):
    th = 2*np.pi/N
    # emit from vane 0 (angle 0), face +y side (by symmetry both faces equal)
    r = np.sqrt(rng.uniform(ri**2, ro**2, n)) if False else rng.uniform(ri, ro, n)  # uniform in area: vane is a rectangle in (r,z)
    z = rng.uniform(0, H, n)
    p = np.stack([r, np.zeros(n), z], 1)
    # cosine-weighted direction about +y
    u1, u2 = rng.uniform(size=n), rng.uniform(size=n)
    s = np.sqrt(u1); phi = 2*np.pi*u2
    d = np.stack([s*np.cos(phi), np.sqrt(1-u1), s*np.sin(phi)], 1)
    blocked = np.zeros(n, bool)
    for k in range(1, N):
        a = k*th
        nrm = np.array([-np.sin(a), np.cos(a), 0.0])     # plane through axis at angle a
        dn = d @ nrm; pn = p @ nrm
        with np.errstate(divide="ignore", invalid="ignore"):
            t = -pn/dn
        q = p + t[:, None]*d
        rr = q[:, 0]*np.cos(a) + q[:, 1]*np.sin(a)        # signed radial coord along the vane direction
        hit = (t > 1e-9) & (rr >= ri) & (rr <= ro) & (q[:, 2] >= 0) & (q[:, 2] <= H)
        blocked |= hit
    if hub:  # infinite-in-z cylinder clipped to [0,H]
        A = d[:, 0]**2 + d[:, 1]**2; B = 2*(p[:, 0]*d[:, 0] + p[:, 1]*d[:, 1]); C = p[:, 0]**2 + p[:, 1]**2 - ri**2
        disc = B*B - 4*A*C
        ok = disc > 0
        t = np.where(ok, (-B - np.sqrt(np.where(ok, disc, 0)))/(2*A), -1)
        zz = p[:, 2] + t*d[:, 2]
        blocked |= ok & (t > 1e-9) & (zz >= 0) & (zz <= H)
    if endcap:  # opaque disk at z=H (e.g. a sun-facing solar array) out to ro
        with np.errstate(divide="ignore", invalid="ignore"):
            t = (H - p[:, 2])/d[:, 2]
        q = p + t[:, None]*d
        blocked |= (t > 1e-9) & (np.hypot(q[:, 0], q[:, 1]) <= ro)
    return 1 - blocked.mean()

if __name__ == "__main__":
    print("Model drum, 8 vanes r 2-13.9 m, H 16.5 m:", round(vf(8, 2, 13.9, 16.5), 3))
    print("  same, PV disk capping the sun end:      ", round(vf(8, 2, 13.9, 16.5, endcap=True), 3))
    print("  4 vanes, H 33 m:                         ", round(vf(4, 2, 13.9, 33), 3))
    print("  6 vanes, H 22 m:                         ", round(vf(6, 2, 13.9, 22), 3))
    print("  16 vanes, H 8.3 m:                       ", round(vf(16, 2, 13.9, 8.3), 3))
    print("Hub radiator, 8 vanes r 0.5-4 m, H 57 m:  ", round(vf(8, 0.5, 4, 57), 3))
    print("Hub radiator, 8 vanes r 0.5-2 m, H 135 m: ", round(vf(8, 0.5, 2, 135), 3))
    print("Hub radiator, 16 vanes r 0.5-4 m, H 29 m: ", round(vf(16, 0.5, 4, 29), 3))
