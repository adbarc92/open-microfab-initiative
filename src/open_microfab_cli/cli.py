"""Unified ``open-microfab`` CLI: generate verified GDSII, CAD, SPICE, EDA, and BOM artifacts."""

from __future__ import annotations

import argparse
import csv
import json
import tempfile
from pathlib import Path
from typing import Any

import numpy as np

from chiplet_foundry.bow_channel import (
    crc16_ccitt,
    simulate_bow_channel_eye,
    simulate_bow_link_retry,
)
from chiplet_foundry.microfluidic_cooler import (
    generate_coldplate_scad,
    solve_microchannel_cooler,
)
from chiplet_foundry.oxide_pdk import (
    anodic_al2o3_spec,
    default_gen1_cmos_traveler,
    validate_process_traveler,
)
from chiplet_foundry.procurement import export_all_boms_csv
from chiplet_foundry.test_chip_gds import generate_gen1_test_coupon_gds
from defect_router.compiler import (
    export_adaptive_polygons,
    export_nextpnr_preplace,
    export_openroad_blockages,
    route_around_defects,
    verify_routed_layout,
)
from defect_router.cpu_sim import (
    build_nand2_ripple_adder,
    simulate_extracted_netlist,
)
from defect_router.gds_export import export_routed_gds
from defect_router.sea import DefectSea, run_multiplexed_bist
from litho_warp.gds_io import read_gds
from litho_warp.hardware import (
    generate_flexure_mount_scad,
    monte_carlo_overlay_budget,
)
from litho_warp.opc import optimize_grayscale_opc
from litho_warp.stepper_hal import MockStepperHardware, build_multi_tile_job
from litho_warp.warp import fit_optical_distortion
from oxide_metrology.cmos_sim import (
    simulate_cmos_inverter_vtc,
    simulate_ring_oscillator,
)
from oxide_metrology.ellipsometry import (
    fit_ellipsometry_thickness,
    simulate_ellipsometry,
)
from oxide_metrology.tft_extract import generate_ngspice_model

REQUIRED_COUPON_LAYERS = frozenset({1, 2, 3, 4, 5, 6, 7, 8, 99})
REQUIRED_ADDER_LAYERS = frozenset({1, 2, 10, 11, 12})


def _bom_totals(paths: list[str]) -> dict[str, float]:
    totals: dict[str, float] = {}
    for file_path in paths:
        p = Path(file_path)
        with p.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        totals[p.name] = round(sum(float(r["ext_cost_usd"]) for r in rows), 2)
    return totals


def evaluate_readiness(report: dict[str, Any]) -> tuple[bool, list[str]]:
    """Evaluate all hard pre-hardware sign-off gates shared by CLI ``verify`` and tests."""
    failures: list[str] = []
    litho = report["lithography"]
    cpu = report["defect_tolerant_cpu"]
    cmos = report["oxide_cmos"]
    pkg = report["chiplet_packaging"]

    if not litho["overlay_pass_500nm"]:
        failures.append(f"overlay p99.73 {litho['overlay_p9973_nm']} nm >= 500 nm")
    if litho["opc_mse_reduction_pct"] < 15.0:
        failures.append(f"OPC MSE reduction {litho['opc_mse_reduction_pct']}% < 15%")
    if max(litho["stepper_closed_loop_err_nm"]) >= 50.0:
        failures.append(f"stepper closed-loop error {litho['stepper_closed_loop_err_nm']} nm >= 50 nm")
    if litho["stepper_pixel_um"] != litho["job_pixel_um"]:
        failures.append(
            f"stepper pixel_um ({litho['stepper_pixel_um']}) != exposure job pixel_um ({litho['job_pixel_um']})"
        )
    if litho["stepper_exposed_tiles"] < 1:
        failures.append("no non-empty exposure tiles were verified through the stepper HAL")
    if not cpu["drc_lvs_ok"]:
        failures.append("adaptive 4-bit adder failed DRC/LVS")
    if not REQUIRED_ADDER_LAYERS.issubset(set(cpu["adder4_gds_layers"])):
        failures.append(f"adder4 GDS missing required layers: {cpu['adder4_gds_layers']}")
    if not cmos["traveler_drc_ok"]:
        failures.append("Gen 1 HF-free oxide traveler failed DRC")
    if cmos["ellipsometry_err_nm"] >= 0.5:
        failures.append(f"ellipsometry thickness error {cmos['ellipsometry_err_nm']} nm >= 0.5 nm")
    if cmos["inverter_peak_gain"] < 10.0:
        failures.append(f"CMOS inverter peak gain {cmos['inverter_peak_gain']} < 10")
    if cmos["inverter_nm_low_v"] < 0.6 or cmos["inverter_nm_high_v"] < 0.6:
        failures.append(
            f"CMOS inverter noise margins ({cmos['inverter_nm_low_v']}, {cmos['inverter_nm_high_v']}) V < 0.6 V"
        )
    if not cmos["ring_osc_11stage_oscillating"]:
        failures.append("11-stage IGZO/TeSe ring oscillator failed to sustain oscillation")
    if not REQUIRED_COUPON_LAYERS.issubset(set(cmos["gen1_coupon_layers"])):
        failures.append(f"Gen 1 coupon GDS missing required layers: {cmos['gen1_coupon_layers']}")
    if not pkg["crc16_check_ok"] or pkg["arq_uncorrected_errors"] != 0:
        failures.append("BoW-lite CRC-16 / ARQ verification failed")
    if pkg["bow_2gbps_flipchip_eye_mv"] <= pkg["bow_4gbps_wirebond_eye_mv"]:
        failures.append("flip-chip BoW eye did not exceed 4 Gbps wire-bond eye")
    if pkg["cooler_200w_reynolds"] >= 2300.0:
        failures.append(f"cooler Reynolds {pkg['cooler_200w_reynolds']} is not laminar")

    return len(failures) == 0, failures


