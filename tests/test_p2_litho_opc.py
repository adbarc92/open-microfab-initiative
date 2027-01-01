from pathlib import Path

import numpy as np

from litho_warp.gds_io import read_gds, write_gds
from litho_warp.opc import optimize_grayscale_opc, simulate_aerial_image
from litho_warp.stepper_hal import MockStepperHardware, build_multi_tile_job
from litho_warp.warp import fit_optical_distortion


def test_binary_gdsii_roundtrip_sub2nm(tmp_path: Path) -> None:
    gds_path = tmp_path / "test_coupon.gds"
    cells = {
        "TOP": [
            {"layer": 1, "datatype": 0, "points": [(0.0, 0.0), (12.345, 0.0), (12.345, 8.765), (0.0, 8.765)]},
            {"layer": 10, "datatype": 2, "points": [(-50.125, -25.5), (-40.0, -25.5), (-40.0, -15.25), (-50.125, -15.25)]},
        ]
    }
    write_gds(gds_path, cells, lib_name="MICROFAB_TEST")
    assert gds_path.exists() and gds_path.stat().st_size > 80

    parsed = read_gds(gds_path)
    assert parsed["lib_name"] == "MICROFAB_TEST"
    assert "TOP" in parsed["cells"]
    polys = parsed["cells"]["TOP"]
    assert len(polys) == 2
    assert polys[0]["layer"] == 1
    assert polys[1]["layer"] == 10 and polys[1]["datatype"] == 2
    # Verify < 2 nm coordinate round-trip accuracy and closed polygon
    pts0 = polys[0]["points"]
    assert pts0[0] == pts0[-1]
    assert abs(pts0[1][0] - 12.345) < 0.002
    assert abs(pts0[2][1] - 8.765) < 0.002


def test_fourier_optics_aerial_image_and_grayscale_opc() -> None:
    # 64x64 mask at 0.1 um/px -> 6.4 um field, 1.0 um L-shaped feature
    mask = np.zeros((64, 64), dtype=np.float64)
    mask[16:48, 18:28] = 1.0
    mask[38:48, 18:48] = 1.0

    aerial_focus = simulate_aerial_image(mask, pixel_um=0.1, wavelength_nm=410.0, na=0.45, defocus_um=0.0, sigma=0.5)
    aerial_defocus = simulate_aerial_image(mask, pixel_um=0.1, wavelength_nm=410.0, na=0.45, defocus_um=2.0, sigma=0.5)
    assert aerial_focus.shape == mask.shape
    assert aerial_focus.max() > 0.7 and aerial_focus.min() < 0.15
    # Defocus degrades image contrast
    assert float(aerial_focus.std()) > float(aerial_defocus.std())

    opt = optimize_grayscale_opc(mask, pixel_um=0.1, wavelength_nm=410.0, na=0.45, resist_threshold=0.35, n_iters=20)
    assert opt["dose_mask_u8"].dtype == np.uint8
    assert opt["dose_mask_u8"].shape == mask.shape
    assert opt["mse_after"] < opt["mse_before"] * 0.85


def test_stepper_hal_and_multi_tile_warped_job() -> None:
    hal = MockStepperHardware(field_w_px=1920, field_h_px=1080, pixel_um=0.54, scale_error=(1.04, 0.97))
    pos = hal.move_closed_loop_um(target_x_um=250.0, target_y_um=-180.0)
    assert abs(pos[0] - 250.0) * 1000.0 < 50.0
    assert abs(pos[1] - (-180.0)) * 1000.0 < 50.0

    gx, gy = np.meshgrid(np.linspace(-500.0, 500.0, 7), np.linspace(-300.0, 300.0, 5))
    src = np.column_stack([gx.ravel(), gy.ravel()])
    dst = src * np.array([1.005, 0.996]) + np.array([3.0, -2.0])
    model = fit_optical_distortion(src, dst)

    polys = [
        {"layer": 1, "points": [(0.0, 0.0), (1500.0, 0.0), (1500.0, 50.0), (0.0, 50.0)]},
        {"layer": 1, "points": [(200.0, 0.0), (250.0, 0.0), (250.0, 900.0), (200.0, 900.0)]},
    ]
    job = build_multi_tile_job(
        polys, field_w_um=800.0, field_h_um=500.0, overlap_um=30.0, pixel_um=2.0, distortion_model=model
    )
    assert len(job["tiles"]) >= 4
    assert all("frame" in t and t["frame"].ndim == 2 for t in job["tiles"])
