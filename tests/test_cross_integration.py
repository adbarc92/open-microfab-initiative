"""Cross-package integration and adversarial review-regression tests.

Verifies every P0/P1/P2 finding caught during cross-family model review
(Astra reviewing Claude; Neon reviewing Astra) plus end-to-end dataflow
connecting all four packages (chiplet_foundry -> oxide_metrology ->
defect_router -> litho_warp).
"""

import numpy as np
import pytest

from chiplet_foundry.oxide_pdk import (
    anodic_al2o3_spec,
    default_gen1_cmos_traveler,
    validate_process_traveler,
)
from chiplet_foundry.sap_interposer import faraday_cu_plating, generate_bow_lite_padring
from defect_router.compiler import (
    export_adaptive_polygons,
    route_around_defects,
    verify_routed_layout,
)
from defect_router.sea import DefectSea, run_multiplexed_bist
from litho_warp.hardware import monte_carlo_overlay_budget
from litho_warp.warp import invert_optical_distortion
from oxide_metrology.reflectometry import (
    fit_film_thickness,
    simulate_multilayer_reflectance,
)
from oxide_metrology.tft_extract import extract_tft_parameters


def test_review_regressions_litho_warp() -> None:
    # Astra P2: reject double-folded radial distortion model along ray from optical center
    folded_model = {
        "affine": [[1.0, 0.0], [0.0, 1.0]],
        "offset_um": [0.0, 0.0],
        "center_um": [0.0, 0.0],
        "scale_um": 1.0,
        "k1": -3.0,
        "k2": 3.0,
        "p1": 0.0,
        "p2": 0.0,
    }
    with pytest.raises(RuntimeError, match="invertible"):
        invert_optical_distortion(np.array([[1.0, 0.0]]), folded_model)

    # Astra P2: reject negative systematic reserve
    with pytest.raises(ValueError, match="systematic_reserve_nm"):
        monte_carlo_overlay_budget(n_sites=100, systematic_reserve_nm=-100.0)


def test_review_regressions_chiplet_foundry() -> None:
    base = default_gen1_cmos_traveler()
    # Astra P1: concentration-qualified HF49% and BOE6:1 must be blocked
    assert not validate_process_traveler([*base, {"name": "E1", "chemicals": ["HF49%"], "temp_c": 25}])["ok"]
    assert not validate_process_traveler([*base, {"name": "E2", "chemicals": ["BOE6:1"], "temp_c": 25}])["ok"]
    # Astra P1: lowercase ph3 and (CH3)3Al must be blocked (while pH3 stays distinct)
    assert not validate_process_traveler([*base, {"name": "E3", "chemicals": ["ph3"], "temp_c": 25}])["ok"]
    assert not validate_process_traveler([*base, {"name": "E4", "chemicals": ["(CH3)3Al"], "temp_c": 25}])["ok"]
    # Astra P1: selenium-first alloy Se0.2Te0.8 must trigger the 150 C ceiling
    se_first = [
        {"name": "DEP", "deposits": ["Se0.2Te0.8"], "chemicals": ["Ar"], "temp_c": 100},
        {"name": "ANN", "chemicals": ["N2"], "temp_c": 225},
    ]
    assert not validate_process_traveler(se_first)["ok"]

    # Astra P2: retained seed included in final_thickness_um (0 overetch -> exact target_thickness_um)
    pl0 = faraday_cu_plating(target_thickness_um=5.0, seed_cu_nm=75.0, overetch_factor=0.0)
    assert abs(pl0["final_thickness_um"] - 5.0) < 1e-9

    # Astra P2: narrow die cannot produce pads outside die edge
    with pytest.raises(ValueError, match="die dimensions"):
        generate_bow_lite_padring(die_w_um=5000.0, die_h_um=50.0)


