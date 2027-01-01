"""Minimal end-to-end Python quickstart for the Open Microfab stack.

Run with:
    uv run python examples/quickstart_workflow.py
"""

from __future__ import annotations

import numpy as np

from chiplet_foundry.bow_channel import simulate_bow_channel_eye
from chiplet_foundry.oxide_pdk import anodic_al2o3_spec, default_gen1_cmos_traveler, validate_process_traveler
from defect_router.compiler import route_around_defects, verify_routed_layout
from defect_router.cpu_sim import build_nand2_ripple_adder, simulate_extracted_netlist
from defect_router.sea import DefectSea, run_multiplexed_bist
from litho_warp.moire import estimate_moire_shift_um, generate_dual_grating_pattern
from litho_warp.opc import optimize_grayscale_opc
from oxide_metrology.cmos_sim import simulate_cmos_inverter_vtc, simulate_ring_oscillator


def main() -> None:
    # 1. Sub-20 nm dual-frequency Moire overlay recovery
    rng = np.random.default_rng(0)
    gx, gy = generate_dual_grating_pattern((320, 320), pixel_um=0.54, shift_x_um=12.345, shift_y_um=-7.891, rng=rng)
    est_x, est_y = estimate_moire_shift_um(gx, gy, pixel_um=0.54)
    print(f"[Litho] Moire shift error: dx={abs(est_x - 12.345) * 1e3:.2f} nm, dy={abs(est_y + 7.891) * 1e3:.2f} nm")

    # 2. Fourier-optics grayscale OPC on a 1.0 um L-bar
    mask = np.zeros((64, 64), dtype=float)
    mask[16:48, 18:28] = 1.0
    mask[38:48, 18:48] = 1.0
    opc = optimize_grayscale_opc(mask, pixel_um=0.1, wavelength_nm=410.0, na=0.45, n_iters=15)
    print(f"[Litho] Grayscale OPC MSE reduction: {(1.0 - opc['mse_after'] / opc['mse_before']) * 100:.1f}%")

    # 3. Route & simulate a 36-gate NAND2 4-bit adder around real 94%-yield wafer defects
    adder = build_nand2_ripple_adder(bits=4)
    dmap = run_multiplexed_bist(DefectSea(rows=14, cols=14, p_transistor=0.94, track_defect_rate=0.015, seed=21))
    routed = route_around_defects(adder, dmap)
    ver = verify_routed_layout(adder, routed, dmap)
    vec = {"cin": 1, "a0": 1, "a1": 0, "a2": 1, "a3": 1, "b0": 1, "b1": 1, "b2": 0, "b3": 0}  # 13 + 3 + 1 = 17
    out = simulate_extracted_netlist(adder, routed, dmap, [vec])[0]
    total = sum((out[f"s{i}"] << i) for i in range(4)) + (out["cout"] << 4)
    print(f"[EDA]   4-bit adder DRC/LVS={ver['ok']} over {dmap['usable_count']} usable sites: 13 + 3 + 1 = {total}")

    # 4. HF-free anodic-Al2O3 / IGZO / TeSe CMOS inverter & 11-stage ring oscillator
    al2o3 = anodic_al2o3_spec(15.0)
    drc = validate_process_traveler(default_gen1_cmos_traveler())
    n_p = {"mu_cm2_vs": 10.0, "vth_v": 0.65, "w_um": 80.0, "l_um": 8.0, "cox_f_cm2": al2o3["cox_uf_cm2"] * 1e-6, "ss_mv_dec": 150.0, "rc_ohm_mm": 10.0}
    p_p = {"mu_cm2_vs": 12.0, "vth_v": -0.65, "w_um": 80.0, "l_um": 8.0, "cox_f_cm2": al2o3["cox_uf_cm2"] * 1e-6, "ss_mv_dec": 200.0, "rc_ohm_mm": 15.0}
    vtc = simulate_cmos_inverter_vtc(n_p, p_p, vdd=3.0)
    ring = simulate_ring_oscillator(n_p, p_p, n_stages=11, vdd=3.0, c_load_f=2e-12, t_stop_s=400e-6)
    print(f"[CMOS]  Traveler DRC={drc['ok']}, Al2O3={al2o3['thickness_nm']:.1f} nm, NM=({vtc['nm_low_v']:.2f}/{vtc['nm_high_v']:.2f} V), 11-stage RO={ring['freq_hz'] / 1e3:.1f} kHz")

    # 5. BoW-lite 2 Gbps flip-chip channel eye
    eye = simulate_bow_channel_eye(bit_rate_gbps=2.0, length_mm=10.0, bond_inductance_nh=0.075, seed=7)
    print(f"[Pkg]   BoW-lite 2 Gbps flip-chip eye: {eye['eye_height_mv']:.1f} mV, {eye['eye_width_ui']:.3f} UI (open={eye['eye_open']})")


if __name__ == "__main__":
    main()
