# Open Microfab Phase 2 Cutting-Edge Pre-Hardware Spec (`SPECS_P2.md`)

All Phase 2 modules build cleanly on Phase 1 (`src/litho_warp`, `src/defect_router`, `src/oxide_metrology`, `src/chiplet_foundry`) using pure Python + NumPy + SciPy + NetworkX (zero new compiled C dependencies, zero network calls, 100% deterministic with seeds).

---

## Slice A: `src/litho_warp` — Binary GDSII I/O, Fourier-Optics OPC & Stepper HAL
1. `src/litho_warp/gds_io.py`:
   - Pure-Python IEEE/Calma **GDSII binary stream** (`.gds`) writer and reader (big-endian 2-byte length + 2-byte record type; `HEADER`, `BGNLIB`, `LIBNAME`, `UNITS`, `BGNSTR`, `STRNAME`, `BOUNDARY`, `LAYER`, `DATATYPE`, `XY`, `ENDEL`, `ENDSTR`, `ENDLIB`, with 8-byte GDS real64 encoding for `UNITS` and 32-bit signed integer coordinates in database units `db_unit_m=1e-9`, `user_unit_m=1e-6`).
   - `write_gds(path, cells, lib_name="OPEN_MICROFAB", user_unit_m=1e-6, db_unit_m=1e-9) -> Path`
     `cells` is `dict[str, list[dict]]` where each polygon dict has `{"layer": int, "datatype": int (default 0), "points": list[tuple[float, float]]}` in microns. Automatically closes open polygons (`pts[-1] == pts[0]`).
   - `read_gds(path) -> dict`
     Returns `{"lib_name": str, "user_unit_m": float, "db_unit_m": float, "cells": dict[str, list[dict]]}` with round-trip micron coordinates accurate to `< 2 nm`.
2. `src/litho_warp/opc.py`:
   - `simulate_aerial_image(mask, pixel_um, wavelength_nm=410.0, na=0.45, defocus_um=0.0, sigma=0.5) -> np.ndarray`
     Partially coherent Hopkins/Abbe Fourier-optics simulator (discretized source disk of radius `sigma * NA / lambda`, circular pupil `NA / lambda` with defocus phase `exp(i * pi * lambda * defocus * f^2)`). Returns normalized intensity `I(x, y) in [0, 1+]`.
   - `optimize_grayscale_opc(target_mask, pixel_um, wavelength_nm=410.0, na=0.45, resist_threshold=0.35, n_iters=25, lr=0.4) -> dict`
     Gradient-based inverse lithography (differentiable sigmoid resist model + continuous grayscale DMD dose mask clamped to `[0, 1]`, quantized to 8-bit `0..255`). Returns `{"dose_mask_u8": np.ndarray, "aerial_before": np.ndarray, "aerial_after": np.ndarray, "epe_before_px": float, "epe_after_px": float, "mse_before": float, "mse_after": float}`. Must strictly reduce print MSE (`mse_after < mse_before`).
3. `src/litho_warp/stepper_hal.py`:
   - `MockStepperHardware(field_w_px=1920, field_h_px=1080, pixel_um=0.54, scale_error=(1.04, 0.97))`
     Simulates Hacker Fab V2.1 delta-stage scale error + closed-loop fine flexure correction + Moiré camera readout + UV exposure shutter interlock.
   - `build_multi_tile_job(polygons_um, field_w_um, field_h_um, overlap_um, pixel_um, distortion_model) -> dict`
     Slices polygons into overlapping exposure tiles, applies inverse distortion warp + linear-dose seam feathering, and returns a serializable `hacker-fab/stepper` exposure job manifest (`tiles`, `tile_grid`, `exposure_frames`).

---

## Slice B: `src/defect_router` — Synthesized NAND2 4-Bit ALU, Extracted Logic Simulator & Adaptive GDSII
1. `src/defect_router/cpu_sim.py`:
   - `build_nand2_ripple_adder(bits=4) -> dict`
     Generates a genuine pure-NAND2 gate-level `bits`-bit ripple-carry adder netlist (each 1-bit full adder = 9 NAND2 gates -> 36 NAND2 gates for 4-bit adder), returning `{"gates": list[str], "nets": list[dict], "primary_inputs": dict[str, list[tuple[str, str]]], "primary_outputs": dict[str, str]}`.
   - `simulate_extracted_netlist(netlist, routed, defect_map, input_vectors) -> list[dict[str, int]]`
     Extracts physical connectivity directly from `routed` geometry (must fail if `verify_routed_layout` fails!), evaluates actual NAND2 truth tables to steady state for each input vector `{pin_name: 0|1}`, and returns primary output values.
   - `monte_carlo_routed_yield(netlist, rows, cols, p_transistor=0.94, track_defect_rate=0.01, n_trials=20, final_metal_ppm=5.0, seed=42) -> dict`
     Runs `n_trials` end-to-end `DefectSea -> BIST -> route_around_defects -> verify_routed_layout` trials, returning `{"n_trials": int, "routed_pass_count": int, "routed_yield": float, "mean_usable_sites": float, "expected_final_metal_survival": float}`.
2. `src/defect_router/gds_export.py`:
   - `export_routed_gds(routed, defect_map, path, pitch_um=20.0) -> dict`
     Uses `litho_warp.gds_io.write_gds` to emit a real binary `.gds` containing layer 1 (usable NAND2 sites), layer 2 (dead sites), layer 10 (`M2`), layer 11 (`M3`), layer 12 (`VIA23` double cuts), and layer 20 (`BLOCKED_TRACKS`). Returns summary counts + `path`.

---

