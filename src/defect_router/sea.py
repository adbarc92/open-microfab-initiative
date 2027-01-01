"""Testable NAND2 sea: defect generation, multiplexed BIST and yield model.

Fabric: every site spans ``TRACKS_PER_SITE`` x ``TRACKS_PER_SITE`` routing tiles on both M2
(horizontal) and M3 (vertical). A blocked track is one tile ``{"layer", "y", "x"}`` of unusable
metal, where ``y``/``x`` are global track indices. Site pins land on M2 at ``PIN_OFFSETS``.
"""

from __future__ import annotations

import math
from itertools import cycle, islice

import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.stats import binom, norm

DEFECT_MAP_SCHEMA = "open-microfab/defect-map/v1"
TRACKS_PER_SITE = 4
PIN_OFFSETS = {"A": (1, 0), "B": (1, 2), "Y": (3, 1)}  # (dy, dx) within a site
LAYERS = ("M2", "M3")

_NAND_DEVICES = 4  # transistor order per site: PA, PB, NA, NB, then series test-access devices
_CONTROL_PADS = 6  # VDD, GND, CLK, A, B, sense
_FINAL_METAL_PER_GATE = 4  # wafer-unique final-metal features per gate that must all be good
_PATTERNS = ((1, 1), (0, 1), (1, 1), (1, 0))  # two-pattern stuck-open test, NAND -> 0, 1, 0, 1


class DefectSea:
    """Ground-truth ``rows x cols`` array of testable NAND2 sites with open-device defects.

    Each transistor takes its fate either from a smooth spatial field shared by its neighborhood
    (probability ``cluster_prob``) or from its own random draw. Both branches fail with
    probability ``1 - p_transistor``, so clustering never shifts the average device yield.
    """

    def __init__(
        self,
        rows: int,
        cols: int,
        p_transistor: float = 0.94,
        d_per_site: int = 8,
        track_defect_rate: float = 0.002,
        cluster_prob: float = 0.15,
        seed: int = 0,
    ) -> None:
        if rows < 1 or cols < 1:
            raise ValueError("rows and cols must be positive")
        if d_per_site < _NAND_DEVICES:
            raise ValueError(f"a NAND2 site needs at least {_NAND_DEVICES} transistors")
        for name, value in (
            ("p_transistor", p_transistor),
            ("track_defect_rate", track_defect_rate),
            ("cluster_prob", cluster_prob),
        ):
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be in [0, 1]")
        self.rows, self.cols, self.d_per_site = rows, cols, d_per_site
        rng = np.random.default_rng(seed)
        shape = (rows, cols, d_per_site)

        field = _unit_gaussian_field(rng, (rows, cols))
        clustered_fail = field[..., None] < norm.ppf(1.0 - p_transistor)
        random_fail = rng.random(shape) < 1.0 - p_transistor
        use_cluster = rng.random(shape) < cluster_prob
        self.transistor_ok = ~np.where(use_cluster, clustered_fail, random_fail)

        track_shape = (len(LAYERS), rows * TRACKS_PER_SITE, cols * TRACKS_PER_SITE)
        self.track_blocked = rng.random(track_shape) < track_defect_rate

    def is_site_functional(self, row: int, col: int) -> bool:
        return bool(self.transistor_ok[row, col].all())

    def blocked_tracks(self) -> list[dict]:
        return [
            {"layer": LAYERS[layer], "y": int(y), "x": int(x)}
            for layer, y, x in np.argwhere(self.track_blocked)
        ]


def _unit_gaussian_field(
    rng: np.random.Generator, shape: tuple[int, int], sigma: float = 1.5
) -> np.ndarray:
    """Smooth stationary Gaussian field with unit variance at every site."""
    impulse = np.zeros(shape)
    impulse[0, 0] = 1.0
    gain = np.sqrt((gaussian_filter(impulse, sigma, mode="wrap") ** 2).sum())
    return gaussian_filter(rng.standard_normal(shape), sigma, mode="wrap") / gain


def _simulate_site_responses(sea: DefectSea, n_cycles: int) -> tuple[np.ndarray, np.ndarray]:
    """Switch-level stuck-open test of every site; returns (pass mask, first-pass responses)."""
    pa, pb, na, nb = np.moveaxis(sea.transistor_ok[..., :_NAND_DEVICES], -1, 0)
    access = sea.transistor_ok[..., _NAND_DEVICES:].all(axis=-1)
    y = np.ones((sea.rows, sea.cols), dtype=bool)  # output node starts precharged high
    passed = np.ones_like(y)
    first = []
    for a, b in islice(cycle(_PATTERNS), n_cycles):
        pull_up = (pa & (not a)) | (pb & (not b))
        pull_down = na & nb & bool(a and b)
        y = np.where(pull_up, True, np.where(pull_down, False, y))  # undriven node holds charge
        sensed = np.where(access, y, True)  # an open access path leaves the bus precharged
        passed &= sensed == (not (a and b))
        if len(first) < len(_PATTERNS):
            first.append(sensed)
    return passed, np.stack(first, axis=-1)