def test_review_regressions_defect_router() -> None:
    sea = DefectSea(rows=6, cols=6, p_transistor=0.95, d_per_site=8, track_defect_rate=0.01, seed=3)
    dmap = run_multiplexed_bist(sea)
    netlist = {"gates": ["g0", "g1"], "nets": [{"name": "n0", "src": "g0", "dsts": ["g1"]}]}
    routed = route_around_defects(netlist, dmap)
    assert verify_routed_layout(netlist, routed, dmap)["ok"] is True

    # Astra P1: mismatched tracks_per_site must fail verification
    bad_tps = {**routed, "tracks_per_site": 8}
    assert verify_routed_layout(netlist, bad_tps, dmap)["ok"] is False

    # Astra P1: overlapping 3rd cut at (0, 0) between (-0.17, -0.17) and (0.17, 0.17) must fail
    if routed["nets"] and routed["nets"][0]["vias"]:
        v0 = routed["nets"][0]["vias"][0]
        bad_vias = [*routed["nets"][0]["vias"], {"y": v0["y"], "x": v0["x"], "dy": 0.0, "dx": 0.0}]
        bad_net = {**routed["nets"][0], "vias": bad_vias}
        bad_routed = {**routed, "nets": [bad_net, *routed["nets"][1:]]}
        assert verify_routed_layout(netlist, bad_routed, dmap)["ok"] is False

    # Astra P2: duplicate driver on two named nets must raise ValueError (no infinite rip-up)
    dup_drv = {
        "gates": ["g0", "g1", "g2"],
        "nets": [
            {"name": "n0", "src": "g0", "dsts": ["g1"]},
            {"name": "n1", "src": "g0", "dsts": ["g2"]},
        ],
    }
    with pytest.raises(ValueError, match="multiple nets"):
        route_around_defects(dup_drv, dmap)

    # Astra P1: reversed segment endpoints still export valid normalized polygons
    if routed["nets"] and routed["nets"][0]["segments"]:
        seg = dict(routed["nets"][0]["segments"][0])
        seg["x0"], seg["x1"] = seg["x1"], seg["x0"]
        seg["y0"], seg["y1"] = seg["y1"], seg["y0"]
        rev_routed = {**routed, "nets": [{**routed["nets"][0], "segments": [seg]}]}
        poly = export_adaptive_polygons(rev_routed, pitch_um=20.0)
        pts = poly["layers"][seg["layer"]][0]["points"]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        assert max(xs) > min(xs) and max(ys) > min(ys)


def test_end_to_end_four_package_pipeline() -> None:
    # 1. Oxide PDK -> anodic dielectric thickness & Cox
    ox = anodic_al2o3_spec(anodize_v=15.0)
    assert ox["safe_processing_margin"] is True

    # 2. Reflectometry verifies the grown anodic Al2O3 thickness on Si
    wl = np.linspace(400.0, 850.0, 121)
    r_meas = simulate_multilayer_reflectance(wl, [(1.65, ox["thickness_nm"])], n_substrate=3.85)
    fit = fit_film_thickness(wl, r_meas, [(1.65, 50.0)], fit_layer_idx=0, bounds_nm=(5.0, 100.0))
    assert abs(fit["thickness_nm"] - ox["thickness_nm"]) < 0.5

    # 3. TFT extractor uses the PDK Cox (uF/cm^2 -> F/cm^2)
    vg = np.linspace(-1.0, 3.5, 181)
    cox_f_cm2 = ox["cox_uf_cm2"] * 1e-6
    id_lin = np.maximum(1e-12 + 1e-8 * 10.0 ** np.clip((vg - 0.6) / 0.11, -12, 0) + 10.0 * cox_f_cm2 * 10.0 * np.maximum(vg - 0.65, 0.0) * 0.1, 1e-12)
    id_sat = np.maximum(1e-12 + 1e-8 * 10.0 ** np.clip((vg - 0.6) / 0.11, -12, 0) + 0.5 * 10.0 * cox_f_cm2 * 10.0 * np.maximum(vg - 0.6, 0.0) ** 2, 1e-12)
    tft = extract_tft_parameters(vg, id_lin, id_sat, 0.1, 3.0, 100.0, 10.0, cox_f_cm2)
    assert 8.5 < tft["mu_sat_cm2_vs"] < 11.5

    # 4. Route a defect-tolerant 12-gate circuit on a 94%-yield wafer -> adaptive polygons
    sea = DefectSea(rows=8, cols=8, p_transistor=0.94, d_per_site=8, track_defect_rate=0.02, seed=13)
    dmap = run_multiplexed_bist(sea)
    netlist = {
        "gates": [f"g{i}" for i in range(12)],
        "nets": [{"name": f"n{i}", "src": f"g{i}", "dsts": [f"g{i + 1}"]} for i in range(11)],
    }
    routed = route_around_defects(netlist, dmap)
    assert verify_routed_layout(netlist, routed, dmap)["ok"] is True
    assert len(export_adaptive_polygons(routed)["layers"]["M2"]) > 0
