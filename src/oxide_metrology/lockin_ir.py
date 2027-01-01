"""Single-frequency lock-in thermography for uniformly sampled frames."""

from operator import index

import numpy as np


def _angles(n_frames, fps, f_mod_hz):
    if n_frames < 3 or not np.isfinite(fps) or not 0 < f_mod_hz < fps / 2:
        raise ValueError("Need at least three frames and modulation below Nyquist")
    return (2 * np.pi * f_mod_hz / fps) * np.arange(n_frames)


def generate_synthetic_lit_stack(
    shape,
    n_frames,
    fps,
    f_mod_hz,
    hotspot_xy,
    signal_mk=15.0,
    noise_mk=50.0,
    phase_rad=0.4,
    rng=None,
) -> np.ndarray:
    """Simulate a pixel-confined sinusoidal temperature change in mK.

    Shape is (height, width). Signal is peak amplitude, noise is independent
    Gaussian read noise (RMS), and phase is relative to a cosine at frame 0.
    """
    height, width = map(index, shape)
    x, y = map(index, hotspot_xy)
    if not (0 <= x < width and 0 <= y < height):
        raise ValueError("Hotspot must be inside the image")
    if (
        not np.isfinite([signal_mk, noise_mk, phase_rad]).all()
        or min(signal_mk, noise_mk) < 0
    ):
        raise ValueError("Use finite phase and nonnegative finite amplitudes")
    theta = _angles(index(n_frames), fps, f_mod_hz)
    frames = np.random.default_rng(rng).normal(0, noise_mk, (n_frames, height, width))
    frames[:, y, x] += signal_mk * np.cos(theta + phase_rad)
    return frames


def demodulate_lockin(frames, fps, f_mod_hz) -> dict:
    """Fit DC + I*cos(theta) - Q*sin(theta) at every pixel.

    Phase is atan2(Q, I) in radians. SNR is a linear power ratio for a
    localized source, estimated from excess peak power over the mean
    demodulated power of the remaining (assumed background) pixels.
    """
    data = np.asarray(frames, dtype=float)
    if data.ndim != 3 or not data.size or not np.isfinite(data).all():
        raise ValueError("Expected finite frames with shape (time, height, width)")
    theta = _angles(len(data), fps, f_mod_hz)
    # Joint regression removes DC leakage and accounts for nonorthogonal
    # references when acquisition spans a fractional number of periods.
    basis = np.column_stack((np.cos(theta), -np.sin(theta), np.ones_like(theta)))
    pixels = (data - data[0]).reshape(len(data), -1)
    coefficients, _, rank, _ = np.linalg.lstsq(basis, pixels, rcond=None)
    if rank < 3:
        raise ValueError("Insufficient phase coverage")
    i, q = coefficients[:2].reshape(2, *data.shape[1:])
    amplitude = np.hypot(i, q)
    peak = amplitude.argmax()
    y, x = np.unravel_index(peak, amplitude.shape)
    background = np.delete(amplitude, peak)
    noise_power = np.mean(background**2) if background.size else 0.0
    peak_power = amplitude[y, x] ** 2
    if noise_power:
        snr = max(0.0, peak_power / noise_power - 1.0)
    else:
        snr = np.inf if peak_power else 0.0
    return {
        "amplitude_map": amplitude,
        "phase_map": np.arctan2(q, i),
        "peak_xy": (int(x), int(y)),
        "snr": float(snr),
    }
