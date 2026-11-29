"""Orbital thermal environment for radiator panels.

Earth view factor of a flat face at altitude h is integrated numerically over the visible
Earth cap (no closed-form shortcuts). Absorbed environmental flux per unit area of one face:

    q_abs = eps * F * q_IR + alpha * F * albedo * S * f_alb

f_alb is the effective illumination of the Earth disk the face sees. All three reference
orbits are dawn-dusk sun-synchronous (Suncatcher, Starmind, Stampede), so the sub-satellite
point sits near the terminator and f_alb is small.

Fixed (non-spinning) radiators are flown edge-on to the Sun with their normal perpendicular
to nadir (beta = 90 deg). A spun radiator's panels rotate about a Sun-pointed spin axis
(roughly the orbit normal in dawn-dusk SSO), so each face sweeps every angle in the orbit
plane, including straight at Earth; we use the rotation-averaged view factor.

The spun radiator's vanes also block each other; that view factor to space is computed from the vane geometry in
viewfactor.py (solar arrays assumed outside the rim, so they do not cap the vanes' sun end).
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

R_EARTH = 6_371_000.0
SIGMA_SB = 5.670374419e-8
SOLAR = 1361.0          # W/m2
Q_IR_EARTH = 237.0      # W/m2, orbit-average outgoing longwave at the top of atmosphere
ALBEDO = 0.30


@lru_cache(maxsize=None)
def earth_view_factor(alt_m: float, beta_deg: float, n: int = 400) -> float:
    """View factor from one face of a small plate to Earth. beta = angle of the face normal from nadir."""
    rs = R_EARTH + alt_m
    phi_max = math.acos(R_EARTH / rs)
    phi = (np.arange(n) + 0.5) / n * phi_max
    psi = (np.arange(2 * n) + 0.5) / (2 * n) * 2 * math.pi
    PH, PS = np.meshgrid(phi, psi, indexing="ij")
    P = R_EARTH * np.stack([np.sin(PH) * np.cos(PS), np.sin(PH) * np.sin(PS), np.cos(PH)], -1)
    S = np.array([0.0, 0.0, rs])
    d = S - P                                  # Earth point -> satellite
    s = np.linalg.norm(d, axis=-1)
    cos_e = np.einsum("ijk,ijk->ij", d, P / R_EARTH) / s
    b = math.radians(beta_deg)
    nrm = np.array([math.sin(b), 0.0, -math.cos(b)])  # face normal; beta = 0 looks straight down
    cos_p = np.einsum("ijk,k->ij", -d, nrm) / s
    mask = (cos_e > 0) & (cos_p > 0)
    dA = R_EARTH ** 2 * np.sin(PH) * (phi_max / n) * (2 * math.pi / (2 * n))
    return float(np.sum(np.where(mask, cos_e * cos_p / (math.pi * s ** 2) * dA, 0.0)))


def rotation_averaged_view_factor(alt_m: float, n_angles: int = 72) -> float:
    """Face view factor averaged over a full rotation of the face normal in a plane that contains nadir."""
    betas = (np.arange(n_angles) + 0.5) / n_angles * 360.0
    return float(np.mean([earth_view_factor(alt_m, float(round(b if b <= 180 else 360 - b, 3))) for b in betas]))


def absorbed_flux(F: float, eps: float, alpha: float, f_alb: float) -> float:
    """Absorbed environmental flux per unit area of one face [W/m2]."""
    return eps * F * Q_IR_EARTH + alpha * F * ALBEDO * SOLAR * f_alb
