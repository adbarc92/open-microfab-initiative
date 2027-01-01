"""Mock Hacker Fab stepper hardware and multi-tile exposure job generation.

Frames are indexed ``[row, col]`` with row 0 at minimum y. A DMD point ``q``,
measured from the frame centre, lands on the wafer at ``stage + distortion(q)``.
"""

from __future__ import annotations

import base64
import math
import zlib
from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np

from litho_warp.moire import estimate_moire_shift_um, generate_dual_grating_pattern
from litho_warp.warp import (
    apply_optical_distortion,
    invert_optical_distortion,
    seam_feather_weights,
)

_MARK_LENGTH_UM = 160.0
_MAX_COARSE_MOVES = 12
_MAX_FINE_MOVES = 20
_SUPERSAMPLE = 4
_MAX_SEGMENT_PX = 8.0


class InterlockError(RuntimeError):
    """An action was refused because it would expose resist unsafely."""


class MockStepperHardware:
    """Delta stage, fine XY flexure, alignment camera and UV shutter.

    The stage moves ``scale_error`` times the commanded distance in whole motor
    steps. The controller never sees the true position: it closes the loop on a
    coarse mark detector (micron noise), then on rendered Moire mark images.
    """

    def __init__(
        self,
        field_w_px: int = 1920,
        field_h_px: int = 1080,
        pixel_um: float = 0.54,
        scale_error: tuple[float, float] = (1.04, 0.97),
        *,
        stage_step_um: float = 0.5,
        flexure_range_um: float = 15.0,
        flexure_gain: float = 0.9,
        coarse_noise_um: float = 1.0,
        camera_noise: float = 0.02,
        seed: int = 0,
    ) -> None:
        if min(field_w_px, field_h_px) < 1 or min(pixel_um, stage_step_um, flexure_range_um) <= 0:
            raise ValueError("field, pixel, stage step and flexure range must be positive")
        self.field_px = (field_w_px, field_h_px)
        self.pixel_um = pixel_um
        self._enclosure_closed = True
        self.exposures: list[dict[str, float]] = []
        self._scale = np.asarray(scale_error, dtype=float)
        self._stage_step_um = stage_step_um
        self._flexure_range_um = flexure_range_um
        self._flexure_gain = flexure_gain
        self._coarse_noise_um = coarse_noise_um
        self._camera_noise = camera_noise
        self._rng = np.random.default_rng(seed)
        self._stage = np.zeros(2)
        self._flexure_cmd = np.zeros(2)
        self._aligned = False
        self._shutter_open = False

    @property
    def position_um(self) -> tuple[float, float]:
        """True simulated position, for checking results only."""
        x, y = self._stage + self._flexure_gain * self._flexure_cmd
        return float(x), float(y)

    @property
    def shutter_open(self) -> bool:
        return self._shutter_open

    @property
    def enclosure_closed(self) -> bool:
        return self._enclosure_closed

    @enclosure_closed.setter
    def enclosure_closed(self, closed: bool) -> None:
        self._enclosure_closed = bool(closed)
        if not closed:
            self.close_shutter()  # opening the door always drops the shutter

    def _begin_motion(self) -> None:
        if self._shutter_open:
            raise InterlockError("motion refused while the UV shutter is open")
        self._aligned = False

    def move_stage_um(self, dx_um: float, dy_um: float) -> None:
        """Open-loop relative stage move, including scale error and step rounding."""
        delta = np.array([dx_um, dy_um], dtype=float)
        if not np.all(np.isfinite(delta)):
            raise ValueError("stage move delta must be finite")
        self._begin_motion()
        steps = np.rint(delta / self._stage_step_um)
        self._stage = self._stage + steps * self._stage_step_um * self._scale

    def move_flexure_um(self, x_um: float, y_um: float) -> None:
        """Set the absolute flexure command; raises if it exceeds the travel."""
        self._begin_motion()
        command = np.array([x_um, y_um], dtype=float)
        if not np.all(np.abs(command) <= self._flexure_range_um):
            raise ValueError("flexure command exceeds the travel range")
        self._flexure_cmd = command

    def read_coarse_error_um(self, target_um: np.ndarray) -> np.ndarray:
        """Target minus position, as seen by the coarse mark detector."""
        noise = self._rng.normal(0.0, self._coarse_noise_um, 2)
        return np.asarray(target_um, dtype=float) - self.position_um + noise

    def read_moire_error_um(self, target_um: np.ndarray) -> np.ndarray:
        """Target minus position, from noisy camera images of the Moire marks."""
        shift = np.asarray(target_um, dtype=float) - self.position_um
        n_px = math.ceil(_MARK_LENGTH_UM / self.pixel_um)
        images = generate_dual_grating_pattern(
            (n_px, n_px),
            self.pixel_um,
            shift_x_um=shift[0],
            shift_y_um=shift[1],
            noise_std=self._camera_noise,
            rng=self._rng,
        )
        return np.array(estimate_moire_shift_um(*images, self.pixel_um))

    def move_closed_loop_um(
        self, target_x_um: float, target_y_um: float, tolerance_nm: float = 20.0
    ) -> tuple[float, float]:
        """Move to an absolute target and return the true position reached.

        Raises ``RuntimeError`` if the measured error does not settle within
        ``tolerance_nm`` on both axes; the shutter then stays locked out.
        """
        target = np.array([target_x_um, target_y_um], dtype=float)
        if not np.all(np.isfinite(target)):
            raise ValueError("target must be finite")
        if not (math.isfinite(tolerance_nm) and tolerance_nm > 0):
            raise ValueError("tolerance_nm must be positive and finite")
        self.move_flexure_um(0.0, 0.0)
        for _ in range(_MAX_COARSE_MOVES):
            error = self.read_coarse_error_um(target)
            if np.all(np.abs(error) <= 0.5 * self._flexure_range_um):
                break
            self.move_stage_um(*error)
        else:
            raise RuntimeError("coarse stage did not reach the flexure capture range")
        for _ in range(_MAX_FINE_MOVES):
            error = self.read_moire_error_um(target)
            if np.all(np.abs(error) * 1000.0 <= tolerance_nm):
                self._aligned = True
                return self.position_um
            self.move_flexure_um(*(self._flexure_cmd + error))
        raise RuntimeError("fine flexure loop did not converge")

    def open_shutter(self) -> None:
        if not self.enclosure_closed:
            raise InterlockError("UV shutter locked out: enclosure is open")
        if not self._aligned:
            raise InterlockError("UV shutter locked out: stage is not aligned and settled")
        self._shutter_open = True

    def close_shutter(self) -> None:
        self._shutter_open = False

    def expose(self, frame: np.ndarray, exposure_ms: float) -> None:
        """Expose one 8-bit frame at the current position and log its dose."""
        frame = np.asarray(frame)
        width, height = self.field_px
        if frame.dtype != np.uint8 or frame.ndim != 2 or frame.shape[0] == 0 or frame.shape[1] == 0:
            raise ValueError("frame must be a non-empty 2D uint8 array")
        if frame.shape[0] > height or frame.shape[1] > width:
            raise ValueError("frame is larger than the DMD field")
        if not (math.isfinite(exposure_ms) and exposure_ms > 0):
            raise ValueError("exposure_ms must be positive and finite")
        self.open_shutter()
        try:
            x, y = self.position_um
            dose = float(frame.sum(dtype=float)) / 255.0 * exposure_ms
            self.exposures.append({"x_um": x, "y_um": y, "dose_px_ms": dose})
        finally:
            self.close_shutter()


