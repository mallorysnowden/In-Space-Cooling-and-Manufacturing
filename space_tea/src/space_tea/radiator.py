"""Tube-and-fin radiator panel: radiating-fin conduction solution and areal mass.

Panel = parallel tubes at pitch p bonded to a conducting fin sheet of thickness t, both faces
coated (two-sided). Per metre of tube:

    Q' = 2 * D_o * (eps*sigma*T_b^4 - q_abs)        tube saddle radiating at the base temperature
       + 2 * Q'_fin(w = (p - D_o) / 2)              two half-fins, both faces radiating

The fin ODE (both faces radiating and absorbing) is solved exactly with scipy's BVP solver,\ntabulated once in its two dimensionless groups and interpolated:

    k t T'' = 2 (eps sigma T^4 - q_abs),   T(0) = T_b,   T'(w) = 0

Panel rejection per m2 of planform (two-sided) = Q' / p x view efficiency (blockage by the
bus, arrays and neighbouring panels).
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np
from scipy.integrate import solve_bvp

from .environment import SIGMA_SB

RHO_AL = 2700.0
K_6061 = 167.0   # W/mK, 6061-T6


def _solve_eta(N: float, theta: float) -> float:
    """Exact radiating-fin efficiency for tau'' = N (tau^4 - theta^4), tau(0) = 1, tau'(1) = 0."""
    if N <= 1e-9:
        return 1.0

    def f(x, y):
        return np.vstack([y[1], N * (y[0] ** 4 - theta ** 4)])

    def bc(ya, yb):
        return np.array([ya[0] - 1.0, yb[1]])

    x = np.linspace(0, 1, 41)
    guess = np.vstack([np.ones_like(x), np.zeros_like(x)])
    sol = solve_bvp(f, bc, x, guess, tol=1e-7, max_nodes=20000)
    return float(-sol.sol(0.0)[1] / (N * (1 - theta ** 4)))


_N_GRID = np.geomspace(1e-3, 60.0, 70)
_TH_GRID = np.linspace(0.0, 0.92, 24)


@lru_cache(maxsize=1)
def _eta_table():
    from scipy.interpolate import RegularGridInterpolator
    tab = np.array([[_solve_eta(N, th) for th in _TH_GRID] for N in _N_GRID])
    return RegularGridInterpolator((np.log(_N_GRID), _TH_GRID), tab)


def fin_eta(T_b: float, w: float, t: float, k: float, eps: float, q_abs: float) -> float:
    """Radiating-fin efficiency from a table of exact BVP solutions in the two dimensionless groups
    N = 2 eps sigma T_b^3 w^2 / (k t) and theta = T_sink / T_b, with T_sink^4 = q_abs / (eps sigma)."""
    if w <= 1e-6:
        return 1.0
    N = 2 * eps * SIGMA_SB * T_b ** 3 * w * w / (k * t)
    th = (max(q_abs, 0.0) / (eps * SIGMA_SB)) ** 0.25 / T_b
    if th >= _TH_GRID[-1]:
        return _solve_eta(N, th)
    N = min(max(N, _N_GRID[0]), _N_GRID[-1])
    return float(_eta_table()((math.log(N), th)))


def fin_heat(T_b, w, t, k, eps, q_abs) -> float:
    """Heat into one half-fin per metre of tube [W/m] (both faces of the half-fin)."""
    if w <= 1e-6:
        return 0.0
    return 2 * w * (eps * SIGMA_SB * T_b ** 4 - q_abs) * fin_eta(T_b, w, t, k, eps, q_abs)


def fin_heat_exact(T_b, w, t, k, eps, q_abs) -> float:
    """Direct BVP solution in dimensional form (used by tests to check the table)."""
    if w <= 1e-6:
        return 0.0
    N = 2 * eps * SIGMA_SB * T_b ** 3 * w * w / (k * t)
    th = (max(q_abs, 0.0) / (eps * SIGMA_SB)) ** 0.25 / T_b
    return 2 * w * (eps * SIGMA_SB * T_b ** 4 - q_abs) * _solve_eta(N, th)


def fin_efficiency(T_b, w, t, k, eps, q_abs) -> float:
    return fin_eta(T_b, w, t, k, eps, q_abs)


def panel_flux(T_b_K: float, pitch: float, d_out: float, t_fin: float, eps: float, q_abs: float,
               view_eff: float = 1.0, k: float = K_6061) -> float:
    """Net heat rejected per m2 of panel planform, both faces [W/m2]."""
    w = max((pitch - d_out) / 2, 0.0)
    saddle = 2 * d_out * (eps * SIGMA_SB * T_b_K ** 4 - q_abs)
    return view_eff * (saddle + 2 * fin_heat(T_b_K, w, t_fin, k, eps, q_abs)) / pitch


def panel_areal_mass(pitch: float, d_out: float, t_fin: float, tube_kg_per_m: float,
                     coating_kg_m2_per_side: float, struct_kg_m2: float, deploy_frac: float) -> float:
    """kg per m2 of planform: fin sheet + tubes + two coated faces + stiffening, x (1 + deployment/booms)."""
    fin = t_fin * RHO_AL * max(pitch - d_out, 0.0) / pitch
    tubes = tube_kg_per_m / pitch
    return (fin + tubes + 2 * coating_kg_m2_per_side + struct_kg_m2) * (1 + deploy_frac)


def tube_kg_per_m(d_out: float, wall: float, rho: float = RHO_AL) -> float:
    return rho * math.pi / 4 * (d_out ** 2 - (d_out - 2 * wall) ** 2)