## Slice C: `src/oxide_metrology` — Instrument HAL, Oblique Ellipsometry & IGZO/TeSe CMOS Transient Simulator
1. `src/oxide_metrology/instrument_hal.py`:
   - `ComplianceError(RuntimeError)`
   - `DualSmuHal(v_limit_v=10.0, i_limit_a=0.01, driver="keithley2400")`
     Generates exact SCPI commands (for `keithley2400`) or `uSMU` serial frames, enforces hard voltage/current compliance limits (raises `ComplianceError` before emitting unsafe commands), and supports mock physical TFT backends for 2D `sweep_transfer(vg_list, vd_v, device_fn)` and `sweep_output(vd_list, vg_list, device_fn)` returning standardized measurement dicts + CSV export.
2. `src/oxide_metrology/ellipsometry.py`:
   - `simulate_ellipsometry(wavelengths_nm, layers, angle_deg=70.0, n_ambient=1.0, n_substrate=3.85) -> tuple[np.ndarray, np.ndarray]`
     Exact oblique-incidence Fresnel 2x2 transfer matrix for p- and s-polarizations (`r_p`, `r_s`), returning `(psi_deg, delta_deg)` where `tan(psi) * exp(i * delta) = r_p / r_s`. Works accurately for ultrathin **3–30 nm** films!
   - `fit_ellipsometry_thickness(wavelengths_nm, psi_deg, delta_deg, layers_template, fit_layer_idx, angle_deg=70.0, bounds_nm=(1.0, 100.0), n_ambient=1.0, n_substrate=3.85) -> dict`
     Multi-start complex-rho (`r_p/r_s`) nonlinear least squares recovering **3–30 nm** film thickness to `< 0.5 nm` even with `0.05 deg` angular noise!
3. `src/oxide_metrology/cmos_sim.py`:
   - `simulate_cmos_inverter_vtc(n_params, p_params, vdd=3.0, n_points=121) -> dict`
     Solves exact steady-state `I_Dn(Vin, Vout) = I_Dp(Vin, Vout)` using smooth Shichman-Hodges + subthreshold model (including `rc_ohm_mm` series resistance) to compute `vin`, `vout`, `peak_gain`, `vm_v`, `nm_low_v`, `nm_high_v`, `static_power_w` (at Vin=0 and Vin=Vdd).
   - `simulate_ring_oscillator(n_params, p_params, n_stages=11, vdd=3.0, c_load_f=2e-12, t_stop_s=500e-6) -> dict`
     Integrates `n_stages` coupled nonlinear ODEs (`C_load * dV_k/dt = I_Dp(V_{k-1}, V_k) - I_Dn(V_{k-1}, V_k)`) via `scipy.integrate.solve_ivp(method="BDF")`, detects sustained rail-to-rail oscillation, and returns `{"oscillating": bool, "freq_hz": float, "stage_delay_s": float, "t_s": np.ndarray, "v_nodes": np.ndarray}`.

---

## Slice D: `src/chiplet_foundry` — 8-Mask Gen 1 CMOS GDSII Test Coupon, BoW-Lite Eye/CRC Channel & Procurement Export
1. `src/chiplet_foundry/test_chip_gds.py`:
   - `generate_gen1_test_coupon_gds(path, die_w_um=10000.0, die_h_um=10000.0) -> dict`
     Emits a complete, real binary 8-mask Gen 1 HF-free CMOS test coupon `.gds` using `litho_warp.gds_io.write_gds` on standard layer map (`1: GATE_AL`, `2: PAD_PROTECT`, `3: N_ACT_IGZO`, `4: N_SD_TI_AU`, `5: P_ACT_TESE`, `6: P_SD_PD_AU`, `7: PASS_VIA`, `8: M2_ROUTE`, `99: MOIRE_KERF`). Includes: sacrificial perimeter Al anodization bus, 4 mirrored corner 8.0/8.5 µm Moiré grating stations, anodic MIM capacitors, n/p TLM ladders (5/10/20/40/80 µm), discrete nFET & pFET arrays, CMOS inverter, NAND2, and 11-stage ring oscillator! Returns layer counts and structure inventory.
2. `src/chiplet_foundry/bow_channel.py`:
   - `simulate_bow_channel_eye(bit_rate_gbps=2.0, length_mm=10.0, width_um=20.0, thickness_um=5.0, dielectric_h_um=10.0, er=3.4, bond_inductance_nh=0.075, v_swing_v=0.75, n_bits=128, seed=7) -> dict`
     Models skin-effect `R(f)`, dielectric `tan(delta)` loss, bond inductance `L_bond`, and receiver `C_rx` via FFT transfer function `H(f)` of a PRBS bit stream; computes `eye_height_mv`, `eye_width_ui`, `eye_open` (`bool`), `insertion_loss_db_nyquist`, and compares wire-bond (`2.0 nH`) vs. flip-chip (`0.075 nH`) vs. adaptive RDL (`0.02 nH`).
   - `crc16_ccitt(data: bytes) -> int` and `simulate_bow_link_retry(n_frames=500, frame_bytes=64, ber=1e-5, seed=0) -> dict`
     Verifies real CRC-16/CCITT detection and ARQ retry effective goodput.
3. `src/chiplet_foundry/procurement.py`:
   - `export_all_boms_csv(output_dir) -> list[str]`
     Exports clean, procurement-ready CSV BOMs (`tier1_desk_bom.csv`, `tier2_lean_shared_bom.csv`, `tier2_complete_surplus_bom.csv`, `pillar1_sub500nm_upgrade_bom.csv`, `cooler_200w_bom.csv`, `coop_foundry_one_bom.csv`) with columns `subsystem,item,part_number,supplier,qty,unit_cost_usd,ext_cost_usd,notes` and verified totals matching our blueprints.
