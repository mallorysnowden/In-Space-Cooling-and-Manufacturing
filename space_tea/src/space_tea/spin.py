"""Physics of a spun two-phase thermosiphon (centrifugal 'gravity' a = omega^2 r).

In the rotating frame 'down' is radially outward, so the evaporator must be the OUTBOARD end
(liquid pool at the largest radius) and the condenser runs inboard. Condensate is driven
outward by a(r); vapour flows inward. Limits:

* Counter-current flooding at the evaporator exit, with the same Kutateladze/Wallis form as
  thermosyphon-moonshot geowell_tea/src/geowell_tea/thermosiphon.py (_limits), with g -> a:
      Kutateladze: sqrt(Ku_g) + sqrt(Ku_l) = sqrt(C),  C = 3.2
      Wallis (D* < 30): sqrt(j*_g) + sqrt(j*_l) = sqrt(0.725)
  Solved here for the heat rate at the limit.
* Bond number at the inboard end: Bo = drho a D^2 / sigma >= Bo_min, else capillary forces
  plug the bore with liquid slugs (a thermosiphon needs gravity to dominate).
* Coriolis: 2 omega v on the inward vapour flow, compared with the centrifugal field.
"""
from __future__ import annotations

import math

from .props import G, saturation_table

SAT = saturation_table("ammonia")


def accel(rpm: float, r: float) -> float:
    w = rpm * 2 * math.pi / 60
    return w * w * r


def rpm_for(a: float, r: float) -> float:
    return math.sqrt(a / r) * 60 / (2 * math.pi)


def props(T_c: float) -> dict:
    T = T_c + 273.15
    return dict(rho_l=float(SAT.rhol(T)), rho_v=float(SAT.rhov(T)), h_fg=float(SAT.hfg(T)),
                sigma=float(SAT.sigma(T)), p=float(SAT.psat(T)))


def flooding_q_max(d_in: float, a: float, T_c: float, C: float = 3.2) -> float:
    """Heat rate [W] at counter-current flooding for a tube of bore d_in in acceleration a."""
    p = props(T_c)
    rl, rv, hfg, sg = p["rho_l"], p["rho_v"], p["h_fg"], p["sigma"]
    dr = rl - rv
    A = math.pi * d_in ** 2 / 4
    denom = (rv ** -0.25 + rl ** -0.25) ** 2
    q_kut = C * hfg * A * (sg * a * dr) ** 0.25 / denom
    d_star = d_in * math.sqrt(a * dr / sg)
    if d_star < 30:
        q_wal = 0.725 * hfg * A * math.sqrt(a * d_in * dr) / denom
        return min(q_kut, q_wal)
    return q_kut


def a_for_flooding(q: float, d_in: float, T_c: float, margin: float, C: float = 3.2) -> float:
    """Smallest acceleration [m/s2] at which q <= margin x flooding limit (bisection on a)."""
    lo, hi = 1e-4, 200.0
    if flooding_q_max(d_in, hi, T_c, C) * margin < q:
        return float("inf")
    for _ in range(80):
        mid = math.sqrt(lo * hi)
        if flooding_q_max(d_in, mid, T_c, C) * margin >= q:
            hi = mid
        else:
            lo = mid
    return hi


def a_for_bond(d_in: float, T_c: float, bo_min: float) -> float:
    p = props(T_c)
    return bo_min * p["sigma"] / ((p["rho_l"] - p["rho_v"]) * d_in ** 2)


def centrifugal_head(rpm: float, r_in: float, r_out: float, T_c: float) -> float:
    """Liquid pressure head [Pa] between r_in and r_out: rho_l omega^2 (r_out^2 - r_in^2) / 2."""
    w = rpm * 2 * math.pi / 60
    return props(T_c)["rho_l"] * w * w * (r_out ** 2 - r_in ** 2) / 2


def capillary_head(pore_radius_m: float, T_c: float) -> float:
    """Maximum capillary pumping pressure 2 sigma / r_p [Pa] (perfect wetting)."""
    return 2 * props(T_c)["sigma"] / pore_radius_m


def coriolis_ratio(rpm: float, r: float, q: float, d_in: float, T_c: float) -> float:
    """Coriolis acceleration on the inward vapour flow / local centrifugal acceleration."""
    p = props(T_c)
    v = q / (p["h_fg"] * p["rho_v"] * math.pi * d_in ** 2 / 4)
    w = rpm * 2 * math.pi / 60
    return 2 * w * v / (w * w * r)


def spin_up_propellant(mass_kg: float, r_gyr: float, rpm: float, lever_m: float, isp_s: float, events: float) -> float:
    """Propellant [kg] for `events` spin changes (each spin-up or spin-down counts as one) by tangential thrusters."""
    w = rpm * 2 * math.pi / 60
    impulse = mass_kg * r_gyr ** 2 * w / lever_m
    return events * impulse / (isp_s * G)
