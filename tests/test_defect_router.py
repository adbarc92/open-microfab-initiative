import pytest

from defect_router.compiler import (
    export_adaptive_polygons,
    export_nextpnr_preplace,
    export_openroad_blockages,
    route_around_defects,
    verify_routed_layout,
)
from defect_router.sea import DefectSea, analytical_yield_model, run_multiplexed_bist


def _make_counter_netlist(n_gates: int = 24) -> dict:
    gates = [f"g{i}" for i in range(n_gates)]
    nets = []
    for i in range(n_gates - 1):
        dsts = [f"g{i + 1}"]
        if i + 3 < n_gates and i % 4 == 0:
            dsts.append(f"g{i + 3}")
        nets.append({"name": f"n{i}", "src": f"g{i}", "dsts": dsts})
    return {"gates": gates, "nets": nets}


def test_analytical_yield_matches_astra_benchmarks() -> None:
    y94_1k = analytical_yield_model(p_transistor=0.94, target_gates=1000, d_per_site=8, final_metal_ppm=5.0)
    assert abs(y94_1k["site_survival"] - 0.94**8) < 1e-6
    assert 44 <= y94_1k["required_m_per_neighborhood"] <= 50
    assert abs(y94_1k["final_metal_survival"] - (1.0 - 5e-6) ** 4000) < 1e-5

    y94_10k_5ppm = analytical_yield_model(p_transistor=0.94, target_gates=10000, d_per_site=8, final_metal_ppm=5.0)
    y94_10k_100ppm = analytical_yield_model(p_transistor=0.94, target_gates=10000, d_per_site=8, final_metal_ppm=100.0)
    assert 0.80 < y94_10k_5ppm["final_metal_survival"] < 0.84
    assert y94_10k_100ppm["final_metal_survival"] < 0.025


def test_bist_detects_all_defects_and_routes_around_them() -> None:
    sea = DefectSea(rows=12, cols=12, p_transistor=0.94, d_per_site=8, track_defect_rate=0.04, seed=7)
    dmap = run_multiplexed_bist(sea, n_pads=32, clock_hz=1e6)
    assert dmap["n_pads"] == 32
    assert dmap["total_sites"] == 144
    assert 40 < dmap["usable_count"] < 120
    assert dmap["test_time_s"] > 2.0

    # Verify BIST ground-truth fidelity: every reported pass site is actually intact in sea
    for entry in dmap["sites"]:
        r, c = entry["site"]
        assert (entry["logic"] == "pass") == sea.is_site_functional(r, c)

    netlist = _make_counter_netlist(n_gates=24)
    routed = route_around_defects(netlist, dmap)
    ver = verify_routed_layout(netlist, routed, dmap)
    assert ver["ok"] is True, f"DRC/LVS failed: {ver['errors']}"
    assert ver["used_bad_sites"] == 0
    assert ver["shorts"] == 0
    assert ver["unrouted_nets"] == 0


def test_eda_and_polygon_exports() -> None:
    sea = DefectSea(rows=8, cols=8, p_transistor=0.92, d_per_site=8, track_defect_rate=0.05, seed=99)
    dmap = run_multiplexed_bist(sea)
    netlist = _make_counter_netlist(n_gates=10)
    routed = route_around_defects(netlist, dmap)

    np_script = export_nextpnr_preplace(dmap)
    assert "getBel" in np_script and "def " in np_script

    or_tcl = export_openroad_blockages(dmap, pitch_um=20.0)
    assert "create_blockage" in or_tcl
    assert "create_obstruction" in or_tcl
    assert "create_placement_blockage" not in or_tcl

    poly = export_adaptive_polygons(routed, pitch_um=20.0)
    assert len(poly["layers"]["M2"]) > 0
    assert len(poly["layers"]["M3"]) > 0
    assert len(poly["layers"]["VIA23"]) >= 2  # double vias
    assert "<svg" in poly["svg"] and "</svg>" in poly["svg"]