def run_multiplexed_bist(
    sea: DefectSea,
    n_pads: int = 32,
    clock_hz: float = 1_000_000.0,
    cycles_per_site: int = 64,
    touchdown_s: float = 2.0,
) -> dict:
    """Scan every site through one row/column-multiplexed sense channel in a single touchdown.

    Logic status comes from simulated responses, not from ``sea`` ground truth. Blocked tracks are
    taken as given by the optical inspection step, whose time is not part of ``test_time_s``.
    """
    pads_needed = _CONTROL_PADS + sum(math.ceil(math.log2(n)) for n in (sea.rows, sea.cols))
    if n_pads < pads_needed:
        raise ValueError(f"{sea.rows}x{sea.cols} sea needs {pads_needed} pads, got {n_pads}")
    if cycles_per_site < len(_PATTERNS):
        raise ValueError(f"cycles_per_site must be >= {len(_PATTERNS)} for full coverage")
    if clock_hz <= 0 or touchdown_s < 0:
        raise ValueError("clock_hz must be positive and touchdown_s non-negative")

    passed, responses = _simulate_site_responses(sea, cycles_per_site)
    sites = [
        {
            "site": [r, c],
            "logic": "pass" if passed[r, c] else "fail",
            "signature": "".join(str(int(bit)) for bit in responses[r, c]),
        }
        for r in range(sea.rows)
        for c in range(sea.cols)
    ]
    return {
        "schema": DEFECT_MAP_SCHEMA,
        "grid_shape": [sea.rows, sea.cols],
        "tracks_per_site": TRACKS_PER_SITE,
        "pin_offsets": {pin: list(offset) for pin, offset in PIN_OFFSETS.items()},
        "sites": sites,
        "blocked_tracks": sea.blocked_tracks(),
        "usable_count": int(passed.sum()),
        "total_sites": len(sites),
        "test_time_s": float(touchdown_s + len(sites) * cycles_per_site / clock_hz),
        "n_pads": n_pads,
    }


def final_metal_survival(n_gates: int, final_metal_ppm: float) -> float:
    """Probability that every final-metal feature of ``n_gates`` gates is defect free."""
    if not 0.0 <= final_metal_ppm <= 1e6:
        raise ValueError("final_metal_ppm must be in [0, 1e6]")
    return (1.0 - final_metal_ppm * 1e-6) ** (_FINAL_METAL_PER_GATE * n_gates)


def analytical_yield_model(
    p_transistor: float,
    target_gates: int,
    d_per_site: int = 8,
    k_per_neighborhood: int = 16,
    target_avail: float = 0.995,
    final_metal_ppm: float = 5.0,
) -> dict:
    """Smallest ``M`` with ``P(Binom(M, q) >= k)**B >= target_avail``, plus final-metal yield."""
    if not 0.0 < p_transistor <= 1.0 or not 0.0 < target_avail < 1.0:
        raise ValueError("p_transistor must be in (0, 1] and target_avail in (0, 1)")
    if min(target_gates, d_per_site, k_per_neighborhood) < 1:
        raise ValueError("target_gates, d_per_site and k_per_neighborhood must be positive")
    metal = final_metal_survival(target_gates, final_metal_ppm)
    k = k_per_neighborhood
    q = p_transistor**d_per_site
    neighborhoods = math.ceil(target_gates / k)

    def availability(m: int) -> float:
        return float(binom.sf(k - 1, m, q) ** neighborhoods)

    high = k
    while availability(high) < target_avail:
        high *= 2
        if high > 2**50:
            raise ValueError("site survival is too low for any practical neighborhood size")
    low = max(k, high // 2)
    while low < high:  # availability is monotone in M
        mid = (low + high) // 2
        low, high = (low, mid) if availability(mid) >= target_avail else (mid + 1, high)

    return {
        "site_survival": q,
        "neighborhoods": neighborhoods,
        "k_per_neighborhood": k,
        "required_m_per_neighborhood": low,
        "total_sites": low * neighborhoods,
        "site_overhead": low * neighborhoods / target_gates,
        "resource_availability": availability(low),
        "final_metal_survival": metal,
        "combined_yield": availability(low) * metal,
    }
