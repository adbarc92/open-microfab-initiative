# Open Microfab Software & Hardware Spec (`SPECS.md`)

All four packages under `src/` close Gaps **G1–G12** from `GAPS.md`. Implementations must use genuine physics/math (NumPy/SciPy/NetworkX), zero hardcoded test answers, zero network calls, and deterministic behavior given seeds.

## Package 1: `src/litho_warp` (Closes G1, G2, G5)
- `litho_warp.moire`:
  - `generate_dual_grating_pattern(shape, pixel_um, p1_um=8.0, p2_um=8.5, shift_x_um=0.0, shift_y_um=0.0, noise_std=0.0, rng=None) -> tuple[np.ndarray, np.ndarray]`
    Returns `(img_x, img_y)`: 2D images of 1D dual-frequency sinusoidal gratings along X and Y respectively, shifted by `(shift_x_um, shift_y_um)`.
  - `estimate_moire_shift_um(img_x, img_y, pixel_um, p1_um=8.0, p2_um=8.5) -> tuple[float, float]`
    Uses Hanning-windowed DFT phase extraction at `1/p1_um` and `1/p2_um`, heterodyne phase unwrapping via synthetic period `P_s = p1*p2/|p2-p1|`, and fine phase refinement to recover `(shift_x_um, shift_y_um)` within `< 20 nm` across `[-60, +60] um`.
  - `validate_mirrored_marks(shift_pos_um, shift_neg_um, max_disagreement_nm=80.0) -> tuple[bool, float, float]`
    Returns `(is_valid, mean_shift_um, disagreement_nm)`. Rejects (`False`) when `|shift_pos_um - shift_neg_um| * 1000 > max_disagreement_nm`.
- `litho_warp.warp`:
  - `fit_optical_distortion(src_pts_um, dst_pts_um) -> dict`
    Fits affine + Brown-Conrady radial (`k1, k2`) and tangential (`p1, p2`) lens distortion model (`src -> dst`) with RMS residual `< 15 nm`.
  - `apply_optical_distortion(pts_um, model) -> np.ndarray`
  - `invert_optical_distortion(target_pts_um, model) -> np.ndarray`
    Inverts `model` via Newton/fixed-point iteration to `< 5 nm` accuracy.
  - `generate_subpixel_passes(mask_2x) -> list[np.ndarray]`
    Downsamples a 2x supersampled binary/float mask into 4 micro-stepped DMD exposure frames `(dy, dx) in {(0,0),(0,1),(1,0),(1,1)}`.
  - `seam_feather_weights(tile_width_px, overlap_px) -> tuple[np.ndarray, np.ndarray]`
    Returns `(left_tile_right_edge_weights, right_tile_left_edge_weights)` of length `overlap_px` that taper linearly and sum to `1.0` at every pixel.
- `litho_warp.hardware`:
  - `simulate_opu_focus_loop(z_disturbance_nm, dt_s=1e-3, kp=0.35, ki=35.0, kd=0.0002, s_curve_range_nm=3000.0) -> dict`
    Simulates closed-loop optical-pickup Z-focus control; returns `{"z_error_nm": np.ndarray, "rms_error_nm": float, "locked": bool}`.
  - `monte_carlo_overlay_budget(n_sites=10000, seed=42, systematic_reserve_nm=100.0, **sigmas_nm) -> dict`
    Default 1-sigma components matching Pillar 1 (`moire=15, cam_dmd=40, stage=55, drift=30, distortion=35, process=45, raster=40`). Returns `{"rss_1sigma_nm": float, "p9973_radial_nm": float, "passed_sub500nm": bool}`.
  - `generate_upgrade_kit_bom() -> list[dict]` (total cost `<= 950` USD; each entry has `subsystem`, `item`, `cost_usd`).
  - `generate_flexure_mount_scad(travel_um=15.0, plate_thickness_mm=10.0) -> str` (valid OpenSCAD containing `module`, `difference()`, `cube`, `cylinder`).

