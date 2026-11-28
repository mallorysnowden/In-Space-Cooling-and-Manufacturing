"""Working-fluid pressures from the Peng-Robinson equation of state (NH3, CO2).

Screening accuracy: PR vapour pressures are within a few percent of NIST for these fluids (checked in tests
against NIST Webbook values). Liquid densities are poorer (PR under-predicts NH3 liquid density by ~15%);
they are only used to tell whether a sealed tube is single- or two-phase.

Sealed-tube pressure: a sealed thermosiphon holds a fixed mass. At the hottest storage or operating
temperature it is either two-phase (pressure = saturation pressure) or, if the fill density is below the
saturated-vapour density (or the fluid is supercritical), single-phase vapour at P(T, rho_fill). This is
what makes CO2 dangerous above its 31 degC critical point and what a "charge-limited" ammonia design uses.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

R = 8.314462618  # J/(mol K)


@dataclass(frozen=True)
class Fluid:
    name: str
    tc: float      # K
    pc: float      # Pa
    omega: float
    molar_mass: float  # kg/mol

    # ---- Peng-Robinson parameters
    def _ab(self, t: float) -> tuple[float, float]:
        kappa = 0.37464 + 1.54226 * self.omega - 0.26992 * self.omega ** 2
        alpha = (1 + kappa * (1 - math.sqrt(t / self.tc))) ** 2
        a = 0.45724 * R ** 2 * self.tc ** 2 / self.pc * alpha
        b = 0.07780 * R * self.tc / self.pc
        return a, b

    def pressure(self, t: float, rho: float) -> float:
        """P [Pa] at temperature t [K] and mass density rho [kg/m3]."""
        a, b = self._ab(t)
        v = self.molar_mass / rho
        return R * t / (v - b) - a / (v * v + 2 * b * v - b * b)

    def _z_roots(self, t: float, p: float) -> list[float]:
        a, b = self._ab(t)
        A, B = a * p / (R * t) ** 2, b * p / (R * t)
        coeffs = [1.0, -(1 - B), A - 3 * B ** 2 - 2 * B, -(A * B - B ** 2 - B ** 3)]
        roots = np.roots(coeffs)
        real = sorted(float(r.real) for r in roots if abs(r.imag) < 1e-9 and r.real > B)
        return real

    def _ln_phi(self, t: float, p: float, z: float) -> float:
        a, b = self._ab(t)
        A, B = a * p / (R * t) ** 2, b * p / (R * t)
        s2 = math.sqrt(2.0)
        return z - 1 - math.log(z - B) - A / (2 * s2 * B) * math.log((z + (1 + s2) * B) / (z + (1 - s2) * B))

    def psat(self, t: float) -> float:
        """Saturation pressure [Pa] at t [K] (t < Tc), by fugacity equality."""
        if t >= self.tc:
            raise ValueError(f"{self.name}: {t:.1f} K is above the critical temperature {self.tc:.1f} K")
        tr = t / self.tc
        p = self.pc * 10 ** (7.0 / 3.0 * (1 + self.omega) * (1 - 1 / tr))  # Wilson-type start
        for _ in range(200):
            z = self._z_roots(t, p)
            if len(z) < 2:
                # single root: nudge toward the two-phase region
                p *= 0.98 if z and z[0] > 0.3 else 1.02
                continue
            zl, zv = z[0], z[-1]
            ratio = math.exp(self._ln_phi(t, p, zl) - self._ln_phi(t, p, zv))
            p_new = p * ratio
            if abs(p_new - p) / p < 1e-10:
                return p_new
            p = p_new
        return p

    def sat_densities(self, t: float) -> tuple[float, float]:
        """(liquid, vapour) mass density [kg/m3] at saturation (PR; liquid is approximate)."""
        p = self.psat(t)
        z = self._z_roots(t, p)
        zl, zv = z[0], z[-1]
        to_rho = lambda zz: p * self.molar_mass / (zz * R * t)  # noqa: E731
        return to_rho(zl), to_rho(zv)

    def sealed_pressure(self, t: float, fill_rho: float) -> float:
        """Pressure [Pa] in a sealed tube of mean fill density fill_rho [kg/m3] at uniform temperature t [K]."""
        if t < self.tc:
            rho_l, rho_v = self.sat_densities(t)
            if rho_v <= fill_rho <= rho_l:
                return self.psat(t)
        return self.pressure(t, fill_rho)

    def min_fill_rho(self, t_op_max: float, liquid_kg_per_m3: float = 0.0) -> float:
        """Smallest fill density that still leaves liquid at the warmest operating temperature."""
        if t_op_max >= self.tc:
            return float("inf")
        return self.sat_densities(t_op_max)[1] + liquid_kg_per_m3


NH3 = Fluid("ammonia", tc=405.40, pc=11.333e6, omega=0.256, molar_mass=0.017031)
CO2 = Fluid("carbon dioxide", tc=304.13, pc=7.3773e6, omega=0.2239, molar_mass=0.04401)
FLUIDS = {"NH3": NH3, "CO2": CO2}


def c2k(c: float) -> float:
    return c + 273.15
