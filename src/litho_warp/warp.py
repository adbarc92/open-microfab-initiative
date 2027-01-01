"""Lens-distortion calibration, inverse warp and DMD exposure decomposition.

Distortion model, with ``u = (src - center) / scale`` and ``r2 = |u|^2``::

    dst = offset + affine @ (src - center) + scale * D(u)
    D_x = u_x (k1 r2 + k2 r2^2) + 2 p1 u_x u_y + p2 (r2 + 2 u_x^2)
    D_y = u_y (k1 r2 + k2 r2^2) + p1 (r2 + 2 u_y^2) + 2 p2 u_x u_y

The Brown-Conrady term is added to the affine term, so the fit is linear in all
ten parameters and has a unique least-squares solution. The coefficients are
dimensionless and refer to the normalisation radius ``scale``.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np

_N_PARAMS = 10
_NEWTON_MAX_ITER = 50
_NEWTON_TOL_UM = 1e-7


def _as_points(pts_um: np.ndarray, name: str) -> np.ndarray:
    pts = np.asarray(pts_um, dtype=float)
    if pts.ndim != 2 or pts.shape[1] != 2:
        raise ValueError(f"{name} must have shape (N, 2)")
    if not np.all(np.isfinite(pts)):
        raise ValueError(f"{name} must be finite")
    return pts


def _brown_conrady_basis(u: np.ndarray) -> np.ndarray:
    """Basis of shape (N, 2, 4) for the coefficients (k1, k2, p1, p2)."""
    x, y = u[:, 0], u[:, 1]
    r2 = x * x + y * y
    basis_x = np.stack([x * r2, x * r2**2, 2 * x * y, r2 + 2 * x * x], axis=-1)
    basis_y = np.stack([y * r2, y * r2**2, r2 + 2 * y * y, 2 * x * y], axis=-1)
    return np.stack([basis_x, basis_y], axis=1)


def _brown_conrady_jacobian(u: np.ndarray, coeffs: np.ndarray) -> np.ndarray:
    """dD/du of shape (N, 2, 2)."""
    k1, k2, p1, p2 = coeffs
    x, y = u[:, 0], u[:, 1]
    r2 = x * x + y * y
    radial = k1 * r2 + k2 * r2**2
    slope = 2.0 * (k1 + 2.0 * k2 * r2)  # d(radial)/dx = slope * x
    jac = np.empty((u.shape[0], 2, 2))
    jac[:, 0, 0] = radial + slope * x * x + 2 * p1 * y + 6 * p2 * x
    jac[:, 1, 1] = radial + slope * y * y + 6 * p1 * y + 2 * p2 * x
    jac[:, 0, 1] = jac[:, 1, 0] = slope * x * y + 2 * p1 * x + 2 * p2 * y
    return jac


def _unpack(
    model: Mapping[str, Any],
) -> tuple[np.ndarray, np.ndarray, np.ndarray, float, np.ndarray]:
    return (
        np.asarray(model["affine"], dtype=float),
        np.asarray(model["offset_um"], dtype=float),
        np.asarray(model["center_um"], dtype=float),
        float(model["scale_um"]),
        np.array([model["k1"], model["k2"], model["p1"], model["p2"]], dtype=float),
    )


def fit_optical_distortion(
    src_pts_um: np.ndarray,
    dst_pts_um: np.ndarray,
    *,
    center_um: Sequence[float] = (0.0, 0.0),
) -> dict[str, Any]:
    """Least-squares fit of the affine + Brown-Conrady map ``src -> dst``.

    ``center_um`` is the optical axis in source coordinates. It is an input
    because a small centre error is almost indistinguishable from the tangential
    terms, so fitting both would be ill-conditioned.

    The returned model is JSON-serialisable. ``rms_residual_nm`` is the RMS
    radial residual on the calibration points.
    """
    src = _as_points(src_pts_um, "src_pts_um")
    dst = _as_points(dst_pts_um, "dst_pts_um")
    if src.shape != dst.shape:
        raise ValueError("src_pts_um and dst_pts_um must have the same shape")
    center = np.asarray(center_um, dtype=float)
    if center.shape != (2,) or not np.all(np.isfinite(center)):
        raise ValueError("center_um must be two finite coordinates")

    rel = src - center
    scale = float(np.hypot(rel[:, 0], rel[:, 1]).max(initial=0.0))
    if scale == 0.0:
        raise ValueError("calibration points must span the field")
    u = rel / scale

    # Unknowns: a00, a01, tx, a10, a11, ty, k1, k2, p1, p2. Solving in units of
    # `scale` keeps every column of the design matrix of order one.
    design = np.zeros((u.shape[0], 2, _N_PARAMS))
    design[:, 0, 0:2] = u
    design[:, 0, 2] = 1.0
    design[:, 1, 3:5] = u
    design[:, 1, 5] = 1.0
    design[:, :, 6:] = _brown_conrady_basis(u)
    params, _, rank, _ = np.linalg.lstsq(
        design.reshape(-1, _N_PARAMS), dst.ravel() / scale, rcond=None
    )
    if rank < _N_PARAMS:
        raise ValueError("calibration points do not constrain all 10 model parameters")

    model: dict[str, Any] = {
        "affine": [params[0:2].tolist(), params[3:5].tolist()],
        "offset_um": [float(params[2] * scale), float(params[5] * scale)],
        "center_um": center.tolist(),
        "scale_um": scale,
        "k1": float(params[6]),
        "k2": float(params[7]),
        "p1": float(params[8]),
        "p2": float(params[9]),
    }
    residual = apply_optical_distortion(src, model) - dst
    model["rms_residual_nm"] = float(np.sqrt(np.mean(np.sum(residual**2, axis=1))) * 1000.0)
    return model


def apply_optical_distortion(pts_um: np.ndarray, model: Mapping[str, Any]) -> np.ndarray:
    """Map source points through the fitted distortion model."""
    pts = _as_points(pts_um, "pts_um")
    affine, offset, center, scale, coeffs = _unpack(model)
    rel = pts - center
    return offset + rel @ affine.T + scale * (_brown_conrady_basis(rel / scale) @ coeffs)


def invert_optical_distortion(target_pts_um: np.ndarray, model: Mapping[str, Any]) -> np.ndarray:
    """Find the source points that the model maps onto ``target_pts_um``.

    Newton iteration with the analytic Jacobian, started from the affine
    inverse. Raises ``RuntimeError`` if it does not converge, or if a solution
    lies beyond the radius where the distortion folds the field over.
    """
    target = _as_points(target_pts_um, "target_pts_um")
    affine, offset, center, scale, coeffs = _unpack(model)
    affine_det = np.linalg.det(affine)
    if affine_det == 0.0:
        raise ValueError("affine part of the model is singular")

    pts = center + np.linalg.solve(affine, (target - offset).T).T
    for _ in range(_NEWTON_MAX_ITER):
        residual = apply_optical_distortion(pts, model) - target
        jac = affine + _brown_conrady_jacobian((pts - center) / scale, coeffs)
        if np.all(np.abs(residual) < _NEWTON_TOL_UM):
            # Verify the solution lies in the invertible region connected to the optical center
            # (catches double-folded radial models whose Jacobian flips sign twice).
            rel = (pts - center) / scale
            for alpha in (0.2, 0.4, 0.6, 0.8, 1.0):
                jac_a = affine + _brown_conrady_jacobian(alpha * rel, coeffs)
                if np.any(np.linalg.det(jac_a) * affine_det <= 0.0):
                    raise RuntimeError("target lies outside the invertible region of the model")
            return pts
        try:
            pts = pts - np.linalg.solve(jac, residual[..., None])[..., 0]
        except np.linalg.LinAlgError as exc:
            raise RuntimeError("distortion model is singular at a target point") from exc
        if not np.all(np.isfinite(pts)):
            break
    raise RuntimeError("distortion inversion did not converge")


def generate_subpixel_passes(mask_2x: np.ndarray) -> list[np.ndarray]:
    """Split a 2x supersampled mask into four half-pixel-stepped DMD frames.

    Frames are ordered ``(dy, dx) = (0,0), (0,1), (1,0), (1,1)``, where each
    step is half a projected DMD pixel. Every fine sample lands in exactly one
    frame, so the total dose is preserved.
    """
    mask = np.asarray(mask_2x, dtype=float)
    if mask.ndim != 2 or mask.shape[0] % 2 or mask.shape[1] % 2:
        raise ValueError("mask_2x must be 2D with even dimensions")
    return [mask[dy::2, dx::2].copy() for dy in (0, 1) for dx in (0, 1)]


def seam_feather_weights(tile_width_px: int, overlap_px: int) -> tuple[np.ndarray, np.ndarray]:
    """Complementary linear dose ramps across the overlap of two stitched tiles.

    Returns ``(left_tile_right_edge_weights, right_tile_left_edge_weights)``.
    The ramps are sampled at pixel centres, so they are mirror images of each
    other and sum to one at every pixel.
    """
    if not 0 < overlap_px <= tile_width_px:
        raise ValueError("overlap_px must be in [1, tile_width_px]")
    right = (np.arange(overlap_px) + 0.5) / overlap_px
    return 1.0 - right, right
