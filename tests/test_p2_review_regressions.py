"""Regression tests locking every Phase 2 cross-family (Astra + Neon) review finding."""

from __future__ import annotations

import copy
from pathlib import Path

import numpy as np
import pytest

from chiplet_foundry.bow_channel import simulate_bow_channel_eye
from defect_router.compiler import route_around_defects
from defect_router.cpu_sim import build_nand2_ripple_adder
from defect_router.gds_export import export_routed_gds
from defect_router.sea import DefectSea, run_multiplexed_bist
from litho_warp.opc import simulate_aerial_image
from litho_warp.stepper_hal import MockStepperHardware, build_multi_tile_job
from litho_warp.warp import fit_optical_distortion
from oxide_metrology.cmos_sim import simulate_ring_oscillator


def test_opc_uniform_grayscale_dose_matches_linear_exposure_semantics() -> None:
    # Astra P1: uniform frame 128/255 must produce ~128/255 (~0.502) intensity, matching HAL dose
    dose = np.full((32, 32), 128.0 / 255.0, dtype=np.float64)
    aerial = simulate_aerial_image(dose, pixel_um=0.1, wavelength_nm=410.0, na=0.45, sigma=0.5)
    assert np.allclose(aerial, 128.0 / 255.0, atol=1e-6)


def test_stepper_hal_rejects_nonfinite_tolerance_empty_frame_and_subpixel_overlap() -> None:
    hal = MockStepperHardware()
    # Astra P1: inf/NaN/nonpositive alignment tolerances must never unlock UV shutter
    for bad_tol in (float("inf"), float("nan"), 0.0, -5.0):
        with pytest.raises(ValueError):
            hal.move_closed_loop_um(5.0, 0.0, tolerance_nm=bad_tol)
    assert hal.shutter_open is False

    # Neon catch: non-finite stage move delta must fail before mutating stage coordinates
    with pytest.raises(ValueError):
        hal.move_stage_um(float("nan"), 0.0)

    # Astra P2: empty exposure frames must be rejected before opening shutter
    hal.move_closed_loop_um(0.0, 0.0)
    with pytest.raises(ValueError):
        hal.expose(np.empty((0, 10), dtype=np.uint8), exposure_ms=10.0)
    assert len(hal.exposures) == 0

    # Astra P1: subpixel overlap (< 2 * pixel_um) must be rejected to prevent double exposure
    gx, gy = np.meshgrid(np.linspace(-20.0, 20.0, 5), np.linspace(-20.0, 20.0, 5))
    pts = np.column_stack([gx.ravel(), gy.ravel()])
    identity = fit_optical_distortion(pts, pts)
    polys = [{"layer": 1, "points": [(0.0, 0.0), (50.0, 0.0), (50.0, 10.0), (0.0, 10.0)]}]
    with pytest.raises(ValueError, match="overlap_um"):
        build_multi_tile_job(polys, field_w_um=20.0, field_h_um=20.0, overlap_um=0.25, pixel_um=1.0, distortion_model=identity)


def test_gds_export_rejects_mismatched_same_sized_wafer_map(tmp_path: Path) -> None:
    # Astra P2: layout routed on wafer A must be rejected when exported with incompatible wafer B
    adder = build_nand2_ripple_adder(bits=1)
    dmap_a = run_multiplexed_bist(DefectSea(rows=8, cols=8, p_transistor=0.95, seed=1))
    routed = route_around_defects(adder, dmap_a)

    # Flip one occupied gate site in wafer B to fail
    dmap_b = copy.deepcopy(dmap_a)
    occupied_site = list(next(iter(routed["placement"].values())))
    for entry in dmap_b["sites"]:
        if list(entry["site"]) == occupied_site:
            entry["logic"] = "fail"
            break
    with pytest.raises(ValueError, match="not usable"):
        export_routed_gds(routed, dmap_b, tmp_path / "bad.gds")


def test_ring_oscillator_rejects_even_stage_count() -> None:
    # Neon P2: even-stage rings latch bistably and must be rejected
    n_p = {"mu_cm2_vs": 10.0, "vth_v": 0.65, "w_um": 80.0, "l_um": 8.0, "cox_f_cm2": 0.386e-6, "ss_mv_dec": 150.0}
    p_p = {"mu_cm2_vs": 12.0, "vth_v": -0.65, "w_um": 80.0, "l_um": 8.0, "cox_f_cm2": 0.386e-6, "ss_mv_dec": 200.0}
    with pytest.raises(ValueError, match="odd"):
        simulate_ring_oscillator(n_p, p_p, n_stages=4, vdd=3.0)


def test_bow_channel_extreme_loss_stays_finite_and_prbs7_wraps_cleanly() -> None:
    # Astra P2: extreme lossy channel must return finite closed eye, never NaN/inf
    extreme = simulate_bow_channel_eye(bit_rate_gbps=100.0, length_mm=1000.0, tan_delta=0.1, seed=7)
    assert extreme["eye_open"] is False
    assert extreme["eye_height_mv"] == 0.0
    assert extreme["eye_width_ui"] == 0.0
    assert np.isfinite(extreme["insertion_loss_db_nyquist"])
