import numpy as np
import pytest

from litho_warp.hardware import (
    generate_flexure_mount_scad,
    generate_upgrade_kit_bom,
    monte_carlo_overlay_budget,
    simulate_opu_focus_loop,
)
from litho_warp.moire import (
    estimate_moire_shift_um,
    generate_dual_grating_pattern,
    validate_mirrored_marks,
)
from litho_warp.warp import (
    apply_optical_distortion,
    fit_optical_distortion,
    generate_subpixel_passes,
    invert_optical_distortion,
    seam_feather_weights,
)


@pytest.mark.parametrize(
    ("sx", "sy"),
    [
        (0.0, 0.0),
        (12.345, -7.891),
        (37.412, -51.803),
        (-59.250, 44.118),
    ],
)
def test_moire_dual_frequency_sub20nm_recovery(sx: float, sy: float) -> None:
    rng = np.random.default_rng(1234)
    img_x, img_y = generate_dual_grating_pattern(
        shape=(256, 256),
        pixel_um=0.62,
        p1_um=8.0,
        p2_um=8.5,
        shift_x_um=sx,
        shift_y_um=sy,
        noise_std=0.04,
        rng=rng,
    )
    est_x, est_y = estimate_moire_shift_um(img_x, img_y, pixel_um=0.62, p1_um=8.0, p2_um=8.5)
    assert abs(est_x - sx) * 1000.0 < 20.0
    assert abs(est_y - sy) * 1000.0 < 20.0


def test_mirrored_mark_asymmetry_rejection() -> None:
    ok, mean_um, dis_nm = validate_mirrored_marks(10.020, 10.055, max_disagreement_nm=80.0)
    assert ok is True
    assert abs(mean_um - 10.0375) < 1e-6
    assert abs(dis_nm - 35.0) < 1e-6

    ok_bad, _, dis_bad = validate_mirrored_marks(10.000, 10.120, max_disagreement_nm=80.0)
    assert ok_bad is False
    assert abs(dis_bad - 120.0) < 1e-6


def test_optical_distortion_fit_and_inversion_sub15nm() -> None:
    gx, gy = np.meshgrid(np.linspace(-500.0, 500.0, 15), np.linspace(-300.0, 300.0, 11))
    src = np.column_stack([gx.ravel(), gy.ravel()])
    # Synthetic ground truth: slight rotation, scale, shear, radial + tangential distortion
    theta = np.deg2rad(0.35)
    R = np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
    x_n = src[:, 0] / 500.0
    y_n = src[:, 1] / 500.0
    r2 = x_n**2 + y_n**2
    dx_dist = (0.004 * r2 + 0.001 * r2**2) * src[:, 0] + 0.8 * (2 * x_n * y_n)
    dy_dist = (0.004 * r2 + 0.001 * r2**2) * src[:, 1] + 0.8 * (r2 + 2 * y_n**2)
    dst = (src @ R.T) * np.array([1.008, 0.994]) + np.array([12.5, -8.3]) + np.column_stack([dx_dist, dy_dist])

    model = fit_optical_distortion(src, dst)
    pred = apply_optical_distortion(src, model)
    rms_nm = float(np.sqrt(np.mean(np.sum((pred - dst) ** 2, axis=1))) * 1000.0)
    assert rms_nm < 15.0

    inv = invert_optical_distortion(dst, model)
    inv_rms_nm = float(np.sqrt(np.mean(np.sum((inv - src) ** 2, axis=1))) * 1000.0)
    assert inv_rms_nm < 5.0


def test_subpixel_passes_and_seam_feathering() -> None:
    mask_2x = np.zeros((16, 16), dtype=np.float64)
    mask_2x[4:12, 5:11] = 1.0
    passes = generate_subpixel_passes(mask_2x)
    assert len(passes) == 4
    assert all(p.shape == (8, 8) for p in passes)
    assert abs(sum(p.sum() for p in passes) - mask_2x.sum()) < 1e-6

    w_left, w_right = seam_feather_weights(tile_width_px=200, overlap_px=40)
    assert w_left.shape == (40,) and w_right.shape == (40,)
    assert np.allclose(w_left + w_right, 1.0, atol=1e-6)
    assert w_left[0] > w_left[-1] and w_right[-1] > w_right[0]


def test_opu_focus_loop_and_overlay_budget_and_bom() -> None:
    t = np.arange(500) * 1e-3
    disturb = 600.0 * np.sin(2 * np.pi * 2.0 * t) + 150.0  # 600 nm PLA vibration
    res = simulate_opu_focus_loop(disturb, dt_s=1e-3)
    assert res["locked"] is True
    assert res["rms_error_nm"] < 100.0

    mc = monte_carlo_overlay_budget(n_sites=10000, seed=42)
    assert 95.0 < mc["rss_1sigma_nm"] < 110.0
    assert 420.0 < mc["p9973_radial_nm"] < 495.0
    assert mc["passed_sub500nm"] is True

    bom = generate_upgrade_kit_bom()
    total = sum(item["cost_usd"] for item in bom)
    assert len(bom) >= 6
    assert 700.0 <= total <= 950.0

    scad = generate_flexure_mount_scad()
    assert "module" in scad and "difference()" in scad and "cube" in scad and "cylinder" in scad