## Package 2: `src/defect_router` (Closes G3, G8)
- `defect_router.sea`:
  - `DefectSea(rows, cols, p_transistor=0.94, d_per_site=8, track_defect_rate=0.002, cluster_prob=0.15, seed=0)`
    Generates spatially correlated + random transistor defects across `rows x cols` testable NAND2 sites and blocked routing tracks.
  - `run_multiplexed_bist(sea, n_pads=32, clock_hz=1_000_000.0, cycles_per_site=64, touchdown_s=2.0) -> dict`
    Simulates multiplexed electrical BIST; returns versioned JSON-serializable defect map (`schema`, `grid_shape`, `sites`, `blocked_tracks`, `usable_count`, `total_sites`, `test_time_s`, `n_pads`).
  - `analytical_yield_model(p_transistor, target_gates, d_per_site=8, k_per_neighborhood=16, target_avail=0.995, final_metal_ppm=5.0) -> dict`
    Exact binomial neighborhood sizing (`q = p**d`, min `M` such that `P(Binom(M,q) >= k)**B >= target_avail`) + final-metal survival `(1 - ppm*1e-6)**(4*target_gates)`.
- `defect_router.compiler`:
  - `route_around_defects(netlist, defect_map) -> dict`
    `netlist = {"gates": ["g0", ...], "nets": [{"name": "n0", "src": "g0", "dsts": ["g1", ...]}]}`. Places gates ONLY on `logic == "pass"` sites, routes on 2-layer grid (`M2` horizontal, `M3` vertical, double vias) avoiding all `blocked_tracks` and wire shorts!
  - `verify_routed_layout(netlist, routed, defect_map) -> dict`
    Independent DRC/LVS verifier returning `{"ok": bool, "errors": list[str], "used_bad_sites": int, "shorts": int, "unrouted_nets": int}`.
  - `export_nextpnr_preplace(defect_map) -> str` (valid Python script using `ctx.getBel` / blackout logic).
  - `export_openroad_blockages(defect_map, pitch_um=20.0) -> str` (valid OpenROAD OpenDB Tcl using `create_blockage` and `create_obstruction`).
  - `export_adaptive_polygons(routed, pitch_um=20.0) -> dict` (`{"layers": {"M2": [...], "M3": [...], "VIA23": [...]}, "svg": str}`).

## Package 3: `src/oxide_metrology` (Closes G4, G6, G7, G9)
- `oxide_metrology.tft_extract`:
  - `extract_tft_parameters(vg, id_lin, id_sat, vds_lin, vds_sat, w_um, l_um, cox_f_cm2, temp_k=300.0) -> dict`
    Returns `mu_lin_cm2_vs`, `mu_sat_cm2_vs`, `vth_v`, `ss_mv_dec`, `on_off_ratio`, `dit_cm2_ev`.
  - `extract_tlm_contact_resistance(lengths_um, total_resistances_ohm, width_um) -> dict`
    Returns `rc_ohm_mm`, `rsh_ohm_sq`, `r2`.
  - `generate_ngspice_model(params, model_name="IGZO_GEN1", polarity="n") -> str`
    Valid ngspice `.subckt` + `.model` incorporating extracted mobility, Vth, and series contact resistance.
- `oxide_metrology.reflectometry`:
  - `simulate_multilayer_reflectance(wavelengths_nm, layers, n_ambient=1.0, n_substrate=3.85) -> np.ndarray`
    Exact 2x2 Abeles transfer-matrix normal-incidence reflectance `R(lambda) in [0, 1]` for `layers = [(n_complex_or_float, thickness_nm), ...]`.
  - `fit_film_thickness(wavelengths_nm, measured_r, layers_template, fit_layer_idx, bounds_nm=(5.0, 500.0), n_ambient=1.0, n_substrate=3.85) -> dict`
    Multi-start optimization returning `{"thickness_nm": float, "rmse": float}`.
