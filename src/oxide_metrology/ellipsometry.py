"""Coherent oblique ellipsometry, using passive indices n + i*k and exp(-iωt)."""

from operator import index

import numpy as np
from scipy.optimize import least_squares

from .reflectometry import _stack


def _rho(k0, films, ambient, substrate, angle_deg):
    if not 0 <= angle_deg < 90:
        raise ValueError("Incidence angle must be in [0, 90) degrees")
    parallel = ambient * np.sin(np.deg2rad(angle_deg))

    # Conserve transverse wave vector. Use (E,H) for s and (H,E) for p
    # so the p reflection coefficient has the ellipsometric sign.
    def admittance(n):
        q = np.sqrt(complex(n * n - parallel**2))
        return np.array([q, q / n**2])[:, None]

    product = np.broadcast_to(np.eye(2, dtype=complex), (2, k0.size, 2, 2))
    for n, thickness in films:
        y = admittance(n)
        q = y[0, 0]
        # Scale each matrix by exp(iφ) to avoid growing exponentials.
        # The scale cancels between reflected and incident amplitudes.
        s = -0.5 * np.expm1(2j * q * k0 * thickness)
        layer = np.empty_like(product)
        layer[..., 0, 0] = layer[..., 1, 1] = 1 - s
        layer[..., 1, 0] = s * y
        if q == 0:  # finite limit at the critical angle
            layer[..., 0, 1] = -1j * k0 * thickness * np.array([1, n**2])[:, None]
        else:
            layer[..., 0, 1] = s / y
        product = product @ layer

    ya, ys = admittance(ambient), admittance(substrate)
    a = ya * (product[..., 0, 0] + product[..., 0, 1] * ys)
    b = product[..., 1, 0] + product[..., 1, 1] * ys
    with np.errstate(divide="raise", invalid="raise"):
        rs, rp = (a - b) / (a + b)
        if np.any(np.abs(rs) <= 16 * np.finfo(float).eps):
            raise ValueError("Ellipsometric ratio undefined at zero s reflection")
        return rp / rs


def simulate_ellipsometry(
    wavelengths_nm, layers, angle_deg=70.0, n_ambient=1.0, n_substrate=3.85
) -> tuple[np.ndarray, np.ndarray]:
    """Return Ψ and Δ (degrees, Δ modulo 360) for incident-side-first (n, nm) films."""
    stack = _stack(wavelengths_nm, layers, n_ambient, n_substrate)
    rho = _rho(*stack, angle_deg)
    return np.rad2deg(np.arctan(np.abs(rho))), np.angle(rho, deg=True) % 360


def fit_ellipsometry_thickness(
    wavelengths_nm,
    psi_deg,
    delta_deg,
    layers_template,
    fit_layer_idx,
    angle_deg=70.0,
    bounds_nm=(1.0, 100.0),
    n_ambient=1.0,
    n_substrate=3.85,
) -> dict[str, float]:
    """Fit one film against complex ρ, eliminating phase-wrap discontinuities."""
    k0, films, ambient, substrate = _stack(
        wavelengths_nm, layers_template, n_ambient, n_substrate
    )
    psi, delta = np.asarray(psi_deg, dtype=float), np.asarray(delta_deg, dtype=float)
    if any(x.shape != k0.shape or not np.isfinite(x).all() for x in (psi, delta)):
        raise ValueError("Supply one finite Ψ and Δ per wavelength")
    if np.any((psi < 0) | (psi >= 90)):
        raise ValueError("Ψ must be in [0, 90) degrees for finite ρ")
    measured = np.tan(np.deg2rad(psi)) * np.exp(1j * np.deg2rad(delta))
    lo, hi = map(float, bounds_nm)
    if not 0 <= lo < hi < np.inf:
        raise ValueError("Invalid thickness bounds")
    i = index(fit_layer_idx)
    if not 0 <= i < len(films):
        raise IndexError("Fit layer is outside the film stack")
    n, initial = films[i]

    def residual(x):
        films[i] = (n, x[0])
        diff = _rho(k0, films, ambient, substrate, angle_deg) - measured
        return np.concatenate((diff.real, diff.imag))

    # Resolve the shortest round-trip fringe, then refine all local minima.
    fringes = (hi - lo) * k0.max() * n.real / np.pi
    grid = np.linspace(lo, hi, max(9, int(np.ceil(8 * fringes)) + 1))
    costs = np.array([np.linalg.norm(residual([d])) for d in grid])
    if np.ptp(costs) <= 128 * np.finfo(float).eps * max(np.sqrt(k0.size), costs.max()):
        raise ValueError("Thickness is unobservable in this geometry")
    minima = (costs[1:-1] < costs[:-2]) & (costs[1:-1] <= costs[2:])
    starts = np.unique([lo, hi, np.clip(initial, lo, hi), *grid[1:-1][minima]])
    fits = (
        least_squares(residual, [start], bounds=(lo, hi), gtol=1e-13)
        for start in starts
    )
    best = min((f for f in fits if f.success), key=lambda f: f.cost, default=None)
    if best is None:
        raise RuntimeError("No thickness fit converged")
    return {
        "thickness_nm": float(best.x[0]),
        "rmse": float(np.sqrt(2 * best.cost / k0.size)),
    }
