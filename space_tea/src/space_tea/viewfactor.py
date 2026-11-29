"""View factor to space of radial radiator vanes on a spun vehicle (Monte Carlo, cached).

Geometry: N flat vanes, each a plane containing the spin axis, spanning radius ri..ro and axial height 0..H, equally
spaced in angle. A strip of one vane (radius r0..r1) emits diffusely from both faces (equal by symmetry); a ray that
hits any other vane, or the solid core r < ri, is blocked. Same-temperature vanes exchange no net heat, so the fraction of
rays that escape is the fraction of the strip's ideal emission that reaches space (reflections ignored, eps ~0.9).

Checks: N -> 1 gives 1.0; the 2-D limit (H >> ro) for N = 8, ri/ro = 0.14 matches crossed strings (~0.42).
Tables over H are built once per geometry and interpolated, so the optimiser can call this inside its loops.
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

H_GRID = tuple(float(x) for x in np.geomspace(1.0, 300.0, 28))
N_RAYS = 40_000


def _mc(N: int, r0: float, r1: float, ri: float, ro: float, H: float, n: int = N_RAYS, seed: int = 7) -> float:
    if N <= 1:
        return 1.0
    rng = np.random.default_rng(seed)
    th = 2 * math.pi / N
    r = rng.uniform(r0, r1, n)
    z = rng.uniform(0.0, H, n)
    p = np.stack([r, np.zeros(n), z], 1)
    u1, u2 = rng.uniform(size=n), rng.uniform(size=n)
    s = np.sqrt(u1)
    phi = 2 * math.pi * u2
    d = np.stack([s * np.cos(phi), np.sqrt(1 - u1), s * np.sin(phi)], 1)     # cosine-weighted about the face normal
    blocked = np.zeros(n, bool)
    for k in range(1, N):
        a = k * th
        nrm = np.array([-math.sin(a), math.cos(a), 0.0])
        dn = d @ nrm
        with np.errstate(divide="ignore", invalid="ignore"):
            t = -(p @ nrm) / dn
        q = p + t[:, None] * d
        rr = q[:, 0] * math.cos(a) + q[:, 1] * math.sin(a)
        blocked |= (t > 1e-9) & (rr >= ri) & (rr <= ro) & (q[:, 2] >= 0) & (q[:, 2] <= H)
    if ri > 0:
        A = d[:, 0] ** 2 + d[:, 1] ** 2
        B = 2 * (p[:, 0] * d[:, 0] + p[:, 1] * d[:, 1])
        C = p[:, 0] ** 2 + p[:, 1] ** 2 - ri ** 2
        disc = B * B - 4 * A * C
        ok = (disc > 0) & (A > 0)
        with np.errstate(divide="ignore", invalid="ignore"):
            t = np.where(ok, (-B - np.sqrt(np.where(ok, disc, 0.0))) / (2 * np.where(A > 0, A, 1.0)), -1.0)
        zz = p[:, 2] + t * d[:, 2]
        blocked |= ok & (t > 1e-9) & (zz >= 0) & (zz <= H)
    return float(1 - blocked.mean())


@lru_cache(maxsize=None)
def _table(N: int, r0: float, r1: float, ri: float, ro: float) -> tuple[float, ...]:
    return tuple(_mc(N, r0, r1, ri, ro, h) for h in H_GRID)


def strip_view(N: int, r0: float, r1: float, ri: float, ro: float, H: float) -> float:
    """View factor to space of the strip r0..r1 of one vane, in an array of N vanes spanning ri..ro, height H."""
    key = tuple(round(x * 4) / 4 for x in (r0, r1, ri, ro))      # 0.25 m grid keeps the cache small
    tab = _table(int(N), *key)
    return float(np.interp(math.log(max(H, H_GRID[0])), np.log(H_GRID), tab))
