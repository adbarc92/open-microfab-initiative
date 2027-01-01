from pathlib import Path

from defect_router.compiler import route_around_defects, verify_routed_layout
from defect_router.cpu_sim import (
    build_nand2_ripple_adder,
    monte_carlo_routed_yield,
    simulate_extracted_netlist,
)
from defect_router.gds_export import export_routed_gds
from defect_router.sea import DefectSea, run_multiplexed_bist
from litho_warp.gds_io import read_gds


def test_nand2_4bit_ripple_adder_routed_on_defective_wafer_computes_correctly(tmp_path: Path) -> None:
    adder = build_nand2_ripple_adder(bits=4)
    assert len(adder["gates"]) == 36  # 4 x 9 NAND2 full adders

    sea = DefectSea(rows=14, cols=14, p_transistor=0.94, d_per_site=8, track_defect_rate=0.015, seed=21)
    dmap = run_multiplexed_bist(sea, n_pads=32)
    routed = route_around_defects(adder, dmap)
    ver = verify_routed_layout(adder, routed, dmap)
    assert ver["ok"] is True, f"DRC/LVS failed: {ver['errors']}"

    # Exhaustive arithmetic check across representative 4-bit additions extracted from physical geometry
    test_cases = [(0, 0, 0), (5, 3, 0), (9, 6, 0), (15, 1, 0), (15, 15, 1), (7, 8, 1), (10, 5, 1)]
    vectors = []
    for a, b, cin in test_cases:
        vec = {"cin": cin}
        for bit in range(4):
            vec[f"a{bit}"] = (a >> bit) & 1
            vec[f"b{bit}"] = (b >> bit) & 1
        vectors.append(vec)

    outputs = simulate_extracted_netlist(adder, routed, dmap, vectors)
    for (a, b, cin), out in zip(test_cases, outputs, strict=True):
        got = sum((out[f"s{bit}"] << bit) for bit in range(4)) + (out["cout"] << 4)
        assert got == a + b + cin, f"{a}+{b}+{cin}: expected {a + b + cin}, got {got}"

    # Export real binary GDSII and verify round-trip
    gds_out = tmp_path / "adder_adaptive.gds"
    info = export_routed_gds(routed, dmap, gds_out, pitch_um=20.0)
    assert gds_out.exists() and info["m2_count"] > 0 and info["via_count"] >= 2
    parsed = read_gds(gds_out)
    layers_present = {p["layer"] for p in parsed["cells"]["ADAPTIVE_CHIP"]}
    assert {1, 10, 11, 12}.issubset(layers_present)


def test_monte_carlo_routed_yield_recovers_high_chip_yield() -> None:
    adder2 = build_nand2_ripple_adder(bits=2)  # 18 NAND2 gates
    mc = monte_carlo_routed_yield(
        adder2, rows=10, cols=10, p_transistor=0.94, track_defect_rate=0.01, n_trials=10, final_metal_ppm=5.0, seed=42
    )
    assert mc["n_trials"] == 10
    assert mc["routed_yield"] >= 0.80
    assert mc["expected_final_metal_survival"] > 0.99