- `oxide_metrology.lockin_ir`:
  - `generate_synthetic_lit_stack(shape, n_frames, fps, f_mod_hz, hotspot_xy, signal_mk=15.0, noise_mk=50.0, phase_rad=0.4, rng=None) -> np.ndarray`
  - `demodulate_lockin(frames, fps, f_mod_hz) -> dict`
    Quadrature I/Q lock-in demodulation returning `{"amplitude_map": np.ndarray, "phase_map": np.ndarray, "peak_xy": tuple[int, int], "snr": float}`.
- `oxide_metrology.ald_sequencer`:
  - `SafetyInterlockError(RuntimeError)`
  - `AldSequencer(min_purge_s=5.0, max_temp_c=285.0, min_temp_c=120.0, max_pressure_torr=5.0)`
    Fail-closed `BDMADA-Al` + `H2O` sequencer. Enforces mutual exclusion of precursor/oxidant valves, mandatory purge duration between chemical pulses, temperature/pressure bounds, and emergency safe-state shutdown (`all_valves_closed()`).

## Package 4: `src/chiplet_foundry` (Closes G10, G11, G12)
- `chiplet_foundry.oxide_pdk`:
  - `anodic_al2o3_spec(anodize_v, ratio_nm_per_v=1.3, kappa=8.5, vdd=3.0) -> dict`
    Returns `thickness_nm`, `cox_uf_cm2`, `field_mv_cm`, `safe_processing_margin`.
  - `default_gen1_cmos_traveler() -> list[dict]`
  - `validate_process_traveler(steps) -> dict`
    Returns `{"ok": bool, "errors": list[str], "warnings": list[str]}`. Must reject banned chemicals (`HF`, `BOE`, `silane`, `phosphine`, `TMA`), reject `TMAH`/`KOH` on Al/Al2O3, reject `>150 C` after Te/TeSe deposition, require anodization bus isolation before semiconductor deposition, and warn on backside UV through TeSe.
- `chiplet_foundry.sap_interposer`:
  - `faraday_cu_plating(current_density_a_dm2=2.0, target_thickness_um=5.0, efficiency=0.95, seed_cu_nm=75.0, overetch_factor=1.0, trace_width_um=20.0) -> dict`
    Returns `rate_um_min`, `time_min`, `undercut_per_side_um`, `final_width_um`.
  - `microstrip_si_budget(width_um=20.0, thickness_um=5.0, dielectric_h_um=10.0, er=3.4, length_mm=5.0, rho_ohm_m=1.68e-8) -> dict`
    Hammerstad-Jensen finite-thickness microstrip model returning `z0_ohm`, `er_eff`, `r_ohm_cm`, `r_total_ohm`, `c_pf_mm`, `flight_time_ps`, `rc_delay_ps`, `min_unterminated_tr_ps`.
  - `generate_bow_lite_padring(die_w_um=3000.0, die_h_um=3000.0, pad_size_um=70.0, pad_pitch_um=180.0, n_data=16) -> dict`
    Returns `{"pads": list[dict], "total_ios": int, "min_edge_clearance_um": float, "overlap_free": bool}`.
- `chiplet_foundry.microfluidic_cooler`:
  - `solve_microchannel_cooler(n_dies=4, power_per_die_w=50.0, die_side_mm=10.0, n_channels_per_die=24, ch_width_um=200.0, ch_depth_um=1000.0, fin_width_um=200.0, base_thickness_mm=0.5, flow_ml_min_per_die=300.0, tim_um=30.0, tim_k=5.0, nusselt=5.0) -> dict`
    Returns `velocity_m_s`, `dh_um`, `reynolds`, `core_dp_kpa`, `water_dt_c`, `h_w_m2k`, `fin_efficiency`, `r_per_die_k_w`, `r_system_ideal_k_w`, `r_system_practical_low_k_w`, `r_system_practical_high_k_w`, `die_rise_ideal_c`.
  - `generate_coldplate_scad(n_dies=4, die_side_mm=10.0, n_channels_per_die=24, ch_width_um=200.0, ch_depth_um=1000.0, fin_width_um=200.0) -> str`
    Valid OpenSCAD defining both `cu_coldplate()` and `msla_manifold()` modules with O-ring groove.
