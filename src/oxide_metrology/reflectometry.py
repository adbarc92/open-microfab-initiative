"""Normal-incidence coherent thin-film optics. Lengths are in nm."""

from operator import index

import numpy as np
from scipy.optimize import least_squares


def _index(n):
    n = complex(n)
    if not np.isfinite(n) or n.real < 0 or n.imag < 0 or n == 0:
        raise ValueError("Use a nonzero passive refractive index n + i*k")
    return n


def _stack(wavelengths_nm, layers, n_ambient, n_substrate):
    wl = np.asarray(wavelengths_nm, dtype=float)
    if wl.ndim != 1 or not wl.size or not np.all(np.isfinite(wl) & (wl > 0)):
        raise ValueError("Wavelengths must be a positive finite vector")
    ambient = _index(n_ambient)
    if ambient.imag:
        raise ValueError("The incident medium must be transparent")
    films = [(_index(n), float(d)) for n, d in layers]
    if any(not np.isfinite(d) or d < 0 for _, d in films):
        raise ValueError("Thicknesses must be finite and nonnegative")
    return 2 * np.pi / wl, films, ambient.real, _index(n_substrate)


def _matrix(k0, films):
    product = np.broadcast_to(np.eye(2, dtype=complex), (k0.size, 2, 2))
    for n, thickness in films:
        # Scale the Abeles matrix by exp(i*delta). This factor cancels
        # in r and avoids exponentially growing waves in absorbing films.
        # The diagonal is scaled cos(delta), the off-diagonals use -i sin.
        s = -0.5 * np.expm1(2j * k0 * n * thickness)
        layer = np.empty_like(product)
        layer[:, 0, 0] = layer[:, 1, 1] = 1 - s
        layer[:, 0, 1] = s / n
        layer[:, 1, 0] = s * n
        product = product @ layer
    return product


def _reflectance(fields, ambient):
    e, h = fields.T
    r = (ambient * e - h) / (ambient * e + h)
    return np.clip(np.abs(r) ** 2, 0, 1)


def simulate_multilayer_reflectance(
    wavelengths_nm, layers, n_ambient=1.0, n_substrate=3.85
) -> np.ndarray:
    """Return power reflectance for (n + i*k, d) films, incident side first.

    Positive k denotes attenuation with the exp(-i*omega*t) convention.
    The substrate is semi-infinite and all media are nonmagnetic.
    """
    k0, films, ambient, substrate = _stack(
        wavelengths_nm, layers, n_ambient, n_substrate
    )
    fields = _matrix(k0, films) @ np.array([1, substrate])
    return _reflectance(fields, ambient)


def fit_film_thickness(
    wavelengths_nm,
    measured_r,
    layers_template,
    fit_layer_idx,
    bounds_nm=(5.0, 500.0),
    n_ambient=1.0,
    n_substrate=3.85,
) -> dict[str, float]:
    """Fit one film by bounded nonlinear least squares across fringe orders."""
    k0, films, ambient, substrate = _stack(
        wavelengths_nm, layers_template, n_ambient, n_substrate
    )
    measured = np.asarray(measured_r, dtype=float)
    if measured.shape != k0.shape or not np.all(np.isfinite(measured)):
        raise ValueError("Provide a finite reflectance for every wavelength")
    lo, hi = map(float, bounds_nm)
    if not 0 <= lo < hi < np.inf:
        raise ValueError("Invalid thickness bounds")
    i = index(fit_layer_idx)
    if not 0 <= i < len(films):
        raise IndexError("Fit layer is outside the film stack")
    n, initial = films[i]

    # Cache the fixed layers on either side of the unknown film.
    front = _matrix(k0, films[:i])
    back = _matrix(k0, films[i + 1 :]) @ np.array([1, substrate])

    def residual(x):
        matrix = front @ _matrix(k0, [(n, x[0])])
        fields = (matrix @ back[..., None])[..., 0]
        return _reflectance(fields, ambient) - measured

    # Sample at least four times per shortest interference fringe. Refine
    # each coarse minimum as well as the template and both boundary starts.
    fringes = (hi - lo) * n.real * k0.max() / np.pi
    grid = np.linspace(lo, hi, max(9, int(np.ceil(4 * fringes)) + 1))
    costs = np.array([np.linalg.norm(residual([d])) for d in grid])
    # For index-matched films only roundoff changes the residual norm.
    if np.ptp(costs) <= 64 * np.finfo(float).eps * np.sqrt(measured.size):
        raise ValueError("Thickness has no measurable effect on reflectance")
    minima = (costs[1:-1] < costs[:-2]) & (costs[1:-1] <= costs[2:])
    starts = np.unique([lo, hi, np.clip(initial, lo, hi), *grid[1:-1][minima]])
    fits = (
        least_squares(residual, [start], bounds=(lo, hi), gtol=1e-13)
        for start in starts
    )
    best = min((fit for fit in fits if fit.success), key=lambda f: f.cost, default=None)
    if best is None:
        raise RuntimeError("No thickness fit converged")
    return {
        "thickness_nm": float(best.x[0]),
        "rmse": float(np.sqrt(np.mean(best.fun**2))),
    }