def build_pre_hardware_bundle(output_dir: str | Path) -> dict[str, Any]:
    """Generate the complete pre-hardware tapeout, EDA, CAD, SPICE, and procurement bundle."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    report_path = out / "pre_hardware_readiness_report.json"
    # Invalidate any stale report from a previous run so a failed rebuild never leaves a passing report behind.
    if report_path.exists():
        report_path.unlink()

    # 1. Gen 1 HF-free CMOS 8-mask binary GDSII coupon + full round-trip layer verification
    coupon_path = out / "gen1_oxide_cmos_coupon.gds"
    coupon_meta = generate_gen1_test_coupon_gds(coupon_path, die_w_um=10000.0, die_h_um=10000.0)
    coupon_parsed = read_gds(coupon_path)
    coupon_polys = coupon_parsed["cells"][coupon_meta["cell"]]
    coupon_layers = sorted({p["layer"] for p in coupon_polys})
    if not REQUIRED_COUPON_LAYERS.issubset(set(coupon_layers)):
        raise RuntimeError(f"Gen 1 coupon GDS missing required layers: got {coupon_layers}")

    # 2. Adaptive 4-bit NAND2 ripple-carry adder + geometry simulation + binary GDSII round-trip
    adder = build_nand2_ripple_adder(bits=4)
    sea = DefectSea(rows=14, cols=14, p_transistor=0.94, d_per_site=8, track_defect_rate=0.015, seed=21)
    dmap = run_multiplexed_bist(sea, n_pads=32)
    routed = route_around_defects(adder, dmap)
    ver = verify_routed_layout(adder, routed, dmap)
    if not ver["ok"]:
        raise RuntimeError(f"Adaptive 4-bit adder DRC/LVS failed: {ver['errors']}")

    test_cases = [(0, 0, 0), (5, 3, 0), (9, 6, 0), (15, 1, 0), (15, 15, 1), (7, 8, 1), (10, 5, 1)]
    vectors = [
        {"cin": cin, **{f"a{b}": (a >> b) & 1 for b in range(4)}, **{f"b{b}": (bv >> b) & 1 for b in range(4)}}
        for a, bv, cin in test_cases
    ]
    sim_out = simulate_extracted_netlist(adder, routed, dmap, vectors)
    for (a, bv, cin), res in zip(test_cases, sim_out, strict=True):
        got = sum((res[f"s{b}"] << b) for b in range(4)) + (res["cout"] << 4)
        if got != a + bv + cin:
            raise RuntimeError(f"Extracted 4-bit adder mismatch: {a}+{bv}+{cin} -> {got}")

    adder_gds_path = out / "adder4_adaptive_routed.gds"
    adder_gds_meta = export_routed_gds(routed, dmap, adder_gds_path, pitch_um=20.0)
    adder_parsed = read_gds(adder_gds_path)
    adder_layers = sorted({p["layer"] for p in adder_parsed["cells"][adder_gds_meta["cell"]]})
    if not REQUIRED_ADDER_LAYERS.issubset(set(adder_layers)):
        raise RuntimeError(f"Adaptive adder GDS missing required layers: got {adder_layers}")

    adaptive_geo = export_adaptive_polygons(routed, pitch_um=20.0)
    (out / "adder4_adaptive_routed.svg").write_text(adaptive_geo["svg"], encoding="utf-8", newline="\n")
    (out / "nextpnr_blackout.py").write_text(export_nextpnr_preplace(dmap), encoding="utf-8", newline="\n")
    (out / "openroad_blockages.tcl").write_text(
        export_openroad_blockages(dmap, pitch_um=20.0), encoding="utf-8", newline="\n"
    )

    # 3. Multi-tile warped exposure job matched to the exact modeled stepper pixel pitch (0.54 um/px)
    stepper_pixel_um = 0.54
    tile_w_px, tile_h_px = 320, 320
    field_w_um, field_h_um = tile_w_px * stepper_pixel_um, tile_h_px * stepper_pixel_um
    gx, gy = np.meshgrid(np.linspace(-200.0, 200.0, 7), np.linspace(-200.0, 200.0, 7))
    src_pts = np.column_stack([gx.ravel(), gy.ravel()])
    dst_pts = src_pts * np.array([1.004, 0.997]) + np.array([1.5, -1.0])
    dist_model = fit_optical_distortion(src_pts, dst_pts)
    m2_polys = [{"layer": 10, "points": shape["points"]} for shape in adaptive_geo["layers"]["M2"]]
    stepper_job = build_multi_tile_job(
        m2_polys,
        field_w_um=field_w_um,
        field_h_um=field_h_um,
        overlap_um=16.2,
        pixel_um=stepper_pixel_um,
        distortion_model=dist_model,
    )
    job_manifest = {
        "tile_grid": stepper_job["tile_grid"],
        "tile_count": len(stepper_job["tiles"]),
        "non_empty_frames": len(stepper_job["exposure_frames"]),
        "exposure_frames": stepper_job["exposure_frames"],
    }
    (out / "stepper_exposure_job.json").write_text(
        json.dumps(job_manifest, indent=2) + "\n", encoding="utf-8", newline="\n"
    )

    # Verify closed-loop alignment and physical frame exposure on the matching MockStepperHardware
    hal = MockStepperHardware(field_w_px=1920, field_h_px=1080, pixel_um=stepper_pixel_um, scale_error=(1.04, 0.97))
    max_err_x_nm = 0.0
    max_err_y_nm = 0.0
    for tile in stepper_job["tiles"]:
        if tile["frame"].any():
            tx, ty = tile["stage_um"]
            pos = hal.move_closed_loop_um(target_x_um=tx, target_y_um=ty)
            max_err_x_nm = max(max_err_x_nm, abs(pos[0] - tx) * 1000.0)
            max_err_y_nm = max(max_err_y_nm, abs(pos[1] - ty) * 1000.0)
            hal.expose(tile["frame"], exposure_ms=100.0)

    overlay = monte_carlo_overlay_budget(n_sites=10000, seed=42)
    opc_target = np.zeros((64, 64), dtype=np.float64)
    opc_target[16:48, 18:28] = 1.0
    opc_target[38:48, 18:48] = 1.0
    opc = optimize_grayscale_opc(opc_target, pixel_um=0.1, wavelength_nm=410.0, na=0.45, n_iters=20)

    # 4. Gen 1 Oxide PDK DRC, ngspice models, CMOS inverter + 11-stage ring osc, oblique ellipsometry
    al2o3 = anodic_al2o3_spec(15.0)
    traveler_drc = validate_process_traveler(default_gen1_cmos_traveler())
    if not traveler_drc["ok"]:
        raise RuntimeError(f"Gen 1 process traveler DRC failed: {traveler_drc['violations']}")

    n_params = {
        "mu_cm2_vs": 10.0,
        "mu_lin_cm2_vs": 10.0,
        "vth_v": 0.65,
        "w_um": 80.0,
        "l_um": 8.0,
        "cox_f_cm2": al2o3["cox_uf_cm2"] * 1e-6,
        "ss_mv_dec": 150.0,
        "rc_ohm_mm": 10.0,
    }
    p_params = {
        "mu_cm2_vs": 12.0,
        "mu_lin_cm2_vs": 12.0,
        "vth_v": -0.65,
        "w_um": 80.0,
        "l_um": 8.0,
        "cox_f_cm2": al2o3["cox_uf_cm2"] * 1e-6,
        "ss_mv_dec": 200.0,
        "rc_ohm_mm": 15.0,
    }
    (out / "igzo_gen1.cir").write_text(
        generate_ngspice_model(n_params, model_name="IGZO_GEN1", polarity="n"),
        encoding="utf-8",
        newline="\n",
    )
    (out / "tese_gen1.cir").write_text(
        generate_ngspice_model(p_params, model_name="TESE_GEN1", polarity="p"),
        encoding="utf-8",
        newline="\n",
    )
    vtc = simulate_cmos_inverter_vtc(n_params, p_params, vdd=3.0)
    ring = simulate_ring_oscillator(n_params, p_params, n_stages=11, vdd=3.0, c_load_f=2e-12, t_stop_s=400e-6)

    wl = np.linspace(400.0, 800.0, 81)
    psi, delta = simulate_ellipsometry(wl, [(1.65, al2o3["thickness_nm"])], angle_deg=70.0)
    rng = np.random.default_rng(19)
    ellip = fit_ellipsometry_thickness(
        wl,
        psi + rng.normal(0.0, 0.04, size=wl.size),
        delta + rng.normal(0.0, 0.08, size=wl.size),
        [(1.65, 5.0)],
        fit_layer_idx=0,
        angle_deg=70.0,
        bounds_nm=(1.0, 60.0),
    )

    # 5. Chiplet BoW-lite SI/CRC, 200 W microfluidic cooler, parametric OpenSCAD CAD, procurement BOMs
    eye_fc = simulate_bow_channel_eye(bit_rate_gbps=2.0, length_mm=10.0, bond_inductance_nh=0.075, seed=7)
    eye_wb = simulate_bow_channel_eye(bit_rate_gbps=4.0, length_mm=10.0, bond_inductance_nh=2.0, seed=7)
    arq = simulate_bow_link_retry(n_frames=500, frame_bytes=64, ber=1e-4, seed=42)
    cooler = solve_microchannel_cooler()

    (out / "xy_flexure_mount.scad").write_text(
        generate_flexure_mount_scad(travel_um=15.0, plate_thickness_mm=10.0),
        encoding="utf-8",
        newline="\n",
    )
    (out / "microfluidic_coldplate_200w.scad").write_text(
        generate_coldplate_scad(n_dies=4, die_side_mm=10.0, n_channels_per_die=24),
        encoding="utf-8",
        newline="\n",
    )
    bom_files = export_all_boms_csv(out / "boms")
    bom_totals = _bom_totals(bom_files)

    report: dict[str, Any] = {
        "schema": "open-microfab/pre-hardware-readiness/v1",
        "output_dir": out.as_posix(),
        "artifacts": {
            "gen1_coupon_gds": coupon_path.as_posix(),
            "adder4_routed_gds": adder_gds_path.as_posix(),
            "adder4_routed_svg": (out / "adder4_adaptive_routed.svg").as_posix(),
            "nextpnr_blackout_py": (out / "nextpnr_blackout.py").as_posix(),
            "openroad_blockages_tcl": (out / "openroad_blockages.tcl").as_posix(),
            "stepper_exposure_job_json": (out / "stepper_exposure_job.json").as_posix(),
            "igzo_spice_cir": (out / "igzo_gen1.cir").as_posix(),
            "tese_spice_cir": (out / "tese_gen1.cir").as_posix(),
            "xy_flexure_scad": (out / "xy_flexure_mount.scad").as_posix(),
            "coldplate_200w_scad": (out / "microfluidic_coldplate_200w.scad").as_posix(),
            "boms": [Path(p).as_posix() for p in bom_files],
        },
        "lithography": {
            "overlay_p9973_nm": round(overlay["p9973_radial_nm"], 2),
            "overlay_pass_500nm": bool(overlay["passed_sub500nm"]),
            "stepper_pixel_um": hal.pixel_um,
            "job_pixel_um": stepper_job["tile_grid"]["pixel_um"],
            "stepper_exposed_tiles": len(hal.exposures),
            "stepper_closed_loop_err_nm": [round(max_err_x_nm, 2), round(max_err_y_nm, 2)],
            "opc_mse_before": round(opc["mse_before"], 6),
            "opc_mse_after": round(opc["mse_after"], 6),
            "opc_mse_reduction_pct": round((1.0 - opc["mse_after"] / opc["mse_before"]) * 100.0, 2),
            "stepper_tiles": len(stepper_job["tiles"]),
            "stepper_non_empty_frames": len(stepper_job["exposure_frames"]),
        },
        "defect_tolerant_cpu": {
            "gates": len(adder["gates"]),
            "usable_sites": dmap["usable_count"],
            "drc_lvs_ok": bool(ver["ok"]),
            "vectors_verified": len(test_cases),
            "adder4_gds_layers": adder_layers,
            "gds_polygons": {
                "usable_sites": adder_gds_meta["usable_site_count"],
                "dead_sites": adder_gds_meta["dead_site_count"],
                "m2": adder_gds_meta["m2_count"],
                "m3": adder_gds_meta["m3_count"],
                "vias": adder_gds_meta["via_count"],
            },
        },
        "oxide_cmos": {
            "traveler_drc_ok": bool(traveler_drc["ok"]),
            "anodic_al2o3_nm": round(al2o3["thickness_nm"], 2),
            "anodic_cox_uf_cm2": round(al2o3["cox_uf_cm2"], 4),
            "ellipsometry_fit_nm": round(ellip["thickness_nm"], 3),
            "ellipsometry_err_nm": round(abs(ellip["thickness_nm"] - al2o3["thickness_nm"]), 3),
            "inverter_peak_gain": round(vtc["peak_gain"], 2),
            "inverter_vm_v": round(vtc["vm_v"], 3),
            "inverter_nm_low_v": round(vtc["nm_low_v"], 3),
            "inverter_nm_high_v": round(vtc["nm_high_v"], 3),
            "inverter_static_power_nw": round(vtc["static_power_w"] * 1e9, 3),
            "ring_osc_11stage_oscillating": bool(ring["oscillating"]),
            "ring_osc_11stage_khz": round(ring["freq_hz"] / 1e3, 2),
            "ring_osc_stage_delay_ns": round(ring["stage_delay_s"] * 1e9, 2),
            "gen1_coupon_polygon_count": len(coupon_polys),
            "gen1_coupon_layers": coupon_layers,
        },
        "chiplet_packaging": {
            "bow_2gbps_flipchip_eye_mv": round(eye_fc["eye_height_mv"], 2),
            "bow_2gbps_flipchip_eye_ui": round(eye_fc["eye_width_ui"], 3),
            "bow_4gbps_wirebond_eye_mv": round(eye_wb["eye_height_mv"], 2),
            "crc16_check_ok": crc16_ccitt(b"123456789") == 0x29B1,
            "arq_uncorrected_errors": arq["uncorrected_errors"],
            "arq_goodput_efficiency": round(arq["goodput_efficiency"], 4),
            "cooler_200w_r_system_ideal_k_w": round(cooler["r_system_ideal_k_w"], 4),
            "cooler_200w_r_system_practical_high_k_w": round(cooler["r_system_practical_high_k_w"], 4),
            "cooler_200w_die_rise_ideal_c": round(cooler["die_rise_ideal_c"], 2),
            "cooler_200w_reynolds": round(cooler["reynolds"], 1),
            "cooler_200w_core_dp_kpa": round(cooler["core_dp_kpa"], 3),
        },
        "procurement_totals_usd": bom_totals,
    }

    ok, failures = evaluate_readiness(report)
    report["signoff_passed"] = ok
    report["signoff_failures"] = failures
    tmp_report = out / ".pre_hardware_readiness_report.json.tmp"
    tmp_report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    tmp_report.replace(report_path)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="open-microfab",
        description="Open Microfab Initiative: pre-hardware lithography, defect-EDA, oxide-CMOS, and chiplet tapeout CLI.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_build = sub.add_parser(
        "build-all",
        help="Generate complete verified GDSII, CAD, SPICE, EDA, and BOM artifact bundle.",
    )
    p_build.add_argument("--out", type=Path, default=Path("artifacts"), help="Output directory (default: artifacts)")

    p_bom = sub.add_parser("bom", help="Export all 6 verified hardware procurement CSV BOMs.")
    p_bom.add_argument("--out", type=Path, default=Path("artifacts/boms"), help="Output directory for BOM CSVs")

    sub.add_parser("verify", help="Run fast end-to-end physics, DRC/LVS, and sign-off verification.")

    args = parser.parse_args(argv)
    if args.command == "bom":
        files = export_all_boms_csv(args.out)
        totals = _bom_totals(files)
        for name, total in sorted(totals.items()):
            print(f"{name:36s} ${total:10,.2f}")
        return 0

    if args.command == "build-all":
        report = build_pre_hardware_bundle(args.out)
        print(json.dumps({k: v for k, v in report.items() if k != "artifacts"}, indent=2))
        return 0 if report["signoff_passed"] else 1

    if args.command == "verify":
        with tempfile.TemporaryDirectory() as tmp:
            report = build_pre_hardware_bundle(tmp)
        ok, failures = evaluate_readiness(report)
        print(f"PRE-HARDWARE SIGN-OFF: {'PASS' if ok else 'FAIL'}")
        for msg in failures:
            print(f"  - {msg}")
        return 0 if ok else 1

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