def _clip_to_box(points: np.ndarray, half: np.ndarray) -> np.ndarray:
    """Sutherland-Hodgman clip of an open polygon ring to ``|x|, |y| <= half``."""
    for axis in (0, 1):
        for sign in (1.0, -1.0):
            if len(points) == 0:
                return points
            inside = half[axis] - sign * points[:, axis]  # signed distance, >= 0 is kept
            out = []
            for i, (p, d) in enumerate(zip(points, inside, strict=True)):
                q, e = points[i - 1], inside[i - 1]
                if (d >= 0) != (e >= 0):
                    out.append(q + (p - q) * (e / (e - d)))
                if d >= 0:
                    out.append(p)
            points = np.array(out).reshape(-1, 2)
    return points


def _densify(points: np.ndarray, max_segment_um: float) -> np.ndarray:
    """Subdivide ring edges so that straight edges can follow the curved warp."""
    parts = []
    for p, q in zip(points, np.roll(points, -1, axis=0), strict=True):
        n = max(1, math.ceil(np.hypot(*(q - p)) / max_segment_um))
        parts.append(p + (q - p) * (np.arange(n) / n)[:, None])
    return np.concatenate(parts)


def _fill_polygon(canvas: np.ndarray, points: np.ndarray) -> None:
    """Set the samples of a boolean canvas whose centres have non-zero winding."""
    size = np.array(canvas.shape[::-1])
    lo = np.clip(np.floor(points.min(axis=0)), 0, size).astype(int)
    hi = np.clip(np.ceil(points.max(axis=0)), 0, size).astype(int)
    width, height = hi - lo
    if width == 0 or height == 0:
        return
    p = points - lo
    q = np.roll(p, -1, axis=0)
    # Edge i crosses the centres of rows first[i] ... last[i] - 1.
    first = np.clip(np.ceil(np.minimum(p[:, 1], q[:, 1]) - 0.5), 0, height).astype(int)
    last = np.clip(np.ceil(np.maximum(p[:, 1], q[:, 1]) - 0.5), 0, height).astype(int)
    count = last - first
    edge = np.repeat(np.arange(len(p)), count)
    row = np.arange(count.sum()) - np.repeat(np.cumsum(count) - count, count) + first[edge]
    t = (row + 0.5 - p[edge, 1]) / (q[edge, 1] - p[edge, 1])
    x = p[edge, 0] + t * (q[edge, 0] - p[edge, 0])
    col = np.clip(np.ceil(x - 0.5), 0, width).astype(int)
    winding = np.zeros((height, width + 1), dtype=np.int32)
    direction = np.where(q[edge, 1] > p[edge, 1], 1, -1).astype(np.int32)
    np.add.at(winding, (row, col), direction)
    filled = np.cumsum(winding, axis=1, dtype=np.int32)[:, :-1] != 0
    canvas[lo[1] : hi[1], lo[0] : hi[0]] |= filled


