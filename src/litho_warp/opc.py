"""Partially coherent aerial-image simulation and grayscale inverse lithography.

Abbe formulation: the condenser is a uniform disk of mutually incoherent source
points ``s`` with ``|s| <= sigma * NA / lambda``. Input masks represent linear
normalized exposure dose (intensity transmittance) ``d in [0, 1]`` so grayscale
frames share exact dose semantics with :class:`litho_warp.stepper_hal.MockStepperHardware`
(a uniform dose ``d`` images to open-frame intensity ``I = d``, and binary ``0/1``
masks are unchanged under ``E_mask = sqrt(d)``)::

    E_s = IFFT[ P(f + s) * FFT[sqrt(dose)] ],    I = mean_s |E_s|^2
    P(f) = (|f| <= NA / lambda) * exp(i pi lambda z |f|^2)

Source pupils are streamed one source point at a time to bound peak memory even
at full 4K DMD frames. The FFT makes the field periodic, so masks need a dark
guard band of about ``lambda / NA`` to behave as isolated frames.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

_SOURCE_POINTS_ACROSS = 9
_STEP_GROWTH = 1.3
_STEP_SHRINK = 0.5


def _as_mask(mask: np.ndarray, name: str) -> np.ndarray:
    arr = np.asarray(mask, dtype=float)
    if arr.ndim != 2 or arr.size == 0:
        raise ValueError(f"{name} must be a non-empty 2D array")
    if not np.all((arr >= 0.0) & (arr <= 1.0)):
        raise ValueError(f"{name} transmission must lie in [0, 1]")
    return arr


def _optical_grid(
    shape: tuple[int, int],
    pixel_um: float,
    wavelength_nm: float,
    na: float,
    defocus_um: float,
    sigma: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, float, float, float]:
    """Validate optical parameters and return compact frequency grids + source points."""
    if not (
        math.isfinite(pixel_um)
        and math.isfinite(wavelength_nm)
        and math.isfinite(na)
        and math.isfinite(sigma)
        and pixel_um > 0
        and wavelength_nm > 0
        and 0 < na < 1
        and 0 <= sigma <= 1
    ):
        raise ValueError("need pixel_um > 0, wavelength_nm > 0, 0 < na < 1 and 0 <= sigma <= 1")
    if not math.isfinite(defocus_um):
        raise ValueError("defocus_um must be finite")
    wavelength_um = wavelength_nm * 1e-3
    cutoff = na / wavelength_um
    max_pixel_um = 0.5 / (cutoff * (1.0 + sigma))
    if pixel_um > max_pixel_um:
        raise ValueError(
            f"pixel_um={pixel_um} undersamples the optics; supersample to <= {max_pixel_um:.3f} um"
        )

    # Midpoint samples of the source disk; the odd count keeps the on-axis point.
    n = _SOURCE_POINTS_ACROSS
    ticks = (2.0 * np.arange(n) + 1.0 - n) / n
    sx, sy = (g.ravel() for g in np.meshgrid(ticks, ticks))
    in_disk = np.hypot(sx, sy) <= 1.0
    source = np.column_stack([sx, sy])[in_disk] * sigma * cutoff if sigma > 0 else np.zeros((1, 2))

    fy = np.fft.fftfreq(shape[0], pixel_um)[:, None]
    fx = np.fft.fftfreq(shape[1], pixel_um)[None, :]
    return fx, fy, source, cutoff, wavelength_um, defocus_um


def _iter_pupils(
    grid: tuple[np.ndarray, np.ndarray, np.ndarray, float, float, float],
):
    """Yield shifted pupil ``P(f + s)`` one source point at a time to bound RAM."""
    fx, fy, source, cutoff, wavelength_um, defocus_um = grid
    cutoff2 = cutoff**2 * (1.0 + 1e-12)
    defocus_coeff = 1j * np.pi * wavelength_um * defocus_um
    for shift_x, shift_y in source:
        f2 = (fx + shift_x) ** 2 + (fy + shift_y) ** 2
        inside = f2 <= cutoff2
        if defocus_um != 0.0:
            pupil = np.zeros(f2.shape, dtype=np.complex128)
            pupil[inside] = np.exp(defocus_coeff * f2[inside])
            yield pupil
        else:
            yield inside


def _intensity(
    amplitude: np.ndarray,
    grid: tuple[np.ndarray, np.ndarray, np.ndarray, float, float, float],
) -> np.ndarray:
    spectrum = np.fft.fft2(amplitude)
    total = np.zeros(amplitude.shape, dtype=np.float64)
    n_src = len(grid[2])
    for pupil in _iter_pupils(grid):
        field = np.fft.ifft2(spectrum * pupil)
        total += field.real**2 + field.imag**2
    return total / n_src


def _intensity_vjp(
    amplitude: np.ndarray,
    grid: tuple[np.ndarray, np.ndarray, np.ndarray, float, float, float],
    dl_di: np.ndarray,
) -> np.ndarray:
    """Adjoint of :func:`_intensity`: maps ``dL/dI`` to ``dL/damplitude``."""
    spectrum = np.fft.fft2(amplitude)
    back = np.zeros(amplitude.shape, dtype=np.complex128)
    n_src = len(grid[2])
    for pupil in _iter_pupils(grid):
        field = np.fft.ifft2(spectrum * pupil)
        weighted = np.fft.fft2(dl_di * field)
        if np.iscomplexobj(pupil):
            back += np.conj(pupil) * weighted
        else:
            back += weighted * pupil
    return 2.0 * np.fft.ifft2(back).real / n_src


def simulate_aerial_image(
    mask: np.ndarray,
    pixel_um: float,
    wavelength_nm: float = 410.0,
    na: float = 0.45,
    defocus_um: float = 0.0,
    sigma: float = 0.5,
) -> np.ndarray:
    """Aerial intensity of a linear-dose mask in ``[0, 1]``, normalised to open-frame dose.

    A uniform grayscale dose ``d`` produces intensity ``I = d`` (field amplitude
    ``sqrt(d)``), matching :meth:`MockStepperHardware.expose` dose semantics; binary
    ``0/1`` masks are unaffected. ``sigma`` is the partial coherence factor (0 is
    fully coherent). Raises ``ValueError`` if ``pixel_um`` cannot represent the
    optical passband.
    """
    arr = _as_mask(mask, "mask")
    grid = _optical_grid(arr.shape, pixel_um, wavelength_nm, na, defocus_um, sigma)
    return _intensity(np.sqrt(arr), grid)


def _edge_placement_error_px(
    aerial: np.ndarray, target: np.ndarray, threshold: float, cap_px: float
) -> float:
    """Mean distance from each target edge to the nearest same-polarity print edge.

    Measured along rows and columns with sub-pixel threshold crossings. Edges
    that do not print within ``cap_px`` count as ``cap_px``.
    """
    errors: list[np.ndarray] = []
    for level, wanted in ((aerial - threshold, target > 0.5), (aerial.T - threshold, target.T > 0.5)):
        wanted_step = np.diff(wanted.astype(np.int8), axis=1)
        printed_step = np.diff((level > 0.0).astype(np.int8), axis=1)
        for row in np.flatnonzero(wanted_step.any(axis=1)):
            for polarity in (1, -1):
                edges = np.flatnonzero(wanted_step[row] == polarity) + 0.5
                j = np.flatnonzero(printed_step[row] == polarity)
                crossings = j + level[row, j] / (level[row, j] - level[row, j + 1])
                distance = np.abs(edges[:, None] - crossings[None, :])
                errors.append(distance.min(axis=1, initial=cap_px))
    return float(np.concatenate(errors).mean()) if errors else 0.0


def optimize_grayscale_opc(
    target_mask: np.ndarray,
    pixel_um: float,
    wavelength_nm: float = 410.0,
    na: float = 0.45,
    resist_threshold: float = 0.35,
    n_iters: int = 25,
    lr: float = 0.4,
    *,
    sigma: float = 0.5,
    resist_steepness: float = 25.0,
) -> dict[str, Any]:
    """Optimise an 8-bit grayscale dose mask so that the resist prints the target.

    Projected gradient descent on the MSE between the target and the resist
    image ``sigmoid(resist_steepness * (I - resist_threshold))``. ``lr`` is the
    initial step of the most sensitive pixel, in units of full dose; the step
    then adapts, and only improving steps are kept. Every candidate is scored
    after 8-bit quantisation, so the reported metrics describe ``dose_mask_u8``
    itself. For a binary target, ``mse_after`` can therefore never exceed
    ``mse_before``; the two are equal only if no step improves the print.
    """
    target = _as_mask(target_mask, "target_mask")
    if not (
        math.isfinite(resist_threshold)
        and math.isfinite(resist_steepness)
        and math.isfinite(lr)
        and 0 < resist_threshold < 1
        and resist_steepness > 0
        and lr > 0
        and n_iters >= 1
    ):
        raise ValueError("need 0 < resist_threshold < 1 and positive resist_steepness, lr, n_iters")
    grid = _optical_grid(target.shape, pixel_um, wavelength_nm, na, 0.0, sigma)

    def evaluate_amp(amp: np.ndarray) -> tuple[np.ndarray, np.ndarray, float]:
        aerial = _intensity(amp, grid)
        z = np.clip(-resist_steepness * (aerial - resist_threshold), -500.0, 500.0)
        resist = 1.0 / (1.0 + np.exp(z))
        return aerial, resist, float(np.mean((resist - target) ** 2))

    def gradient_amp(amp: np.ndarray, resist: np.ndarray) -> np.ndarray:
        dl_di = 2.0 / target.size * (resist - target) * resist_steepness * resist * (1.0 - resist)
        return _intensity_vjp(amp, grid, dl_di)

    aerial_before, _, mse_before = evaluate_amp(np.sqrt(target))
    amp = np.sqrt(target)
    dose_u8 = np.rint(target * 255.0).astype(np.uint8)
    quant_amp = np.sqrt(dose_u8 / 255.0)
    aerial_after, resist, mse_after = evaluate_amp(quant_amp)
    grad = gradient_amp(quant_amp, resist)
    step = lr
    for _ in range(n_iters):
        # Optimize field amplitude u in [0, 1] with linear DMD dose = u**2 (consistent with HAL).
        pinned = ((amp <= 0.0) & (grad > 0.0)) | ((amp >= 1.0) & (grad < 0.0))
        descent = np.where(pinned, 0.0, grad)
        peak = float(np.abs(descent).max())
        if peak == 0.0:
            break
        trial_amp = np.clip(amp - step * descent / peak, 0.0, 1.0)
        trial_u8 = np.rint((trial_amp**2) * 255.0).astype(np.uint8)
        trial_q_amp = np.sqrt(trial_u8 / 255.0)
        aerial, resist, mse = evaluate_amp(trial_q_amp)
        if mse < mse_after:
            amp, dose_u8, aerial_after, mse_after = trial_amp, trial_u8, aerial, mse
            grad = gradient_amp(trial_q_amp, resist)
            step *= _STEP_GROWTH
        else:
            step *= _STEP_SHRINK

    cap_px = wavelength_nm * 1e-3 / na / pixel_um
    return {
        "dose_mask_u8": dose_u8,
        "aerial_before": aerial_before,
        "aerial_after": aerial_after,
        "epe_before_px": _edge_placement_error_px(aerial_before, target, resist_threshold, cap_px),
        "epe_after_px": _edge_placement_error_px(aerial_after, target, resist_threshold, cap_px),
        "mse_before": mse_before,
        "mse_after": mse_after,
    }
