"""Dual-frequency grating marks and heterodyne phase metrology.

A mark is a superposition of two sinusoidal gratings with periods ``p1`` and
``p2``. Each grating phase gives the shift modulo its own period with nanometre
precision; the phase *difference* gives it modulo the much longer synthetic
period ``P_s = p1 * p2 / |p2 - p1|`` (136 um for 8.0 / 8.5 um), which resolves
the integer fringe order.

Shifts are measured relative to the image centre, so a small camera
magnification error does not couple into the estimate to first order.
"""

from __future__ import annotations

import numpy as np

_TWO_PI = 2.0 * np.pi
_OFFSET = 0.5
_TONE_AMPLITUDE = 0.25
_MIN_RELATIVE_TONE = 1e-6
_MAX_LEAKAGE_COND = 1e4


def _axis_um(n_px: int, pixel_um: float) -> np.ndarray:
    """Pixel-centre coordinates with the origin at the image centre."""
    return (np.arange(n_px) - 0.5 * (n_px - 1)) * pixel_um


def _wrap(phase: float) -> float:
    """Wrap a phase to [-pi, pi)."""
    return (phase + np.pi) % _TWO_PI - np.pi


def _check_geometry(pixel_um: float, p1_um: float, p2_um: float) -> None:
    if not (pixel_um > 0 and p1_um > 0 and p2_um > 0):
        raise ValueError("pixel_um, p1_um and p2_um must be positive")
    if p1_um == p2_um:
        raise ValueError("p1_um and p2_um must differ to form a synthetic period")
    if min(p1_um, p2_um) <= 2.0 * pixel_um:
        raise ValueError("grating period is below the Nyquist limit of the camera")


