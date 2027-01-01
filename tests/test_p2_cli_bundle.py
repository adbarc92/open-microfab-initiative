"""End-to-end test for the unified open-microfab CLI and pre-hardware artifact bundle."""

from __future__ import annotations

import copy
import json
from pathlib import Path

from litho_warp.gds_io import read_gds
from open_microfab_cli.cli import evaluate_readiness, main


def test_cli_build_all_generates_complete_verified_pre_hardware_bundle(tmp_path: Path) -> None:
    rc = main(["build-all", "--out", str(tmp_path)])
    assert rc == 0

    report_path = tmp_path / "pre_hardware_readiness_report.json"
    assert report_path.exists()
    report = json.loads(report_path.read_text(encoding="utf-8"))
    ok, failures = evaluate_readiness(report)
    assert ok is True, f"Readiness gates failed: {failures}"
    assert report["signoff_passed"] is True

    # Verify all generated binary GDSII, SVG, EDA, SPICE, SCAD, JSON, and BOM files exist
    for key, val in report["artifacts"].items():
        if key == "boms":
            assert len(val) == 6
            for bom_path in val:
                assert Path(bom_path).exists()
        else:
            assert Path(val).exists(), f"missing artifact {key}: {val}"

    # Verify binary GDSII round-trip on both generated chips
    coupon = read_gds(tmp_path / "gen1_oxide_cmos_coupon.gds")
    assert "GEN1_CMOS_COUPON" in coupon["cells"]
    assert {1, 2, 3, 4, 5, 6, 7, 8, 99}.issubset({p["layer"] for p in coupon["cells"]["GEN1_CMOS_COUPON"]})

    adder = read_gds(tmp_path / "adder4_adaptive_routed.gds")
    assert "ADAPTIVE_CHIP" in adder["cells"]
    assert {1, 2, 10, 11, 12}.issubset({p["layer"] for p in adder["cells"]["ADAPTIVE_CHIP"]})

    # Verify matched stepper/job pixel pitch and exact BOM totals
    assert report["lithography"]["stepper_pixel_um"] == report["lithography"]["job_pixel_um"] == 0.54
    assert report["lithography"]["stepper_exposed_tiles"] >= 1
    assert report["procurement_totals_usd"]["tier1_desk_bom.csv"] == 2598.0
    assert report["procurement_totals_usd"]["coop_foundry_one_bom.csv"] == 60000.0


def test_cli_bom_verify_and_readiness_failure_rejection(tmp_path: Path) -> None:
    assert main(["bom", "--out", str(tmp_path / "boms")]) == 0
    assert len(list((tmp_path / "boms").glob("*.csv"))) == 6
    assert main(["verify"]) == 0

    # Astra P1 regression: degraded OPC or low inverter gain must fail shared readiness gate
    main(["build-all", "--out", str(tmp_path / "bundle")])
    report = json.loads((tmp_path / "bundle" / "pre_hardware_readiness_report.json").read_text(encoding="utf-8"))

    bad_opc = copy.deepcopy(report)
    bad_opc["lithography"]["opc_mse_reduction_pct"] = 5.0
    ok, failures = evaluate_readiness(bad_opc)
    assert ok is False and any("OPC" in m for m in failures)

    bad_gain = copy.deepcopy(report)
    bad_gain["oxide_cmos"]["inverter_peak_gain"] = 4.2
    ok, failures = evaluate_readiness(bad_gain)
    assert ok is False and any("gain" in m for m in failures)