def _wafer_half_size(
    field_px: np.ndarray, pixel_um: float, origin: np.ndarray, model: Mapping[str, Any]
) -> np.ndarray:
    """Half-size of the centred wafer rectangle that the distorted DMD field covers."""
    half = 0.5 * field_px * pixel_um
    t = np.linspace(-1.0, 1.0, 65)
    reach = half.copy()
    for axis in (0, 1):
        for sign in (1.0, -1.0):
            edge = np.empty((t.size, 2))
            edge[:, axis], edge[:, 1 - axis] = sign * half[axis], t * half[1 - axis]
            landed = apply_optical_distortion(edge, model) - origin
            reach[axis] = min(reach[axis], float((sign * landed[:, axis]).min()))
    if np.any(reach <= 0.0):
        raise ValueError("distortion model mirrors or folds the exposure field")
    return reach


def build_multi_tile_job(
    polygons_um: Sequence[Mapping[str, Any]],
    field_w_um: float,
    field_h_um: float,
    overlap_um: float,
    pixel_um: float,
    distortion_model: Mapping[str, Any],
) -> dict[str, Any]:
    """Slice one mask layer into pre-distorted, seam-feathered DMD frames.

    The wafer tile is the largest centred rectangle (at most the nominal field)
    that the distorted DMD field covers, so overlapping tiles always sum to full
    dose. ``tiles`` holds every tile with its uint8 ``frame``. ``tile_grid`` and
    ``exposure_frames`` are JSON-serialisable; the latter skips blank tiles and
    stores each frame as base64 of zlib-compressed row-major bytes.
    """
    if not (
        math.isfinite(field_w_um)
        and math.isfinite(field_h_um)
        and math.isfinite(pixel_um)
        and math.isfinite(overlap_um)
        and min(field_w_um, field_h_um, pixel_um) > 0
        and overlap_um >= 0
    ):
        raise ValueError("field and pixel sizes must be positive and overlap_um non-negative")
    if 0.0 < overlap_um < 2.0 * pixel_um:
        raise ValueError(
            "nonzero overlap_um must be at least 2 * pixel_um to conserve seam dose without double exposure"
        )
    rings = [np.asarray(poly["points"], dtype=float) for poly in polygons_um]
    if not rings or any(r.ndim != 2 or r.shape[1] != 2 or len(r) < 3 for r in rings):
        raise ValueError("polygons_um must hold polygons of at least three (x, y) points")
    layers = {int(poly.get("layer", 0)) for poly in polygons_um}
    if len(layers) > 1:
        raise ValueError(f"one job exposes one mask layer, got layers {sorted(layers)}")
    vertices = np.concatenate(rings)
    if not np.all(np.isfinite(vertices)):
        raise ValueError("polygon coordinates must be finite")

    field_px = np.maximum(1, np.rint(np.array([field_w_um, field_h_um]) / pixel_um)).astype(int)
    origin = apply_optical_distortion(np.zeros((1, 2)), distortion_model)[0]
    half = _wafer_half_size(field_px, pixel_um, origin, distortion_model)
    if overlap_um > half.min():
        raise ValueError("overlap_um must not exceed half of the usable field")
    pitch = 2.0 * half - overlap_um
    lo, hi = vertices.min(axis=0), vertices.max(axis=0)
    counts = np.maximum(1, np.ceil((hi - lo - overlap_um) / pitch - 1e-9)).astype(int)
    first_center = 0.5 * (lo + hi) - 0.5 * (counts - 1) * pitch

    # Wafer position of every DMD pixel centre, relative to the tile centre.
    width, height = (int(n) for n in field_px)
    gx, gy = np.meshgrid(*((np.arange(n) + 0.5 - 0.5 * n) * pixel_um for n in (width, height)))
    dmd = np.column_stack([gx.ravel(), gy.ravel()])
    landed = (apply_optical_distortion(dmd, distortion_model) - origin).reshape(height, width, 2)
    overlap_px = max(1, round(overlap_um / pixel_um))
    ramp = seam_feather_weights(max(overlap_px, width), overlap_px)[1]
    knots = np.concatenate([[0.0], (np.arange(overlap_px) + 0.5) / overlap_px, [1.0]]) * overlap_um
    ramp = np.concatenate([[0.0], ramp, [1.0]])

    tiles: list[dict[str, Any]] = []
    frames: list[dict[str, Any]] = []
    for iy, ix in np.ndindex(int(counts[1]), int(counts[0])):
        index = np.array([ix, iy])
        center = first_center + index * pitch
        canvas = np.zeros((height * _SUPERSAMPLE, width * _SUPERSAMPLE), dtype=bool)
        for ring in rings:
            clipped = _clip_to_box(ring - center, half)
            if len(clipped) >= 3:
                edge_um = _densify(clipped, _MAX_SEGMENT_PX * pixel_um)
                warped = invert_optical_distortion(edge_um + origin, distortion_model)
                _fill_polygon(canvas, (warped / pixel_um + 0.5 * field_px) * _SUPERSAMPLE)
        dose = canvas.reshape(height, _SUPERSAMPLE, width, _SUPERSAMPLE).mean(axis=(1, 3))
        if overlap_um > 0:
            for axis in (0, 1):  # feather only the edges shared with a neighbour
                if index[axis] > 0:
                    dose *= np.interp(landed[..., axis] + half[axis], knots, ramp)
                if index[axis] < counts[axis] - 1:
                    dose *= np.interp(half[axis] - landed[..., axis], knots, ramp)
        frame = np.rint(dose * 255.0).astype(np.uint8)
        meta = {
            "tile_index": len(tiles),
            "col": ix,
            "row": iy,
            "stage_um": (center - origin).tolist(),
        }
        bounds = [*(center - half).tolist(), *(center + half).tolist()]
        tiles.append({**meta, "bounds_um": bounds, "frame": frame})
        if frame.any():
            data = base64.b64encode(zlib.compress(frame.tobytes())).decode("ascii")
            frames.append({**meta, "shape": [height, width], "data_zlib_b64": data})

    return {
        "tiles": tiles,
        "tile_grid": {
            "layer": layers.pop(),
            "cols": int(counts[0]),
            "rows": int(counts[1]),
            "pitch_um": pitch.tolist(),
            "tile_size_um": (2.0 * half).tolist(),
            "overlap_um": float(overlap_um),
            "pixel_um": float(pixel_um),
        },
        "exposure_frames": frames,
    }