def generate_dual_grating_pattern(
    shape: tuple[int, int],
    pixel_um: float,
    p1_um: float = 8.0,
    p2_um: float = 8.5,
    shift_x_um: float = 0.0,
    shift_y_um: float = 0.0,
    noise_std: float = 0.0,
    rng: np.random.Generator | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Render the X and Y dual-frequency marks as seen by the alignment camera.

    The noise-free intensity spans [0, 1]. ``noise_std`` is additive Gaussian
    noise in the same units; it is not clipped, since clipping would bias the
    fringe harmonics. Pass a seeded ``rng`` for reproducible noise.
    """
    _check_geometry(pixel_um, p1_um, p2_um)
    if noise_std < 0:
        raise ValueError("noise_std must be non-negative")
    rows, cols = shape

    def profile(n_px: int, shift_um: float) -> np.ndarray:
        u = _axis_um(n_px, pixel_um) - shift_um
        return _OFFSET + _TONE_AMPLITUDE * (
            np.cos(_TWO_PI * u / p1_um) + np.cos(_TWO_PI * u / p2_um)
        )

    img_x = np.tile(profile(cols, shift_x_um), (rows, 1))
    img_y = np.tile(profile(rows, shift_y_um)[:, None], (1, cols))
    if noise_std > 0:
        rng = np.random.default_rng() if rng is None else rng
        img_x = img_x + rng.normal(0.0, noise_std, img_x.shape)
        img_y = img_y + rng.normal(0.0, noise_std, img_y.shape)
    return img_x, img_y


def _tone_phasors(
    profile: np.ndarray, pixel_um: float, p1_um: float, p2_um: float
) -> tuple[complex, complex]:
    """Complex amplitudes of both gratings from a Hanning-windowed DFT.

    The DFT is evaluated exactly at 0, +-1/p1 and +-1/p2 rather than on the FFT
    grid. A practical mark is only about one synthetic period long, so the two
    tones sit inside each other's Hanning main lobe and the raw DFT phases are
    biased. The leakage is known exactly (it is the window transform at the
    frequency differences), so it is removed by solving the 5x5 linear system
    ``leakage @ amplitudes = dft``.
    """
    x = _axis_um(profile.size, pixel_um)
    window = np.hanning(profile.size)
    window = window / window.sum()
    freqs = np.array([0.0, 1.0 / p1_um, -1.0 / p1_um, 1.0 / p2_um, -1.0 / p2_um])
    kernel = np.exp(-1j * _TWO_PI * np.outer(freqs, x))

    dft = kernel @ (window * profile)
    leakage = (kernel * window) @ kernel.conj().T
    if np.linalg.cond(leakage) > _MAX_LEAKAGE_COND:
        raise ValueError("mark is too short to separate the two grating frequencies")
    amplitudes = np.linalg.solve(leakage, dft)

    a1, a2 = complex(amplitudes[1]), complex(amplitudes[3])
    floor = _MIN_RELATIVE_TONE * max(float(np.abs(profile).max()), np.finfo(float).tiny)
    if min(abs(a1), abs(a2)) <= floor:
        raise ValueError("grating fringes not detected in the mark image")
    return a1, a2


def _estimate_axis_shift_um(
    profile: np.ndarray, pixel_um: float, p1_um: float, p2_um: float
) -> float:
    if profile.size < 4 or not np.all(np.isfinite(profile)):
        raise ValueError("mark profile must be finite and at least 4 pixels long")
    a1, a2 = _tone_phasors(profile, pixel_um, p1_um, p2_um)

    # cos(2 pi (x - s) / p) has positive-frequency phase -2 pi s / p.
    phi1, phi2 = -np.angle(a1), -np.angle(a2)
    fine1_um = phi1 / _TWO_PI * p1_um
    fine2_um = phi2 / _TWO_PI * p2_um

    # Heterodyne: phi1 - phi2 = 2 pi s (1/p1 - 1/p2), unambiguous over +-P_s/2.
    signed_synthetic_um = p1_um * p2_um / (p2_um - p1_um)
    coarse_um = _wrap(phi1 - phi2) / _TWO_PI * signed_synthetic_um

    s1_um = fine1_um + p1_um * np.round((coarse_um - fine1_um) / p1_um)
    s2_um = fine2_um + p2_um * np.round((coarse_um - fine2_um) / p2_um)

    # Reject ambiguous fringe orders: both gratings must agree with each other
    # and stay well away from the half-period rounding boundary against coarse_um.
    if abs(coarse_um - s1_um) > 0.4 * p1_um or abs(coarse_um - s2_um) > 0.4 * p2_um:
        raise ValueError("ambiguous fringe order near half-period rounding boundary")
    if abs(s1_um - s2_um) > 0.35 * abs(p2_um - p1_um):
        raise ValueError("inconsistent fringe order: grating phases are too noisy")

    # Equal additive noise gives sigma_s proportional to period / amplitude.
    w1, w2 = (abs(a1) / p1_um) ** 2, (abs(a2) / p2_um) ** 2
    return float((w1 * s1_um + w2 * s2_um) / (w1 + w2))


def estimate_moire_shift_um(
    img_x: np.ndarray,
    img_y: np.ndarray,
    pixel_um: float,
    p1_um: float = 8.0,
    p2_um: float = 8.5,
) -> tuple[float, float]:
    """Recover ``(shift_x_um, shift_y_um)`` from a pair of dual-frequency marks.

    The result is unambiguous for shifts within half the synthetic period
    (+-68 um for 8.0 / 8.5 um); larger shifts alias and need a coarse lock first.
    Raises ``ValueError`` if the fringes are missing or mutually inconsistent.
    """
    _check_geometry(pixel_um, p1_um, p2_um)
    img_x = np.asarray(img_x, dtype=float)
    img_y = np.asarray(img_y, dtype=float)
    if img_x.ndim != 2 or img_y.ndim != 2:
        raise ValueError("img_x and img_y must be 2D images")
    # Averaging along the grating lines is the optimal reduction for white noise.
    return (
        _estimate_axis_shift_um(img_x.mean(axis=0), pixel_um, p1_um, p2_um),
        _estimate_axis_shift_um(img_y.mean(axis=1), pixel_um, p1_um, p2_um),
    )


def validate_mirrored_marks(
    shift_pos_um: float, shift_neg_um: float, max_disagreement_nm: float = 80.0
) -> tuple[bool, float, float]:
    """Compare a mirrored mark pair to catch asymmetric resist coating.

    Returns ``(is_valid, mean_shift_um, disagreement_nm)``. Non-finite readings
    are rejected.
    """
    disagreement_nm = abs(float(shift_pos_um) - float(shift_neg_um)) * 1000.0
    mean_um = 0.5 * (float(shift_pos_um) + float(shift_neg_um))
    # 1e-6 nm absorbs float round-off for pairs exactly at the limit.
    is_valid = bool(disagreement_nm <= max_disagreement_nm + 1e-6)
    return is_valid, mean_um, disagreement_nm
