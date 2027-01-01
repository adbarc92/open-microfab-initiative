from chiplet_foundry.microfluidic_cooler import (
    generate_coldplate_scad,
    solve_microchannel_cooler,
)
from chiplet_foundry.oxide_pdk import (
    anodic_al2o3_spec,
    default_gen1_cmos_traveler,
    validate_process_traveler,
)
from chiplet_foundry.sap_interposer import (
    faraday_cu_plating,
    generate_bow_lite_padring,
    microstrip_si_budget,
)


def test_anodic_oxide_and_hf_free_traveler_drc() -> None:
    spec = anodic_al2o3_spec(anodize_v=15.0, ratio_nm_per_v=1.3, kappa=8.5, vdd=3.0)
    assert abs(spec["thickness_nm"] - 19.5) < 1e-6
    assert abs(spec["cox_uf_cm2"] - 0.386) < 0.01
    assert abs(spec["field_mv_cm"] - 1.538) < 0.02
    assert spec["safe_processing_margin"] is True

    fragile = anodic_al2o3_spec(anodize_v=2.3)
    assert fragile["safe_processing_margin"] is False

    good_traveler = default_gen1_cmos_traveler()
    res = validate_process_traveler(good_traveler)
    assert res["ok"] is True, f"Default traveler failed: {res['errors']}"

    # Sabotage tests: banned HF, TMAH on Al, and high-temp anneal after TeSe must ALL fail
    bad_hf = [*good_traveler, {"name": "BAD_ETCH", "chemicals": ["6:1 BOE (HF)"], "temp_c": 25}]
    assert validate_process_traveler(bad_hf)["ok"] is False

    bad_tmah = [{"name": "DEV", "chemicals": ["TMAH 2.38%"], "exposed_materials": ["Al", "Al2O3"], "temp_c": 25}]
    assert validate_process_traveler(bad_tmah)["ok"] is False

    bad_thermal = [*good_traveler, {"name": "LATE_ANNEAL", "chemicals": ["air"], "temp_c": 225}]
    assert validate_process_traveler(bad_thermal)["ok"] is False


def test_sap_copper_plating_and_50ohm_microstrip_and_bow_lite() -> None:
    pl = faraday_cu_plating(
        current_density_a_dm2=2.0,
        target_thickness_um=5.0,
        efficiency=0.95,
        seed_cu_nm=75.0,
        overetch_factor=1.0,
        trace_width_um=20.0,
    )
    assert abs(pl["rate_um_min"] - 0.419) < 0.01
    assert abs(pl["time_min"] - 11.93) < 0.3
    assert abs(pl["undercut_per_side_um"] - 0.15) < 0.01
    assert abs(pl["final_width_um"] - 19.7) < 0.05

    si = microstrip_si_budget(width_um=20.0, thickness_um=5.0, dielectric_h_um=10.0, er=3.4, length_mm=5.0)
    assert abs(si["r_ohm_cm"] - 1.68) < 0.02
    assert abs(si["r_total_ohm"] - 0.84) < 0.02
    assert 47.0 <= si["z0_ohm"] <= 52.0
    assert 22.0 <= si["flight_time_ps"] <= 30.0
    assert 130.0 <= si["min_unterminated_tr_ps"] <= 185.0

    ring = generate_bow_lite_padring(die_w_um=3000.0, die_h_um=3000.0, pad_size_um=70.0, pad_pitch_um=180.0, n_data=16)
    assert ring["total_ios"] >= 32
    assert ring["overlap_free"] is True
    assert ring["min_edge_clearance_um"] >= 50.0


def test_200w_microfluidic_cooler_physics_and_scad() -> None:
    th = solve_microchannel_cooler(
        n_dies=4,
        power_per_die_w=50.0,
        die_side_mm=10.0,
        n_channels_per_die=24,
        ch_width_um=200.0,
        ch_depth_um=1000.0,
        fin_width_um=200.0,
        base_thickness_mm=0.5,
        flow_ml_min_per_die=300.0,
        tim_um=30.0,
        tim_k=5.0,
        nusselt=5.0,
    )
    assert abs(th["velocity_m_s"] - 1.04) < 0.05
    assert 310.0 <= th["reynolds"] <= 390.0
    assert abs(th["water_dt_c"] - 2.39) < 0.1
    assert 2.0 <= th["core_dp_kpa"] <= 6.0
    assert 0.065 <= th["r_system_ideal_k_w"] <= 0.105
    assert th["r_system_practical_high_k_w"] <= 0.20

    scad = generate_coldplate_scad()
    assert "module cu_coldplate" in scad
    assert "module msla_manifold" in scad
    assert "difference()" in scad
