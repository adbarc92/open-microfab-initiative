import csv
from pathlib import Path

from chiplet_foundry.bow_channel import (
    crc16_ccitt,
    simulate_bow_channel_eye,
    simulate_bow_link_retry,
)
from chiplet_foundry.procurement import export_all_boms_csv
from chiplet_foundry.test_chip_gds import generate_gen1_test_coupon_gds
from litho_warp.gds_io import read_gds


def test_gen1_8mask_cmos_test_coupon_gds(tmp_path: Path) -> None:
    out_gds = tmp_path / "gen1_oxide_cmos_coupon.gds"
    meta = generate_gen1_test_coupon_gds(out_gds, die_w_um=10000.0, die_h_um=10000.0)
    assert out_gds.exists() and out_gds.stat().st_size > 2000
    assert meta["moire_stations"] == 4
    assert meta["has_anodization_bus"] is True
    assert meta["ring_osc_stages"] == 11

    parsed = read_gds(out_gds)
    layers = {p["layer"] for p in parsed["cells"]["GEN1_CMOS_COUPON"]}
    # All 8 process masks + layer 99 Moire kerf marks present
    assert {1, 2, 3, 4, 5, 6, 7, 8, 99}.issubset(layers)


def test_bow_channel_eye_and_crc_retry() -> None:
    # Flip-chip / adaptive RDL (0.075 nH) at 2 Gbps over 10 mm should have wider eye than 2 nH wire bond at 4 Gbps
    eye_fc = simulate_bow_channel_eye(bit_rate_gbps=2.0, length_mm=10.0, bond_inductance_nh=0.075, seed=7)
    eye_wb_fast = simulate_bow_channel_eye(bit_rate_gbps=4.0, length_mm=10.0, bond_inductance_nh=2.0, seed=7)
    assert eye_fc["eye_open"] is True
    assert eye_fc["eye_height_mv"] > eye_wb_fast["eye_height_mv"]
    assert eye_fc["insertion_loss_db_nyquist"] < 0.0

    # Standard CRC-16/CCITT-FALSE check value for b"123456789" == 0x29B1
    assert crc16_ccitt(b"123456789") == 0x29B1

    link = simulate_bow_link_retry(n_frames=500, frame_bytes=64, ber=1e-4, seed=42)
    assert link["uncorrected_errors"] == 0
    assert 0.80 < link["goodput_efficiency"] < 1.0
    assert link["retransmissions"] > 0


def test_procurement_csv_boms_export(tmp_path: Path) -> None:
    files = export_all_boms_csv(tmp_path)
    assert len(files) >= 5
    totals = {}
    for f in files:
        p = Path(f)
        assert p.exists()
        with p.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        assert len(rows) >= 5
        totals[p.name] = sum(float(r["ext_cost_usd"]) for r in rows)

    assert 2300.0 <= totals["tier1_desk_bom.csv"] <= 2700.0
    assert 24000.0 <= totals["tier2_lean_shared_bom.csv"] <= 26000.0
    assert 34000.0 <= totals["tier2_complete_surplus_bom.csv"] <= 36000.0
    assert 800.0 <= totals["pillar1_sub500nm_upgrade_bom.csv"] <= 950.0
    assert 420.0 <= totals["cooler_200w_bom.csv"] <= 520.0
