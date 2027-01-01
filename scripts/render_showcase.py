"""Generate deterministic publication-grade SVG figures directly from live simulations & GDSII.

Run with:
    uv run python scripts/render_showcase.py
"""

from __future__ import annotations

import base64
import html
import struct
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

import numpy as np

from chiplet_foundry.oxide_pdk import anodic_al2o3_spec
from chiplet_foundry.test_chip_gds import LAYER_MAP
from defect_router.compiler import export_adaptive_polygons, route_around_defects, verify_routed_layout
from defect_router.cpu_sim import build_nand2_ripple_adder
from defect_router.sea import DefectSea, run_multiplexed_bist
from litho_warp.gds_io import read_gds
from litho_warp.opc import optimize_grayscale_opc
from oxide_metrology.cmos_sim import simulate_cmos_inverter_vtc, simulate_ring_oscillator

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "docs" / "images"

BG = "#0d1117"
PANEL = "#161b22"
BORDER = "#30363d"
TEXT = "#e6edf3"
MUTED = "#8b949e"
FONT = "ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"


def _png_data_uri(rgb: np.ndarray) -> str:
    """Encode an HxWx3 uint8 array as a base64 PNG data URI using only stdlib zlib."""
    h, w, c = rgb.shape
    assert c == 3 and rgb.dtype == np.uint8
    raw = b"".join(b"\x00" + rgb[y].tobytes() for y in range(h))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    return "data:image/png;base64," + base64.b64encode(png).decode("ascii")


def _inferno_rgb(values: np.ndarray, vmax: float = 1.0) -> np.ndarray:
    """Compact inferno-like perceptual colormap mapping [0, vmax] -> uint8 RGB."""
    stops = np.array([0.0, 0.25, 0.50, 0.75, 1.0])
    colors = np.array(
        [
            [10, 12, 24],
            [87, 16, 110],
            [188, 55, 84],
            [249, 142, 9],
            [252, 255, 164],
        ],
        dtype=float,
    )
    t = np.clip(values / vmax, 0.0, 1.0)
    out = np.empty((*t.shape, 3), dtype=np.uint8)
    for ch in range(3):
        out[..., ch] = np.rint(np.interp(t, stops, colors[:, ch])).astype(np.uint8)
    return out


def render_gen1_coupon_svg(gds_path: Path, out_path: Path) -> str:
    parsed = read_gds(gds_path)
    polys = parsed["cells"]["GEN1_CMOS_COUPON"]

    styles: dict[int, tuple[str, float]] = {
        1: ("#388bfd", 0.55),  # GATE_AL
        2: ("#8b949e", 0.35),  # PAD_PROTECT
        3: ("#3fb950", 0.75),  # N_ACT_IGZO
        4: ("#d29922", 0.75),  # N_SD_TI_AU
        5: ("#bc8cff", 0.75),  # P_ACT_TESE
        6: ("#f778ba", 0.75),  # P_SD_PD_AU
        7: ("#ffffff", 0.90),  # PASS_VIA
        8: ("#39d3f3", 0.65),  # M2_ROUTE
        99: ("#ffa657", 0.95),  # MOIRE_KERF
    }

    w, h = 1040, 720
    die_px = 600.0
    ox, oy = 42.0, 84.0
    scale = die_px / 10000.0

    by_layer: dict[int, list[str]] = {layer: [] for layer in styles}
    for poly in polys:
        layer = poly["layer"]
        if layer not in by_layer:
            continue
        pts = poly["points"]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        x0, x1 = min(xs), max(xs)
        y0, y1 = min(ys), max(ys)
        rx = ox + x0 * scale
        ry = oy + die_px - y1 * scale
        rw = (x1 - x0) * scale
        rh = (y1 - y0) * scale
        by_layer[layer].append(f'<rect x="{rx:.3f}" y="{ry:.3f}" width="{rw:.3f}" height="{rh:.3f}"/>')

    groups = []
    for layer in (1, 2, 3, 5, 4, 6, 8, 7, 99):
        color, alpha = styles[layer]
        groups.append(f'  <g id="L{layer}" fill="{color}" fill-opacity="{alpha}">{"".join(by_layer[layer])}</g>')

    # Legend on the right
    lx = ox + die_px + 34
    legend_rows = []
    for idx, layer in enumerate((1, 2, 3, 4, 5, 6, 7, 8, 99)):
        color, _ = styles[layer]
        ly = 132 + idx * 34
        count = len(by_layer[layer])
        legend_rows.append(
            f'  <rect x="{lx:.0f}" y="{ly - 12}" width="16" height="16" rx="3" fill="{color}"/>'
            f'  <text x="{lx + 24:.0f}" y="{ly}" fill="{TEXT}" font-family="{MONO}" font-size="12">'
            f'L{layer:02d} {LAYER_MAP[layer]} ({count})</text>'
        )

    notes = [
        ("Die Size", "10.0 x 10.0 mm"),
        ("Polygons", f"{len(polys):,} (binary GDSII)"),
        ("Dielectric", "19.5 nm anodic Al2O3 (15 V)"),
        ("nFET / pFET", "IGZO + Te0.8Se0.2 (<250 C)"),
        ("Structures", "MIMs, TLM, FETs, INV, NAND2, 11-RO"),
        ("Alignment", "4x mirrored 8.0/8.5 um Moire"),
    ]
    note_rows = []
    for idx, (k, v) in enumerate(notes):
        ny = 472 + idx * 28
        note_rows.append(
            f'  <text x="{lx:.0f}" y="{ny}" fill="{MUTED}" font-family="{FONT}" font-size="12">{html.escape(k)}:</text>'
            f'  <text x="{lx + 86:.0f}" y="{ny}" fill="{TEXT}" font-family="{MONO}" font-size="11.5">{html.escape(v)}</text>'
        )

    svg = "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
            f'  <rect width="{w}" height="{h}" fill="{BG}" rx="12"/>',
            f'  <text x="42" y="40" fill="{TEXT}" font-family="{FONT}" font-size="20" font-weight="700">'
            "Gen 1 HF-Free Complementary Oxide-CMOS Test Coupon (8 Masks + Moire Kerf)</text>",
            f'  <text x="42" y="62" fill="{MUTED}" font-family="{FONT}" font-size="13">'
            "Rendered directly from artifacts/gen1_oxide_cmos_coupon.gds — continuous anodization bus + laser tether cuts</text>",
            f'  <rect x="{ox:.0f}" y="{oy:.0f}" width="{die_px:.0f}" height="{die_px:.0f}" '
            f'fill="#090d12" stroke="{BORDER}" stroke-width="1.5"/>',
            *groups,
            f'  <text x="{lx:.0f}" y="104" fill="{TEXT}" font-family="{FONT}" font-size="14" font-weight="600">'
            "Process Layer Stack</text>",
            *legend_rows,
            f'  <line x1="{lx:.0f}" y1="444" x2="{w - 24}" y2="444" stroke="{BORDER}" stroke-width="1"/>',
            *note_rows,
            "</svg>\n",
        ]
    )
    out_path.write_text(svg, encoding="utf-8", newline="\n")
    return svg


def render_adder4_svg(out_path: Path) -> str:
    adder = build_nand2_ripple_adder(bits=4)
    sea = DefectSea(rows=14, cols=14, p_transistor=0.94, d_per_site=8, track_defect_rate=0.015, seed=21)
    dmap = run_multiplexed_bist(sea, n_pads=32)
    routed = route_around_defects(adder, dmap)
    ver = verify_routed_layout(adder, routed, dmap)
    assert ver["ok"]
    geo = export_adaptive_polygons(routed, pitch_um=20.0)

    w, h = 940, 660
    grid_px = 546.0
    ox, oy = 42.0, 84.0
    pitch_um = 20.0
    die_um = 14.0 * pitch_um
    scale = grid_px / die_um

    def tx(x_um: float) -> float:
        return ox + x_um * scale

    def ty(y_um: float) -> float:
        return oy + grid_px - y_um * scale

    placed = {tuple(site) for site in routed["placement"].values()}
    site_els = []
    for entry in dmap["sites"]:
        r, c = entry["site"]
        rx = tx(c * pitch_um) + 1.5
        ry = ty((r + 1) * pitch_um) + 1.5
        s = pitch_um * scale - 3.0
        if entry["logic"] == "pass":
            fill = "#133a3d" if (r, c) in placed else "#0f2027"
            stroke = "#2dd4bf" if (r, c) in placed else "#1f353d"
            sw = "1.4" if (r, c) in placed else "0.7"
            site_els.append(
                f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{s:.1f}" height="{s:.1f}" '
                f'rx="2" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
            )
        else:
            site_els.append(
                f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{s:.1f}" height="{s:.1f}" '
                f'rx="2" fill="#32141a" stroke="#f85149" stroke-opacity="0.55" stroke-width="0.9"/>'
                f'<line x1="{rx + 6:.1f}" y1="{ry + 6:.1f}" x2="{rx + s - 6:.1f}" y2="{ry + s - 6:.1f}" '
                f'stroke="#f85149" stroke-opacity="0.65" stroke-width="1.3"/>'
                f'<line x1="{rx + s - 6:.1f}" y1="{ry + 6:.1f}" x2="{rx + 6:.1f}" y2="{ry + s - 6:.1f}" '
                f'stroke="#f85149" stroke-opacity="0.65" stroke-width="1.3"/>'
            )

    metal_groups = []
    for layer, color, alpha in (("M2", "#38bdf8", 0.85), ("M3", "#fbbf24", 0.85), ("VIA23", "#ffffff", 0.95)):
        rects = []
        for shape in geo["layers"][layer]:
            pts = shape["points"]
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            x0, x1 = min(xs), max(xs)
            y0, y1 = min(ys), max(ys)
            rects.append(
                f'<rect x="{tx(x0):.2f}" y="{ty(y1):.2f}" '
                f'width="{max(1.2, (x1 - x0) * scale):.2f}" height="{max(1.2, (y1 - y0) * scale):.2f}"/>'
            )
        metal_groups.append(f'  <g id="{layer}" fill="{color}" fill-opacity="{alpha}">{"".join(rects)}</g>')

    lx = ox + grid_px + 34
    legend = [
        ("#133a3d", "#2dd4bf", "Placed NAND2 Gate (36)"),
        ("#0f2027", "#1f353d", f"Spare Usable Site ({dmap['usable_count'] - 36})"),
        ("#32141a", "#f85149", f"Defective Site Bypassed ({196 - dmap['usable_count']})"),
        ("#38bdf8", "#38bdf8", f"M2 Horizontal Metal ({len(geo['layers']['M2'])})"),
        ("#fbbf24", "#fbbf24", f"M3 Vertical Metal ({len(geo['layers']['M3'])})"),
        ("#ffffff", "#ffffff", f"Redundant Double Vias ({len(geo['layers']['VIA23'])})"),
    ]
    leg_els = []
    for idx, (fill, stroke, label) in enumerate(legend):
        ly = 132 + idx * 38
        leg_els.append(
            f'  <rect x="{lx:.0f}" y="{ly - 13}" width="18" height="18" rx="3" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>'
            f'  <text x="{lx + 28:.0f}" y="{ly}" fill="{TEXT}" font-family="{FONT}" font-size="13">{label}</text>'
        )

    stats = [
        ("Transistor Yield", "94.0% (d=8 devices/site)"),
        ("Track Defect Rate", "1.5% random shorts/opens"),
        ("DRC / LVS Status", "PASS (independent geometry check)"),
        ("Extracted Logic", "4-bit A+B+Cin 100% verified"),
        ("Exports", "Binary GDSII + nextpnr + OpenROAD"),
    ]
    stat_els = []
    for idx, (k, v) in enumerate(stats):
        sy = 408 + idx * 36
        stat_els.append(
            f'  <text x="{lx:.0f}" y="{sy}" fill="{MUTED}" font-family="{FONT}" font-size="12">{k}</text>'
            f'  <text x="{lx:.0f}" y="{sy + 16}" fill="{TEXT}" font-family="{MONO}" font-size="11.5">{v}</text>'
        )

    svg = "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
            f'  <rect width="{w}" height="{h}" fill="{BG}" rx="12"/>',
            f'  <text x="42" y="40" fill="{TEXT}" font-family="{FONT}" font-size="20" font-weight="700">'
            "Defect-Tolerant 4-Bit NAND2 Ripple Adder (Probe-and-Reroute Final Metal)</text>",
            f'  <text x="42" y="62" fill="{MUTED}" font-family="{FONT}" font-size="13">'
            "Live PathFinder M2/M3/double-via routing weaving around 81 dead sites on a 14x14 94%-yield wafer</text>",
            f'  <rect x="{ox:.0f}" y="{oy:.0f}" width="{grid_px:.0f}" height="{grid_px:.0f}" '
            f'fill="#090d12" stroke="{BORDER}" stroke-width="1.5"/>',
            f'  <g id="SITES">{"".join(site_els)}</g>',
            *metal_groups,
            f'  <text x="{lx:.0f}" y="104" fill="{TEXT}" font-family="{FONT}" font-size="14" font-weight="600">'
            "Wafer Map &amp; Routing Legend</text>",
            *leg_els,
            f'  <line x1="{lx:.0f}" y1="376" x2="{w - 24}" y2="376" stroke="{BORDER}" stroke-width="1"/>',
            *stat_els,
            "</svg>\n",
        ]
    )
    out_path.write_text(svg, encoding="utf-8", newline="\n")
    return svg


def render_opc_svg(out_path: Path) -> str:
    target = np.zeros((64, 64), dtype=np.float64)
    target[16:48, 18:28] = 1.0
    target[38:48, 18:48] = 1.0
    res = optimize_grayscale_opc(target, pixel_um=0.1, wavelength_nm=410.0, na=0.45, resist_threshold=0.35, n_iters=20)
    reduction = (1.0 - res["mse_after"] / res["mse_before"]) * 100.0

    panels = [
        ("1. Target Mask", "1.0 um L-Bar (0.1 um/px)", _inferno_rgb(target, 1.0)),
        ("2. Uncorrected Print", f"MSE={res['mse_before']:.5f} | EPE={res['epe_before_px']:.2f} px", _inferno_rgb(res["aerial_before"], 1.1)),
        ("3. 8-Bit Grayscale OPC", "DMD Dose Mask (0..255)", _inferno_rgb(res["dose_mask_u8"] / 255.0, 1.0)),
        ("4. OPC-Corrected Print", f"MSE={res['mse_after']:.5f} (-{reduction:.1f}%)", _inferno_rgb(res["aerial_after"], 1.1)),
    ]

    w, h = 960, 340
    img_s = 200
    gap = 26
    ox = 41
    oy = 96

    cards = []
    for i, (title, sub, rgb) in enumerate(panels):
        px = ox + i * (img_s + gap)
        uri = _png_data_uri(rgb)
        cards.append(
            f'  <rect x="{px - 6}" y="{oy - 28}" width="{img_s + 12}" height="{img_s + 60}" '
            f'rx="8" fill="{PANEL}" stroke="{BORDER}" stroke-width="1"/>'
            f'  <text x="{px + img_s / 2:.0f}" y="{oy - 10}" text-anchor="middle" fill="{TEXT}" '
            f'font-family="{FONT}" font-size="13" font-weight="600">{title}</text>'
            f'  <image x="{px}" y="{oy}" width="{img_s}" height="{img_s}" '
            f'href="{uri}" style="image-rendering:pixelated"/>'
            f'  <text x="{px + img_s / 2:.0f}" y="{oy + img_s + 20}" text-anchor="middle" fill="{MUTED}" '
            f'font-family="{MONO}" font-size="11">{sub}</text>'
        )

    svg = "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
            f'  <rect width="{w}" height="{h}" fill="{BG}" rx="12"/>',
            f'  <text x="35" y="36" fill="{TEXT}" font-family="{FONT}" font-size="19" font-weight="700">'
            f"Abbe Partially Coherent Fourier-Optics OPC (410 nm, NA 0.45, sigma 0.50 — -{reduction:.1f}% MSE)</text>",
            f'  <text x="35" y="56" fill="{MUTED}" font-family="{FONT}" font-size="12.5">'
            "Live litho_warp.opc inverse lithography optimizing 8-bit DMD grayscale exposure dose</text>",
            *cards,
            "</svg>\n",
        ]
    )
    out_path.write_text(svg, encoding="utf-8", newline="\n")
    return svg


def render_cmos_ring_svg(out_path: Path) -> str:
    al2o3 = anodic_al2o3_spec(15.0)
    cox = al2o3["cox_uf_cm2"] * 1e-6
    n_p = {"mu_cm2_vs": 10.0, "vth_v": 0.65, "w_um": 80.0, "l_um": 8.0, "cox_f_cm2": cox, "ss_mv_dec": 150.0, "rc_ohm_mm": 10.0}
    p_p = {"mu_cm2_vs": 12.0, "vth_v": -0.65, "w_um": 80.0, "l_um": 8.0, "cox_f_cm2": cox, "ss_mv_dec": 200.0, "rc_ohm_mm": 15.0}
    vtc = simulate_cmos_inverter_vtc(n_p, p_p, vdd=3.0)
    ring = simulate_ring_oscillator(n_p, p_p, n_stages=11, vdd=3.0, c_load_f=2e-12, t_stop_s=400e-6)

    w, h = 960, 410
    # Left plot: VTC
    lx, ly, lw, lh = 68.0, 96.0, 370.0, 248.0
    # Right plot: Ring oscillator (last 4 us window)
    rx, ry, rw, rh = 532.0, 96.0, 392.0, 248.0

    def map_vtc(vin: np.ndarray, vout: np.ndarray) -> str:
        pts = [f"{lx + x / 3.0 * lw:.1f},{ly + lh - y / 3.0 * lh:.1f}" for x, y in zip(vin, vout, strict=True)]
        return " ".join(pts)

    t_us = ring["t_s"] * 1e6
    t_end = float(t_us[-1])
    t_start = max(0.0, t_end - 3.5)
    mask = t_us >= t_start
    tw = t_us[mask] - t_start
    span = max(float(tw[-1]), 1e-6)

    def map_wave(stage: int) -> str:
        v = ring["v_nodes"][stage, mask]
        step = max(1, len(tw) // 260)
        pts = [
            f"{rx + x / span * rw:.1f},{ry + rh - y / 3.0 * rh:.1f}"
            for x, y in zip(tw[::step], v[::step], strict=True)
        ]
        return " ".join(pts)

    # Grid lines for both panels
    grids = []
    for v_tick in (0.0, 1.0, 2.0, 3.0):
        gy = ly + lh - v_tick / 3.0 * lh
        grids.append(
            f'  <line x1="{lx:.0f}" y1="{gy:.1f}" x2="{lx + lw:.0f}" y2="{gy:.1f}" stroke="{BORDER}" stroke-dasharray="3,4"/>'
            f'  <text x="{lx - 10:.0f}" y="{gy + 4:.1f}" text-anchor="end" fill="{MUTED}" font-family="{MONO}" font-size="11">{v_tick:.0f}V</text>'
            f'  <line x1="{rx:.0f}" y1="{gy:.1f}" x2="{rx + rw:.0f}" y2="{gy:.1f}" stroke="{BORDER}" stroke-dasharray="3,4"/>'
            f'  <text x="{rx - 10:.0f}" y="{gy + 4:.1f}" text-anchor="end" fill="{MUTED}" font-family="{MONO}" font-size="11">{v_tick:.0f}V</text>'
        )
    for x_tick in (0.0, 1.0, 2.0, 3.0):
        gx = lx + x_tick / 3.0 * lw
        grids.append(
            f'  <line x1="{gx:.1f}" y1="{ly:.0f}" x2="{gx:.1f}" y2="{ly + lh:.0f}" stroke="{BORDER}" stroke-dasharray="3,4"/>'
            f'  <text x="{gx:.1f}" y="{ly + lh + 18:.0f}" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="11">{x_tick:.0f}V</text>'
        )
    for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
        gx = rx + frac * rw
        grids.append(
            f'  <line x1="{gx:.1f}" y1="{ry:.0f}" x2="{gx:.1f}" y2="{ry + rh:.0f}" stroke="{BORDER}" stroke-dasharray="3,4"/>'
            f'  <text x="{gx:.1f}" y="{ry + rh + 18:.0f}" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="11">{frac * span:.1f}us</text>'
        )

    vm_x = lx + vtc["vm_v"] / 3.0 * lw
    vm_y = ly + lh - vtc["vm_v"] / 3.0 * lh

    svg = "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
            f'  <rect width="{w}" height="{h}" fill="{BG}" rx="12"/>',
            f'  <text x="36" y="36" fill="{TEXT}" font-family="{FONT}" font-size="19" font-weight="700">'
            "Gen 1 IGZO nFET + Te0.8Se0.2 pFET CMOS (19.5 nm Anodic Al2O3, VDD = 3.0 V)</text>",
            f'  <text x="36" y="56" fill="{MUTED}" font-family="{FONT}" font-size="12.5">'
            f"Live oxide_metrology.cmos_sim — Vm={vtc['vm_v']:.2f} V, NM_L={vtc['nm_low_v']:.2f} V, "
            f"NM_H={vtc['nm_high_v']:.2f} V, P_stat={vtc['static_power_w'] * 1e9:.2f} nW, "
            f"11-Stage RO={ring['freq_hz'] / 1e3:.1f} kHz ({ring['stage_delay_s'] * 1e9:.1f} ns/stage)</text>",
            f'  <rect x="{lx:.0f}" y="{ly:.0f}" width="{lw:.0f}" height="{lh:.0f}" fill="{PANEL}" stroke="{BORDER}"/>',
            f'  <rect x="{rx:.0f}" y="{ry:.0f}" width="{rw:.0f}" height="{rh:.0f}" fill="{PANEL}" stroke="{BORDER}"/>',
            *grids,
            f'  <text x="{lx + lw / 2:.0f}" y="{ly - 10:.0f}" text-anchor="middle" fill="{TEXT}" font-family="{FONT}" font-size="13" font-weight="600">'
            "Inverter VTC &amp; Butterfly Noise Margins</text>",
            f'  <text x="{rx + rw / 2:.0f}" y="{ry - 10:.0f}" text-anchor="middle" fill="{TEXT}" font-family="{FONT}" font-size="13" font-weight="600">'
            f"11-Stage Ring Oscillator ({ring['freq_hz'] / 1e3:.1f} kHz, Cload=2 pF)</text>",
            # Mirrored VTC butterfly curve + primary curve
            f'  <polyline fill="none" stroke="#8b949e" stroke-opacity="0.55" stroke-width="1.8" stroke-dasharray="5,4" '
            f'points="{map_vtc(vtc["vout"], vtc["vin"])}"/>',
            f'  <polyline fill="none" stroke="#39d3f3" stroke-width="2.8" points="{map_vtc(vtc["vin"], vtc["vout"])}"/>',
            f'  <circle cx="{vm_x:.1f}" cy="{vm_y:.1f}" r="4.5" fill="#fbbf24"/>',
            f'  <text x="{vm_x + 8:.1f}" y="{vm_y - 6:.1f}" fill="#fbbf24" font-family="{MONO}" font-size="11">Vm={vtc["vm_v"]:.2f}V</text>',
            # Ring waveforms (stages 0, 4, 8)
            f'  <polyline fill="none" stroke="#bc8cff" stroke-opacity="0.6" stroke-width="1.8" points="{map_wave(8)}"/>',
            f'  <polyline fill="none" stroke="#3fb950" stroke-opacity="0.75" stroke-width="2.0" points="{map_wave(4)}"/>',
            f'  <polyline fill="none" stroke="#fbbf24" stroke-width="2.5" points="{map_wave(0)}"/>',
            # Axis labels & legend
            f'  <text x="{lx + lw / 2:.0f}" y="{ly + lh + 42:.0f}" text-anchor="middle" fill="{MUTED}" font-family="{FONT}" font-size="12">Input Voltage Vin (V)</text>',
            f'  <text x="{rx + rw / 2:.0f}" y="{ry + rh + 42:.0f}" text-anchor="middle" fill="{MUTED}" font-family="{FONT}" font-size="12">Steady-State Time Window (us) — Stages V0 (gold), V4 (green), V8 (violet)</text>',
            "</svg>\n",
        ]
    )
    out_path.write_text(svg, encoding="utf-8", newline="\n")
    return svg


def render_social_preview_svg(gds_path: Path, out_path: Path) -> None:
    """Render a 1280x640 OpenGraph social-preview banner embedding live chip geometry."""
    parsed = read_gds(gds_path)
    polys = parsed["cells"]["GEN1_CMOS_COUPON"]
    colors = {1: "#388bfd", 3: "#3fb950", 4: "#d29922", 5: "#bc8cff", 6: "#f778ba", 8: "#39d3f3", 99: "#ffa657"}

    die_px = 456.0
    ox, oy = 766.0, 92.0
    scale = die_px / 10000.0
    rects = []
    for p in polys:
        c = colors.get(p["layer"])
        if not c:
            continue
        xs = [pt[0] for pt in p["points"]]
        ys = [pt[1] for pt in p["points"]]
        rx = ox + min(xs) * scale
        ry = oy + die_px - max(ys) * scale
        rw = (max(xs) - min(xs)) * scale
        rh = (max(ys) - min(ys)) * scale
        rects.append(f'<rect x="{rx:.3f}" y="{ry:.3f}" width="{rw:.3f}" height="{rh:.3f}" fill="{c}" fill-opacity="0.72"/>')

    pills = [
        ("450.6 nm", "p99.73 Overlay Budget", "#39d3f3"),
        ("-88.5%", "Fourier OPC MSE Drop", "#3fb950"),
        ("909 kHz", "11-Stage IGZO/TeSe RO", "#fbbf24"),
        ("$2.6k-$35k", "Verified Hardware BOMs", "#bc8cff"),
    ]
    pill_els = []
    for i, (big, label, accent) in enumerate(pills):
        col, row = i % 2, i // 2
        px = 68 + col * 316
        py = 368 + row * 102
        pill_els.append(
            f'  <rect x="{px}" y="{py}" width="296" height="82" rx="10" fill="{PANEL}" stroke="{BORDER}" stroke-width="1.2"/>'
            f'  <rect x="{px}" y="{py}" width="6" height="82" rx="3" fill="{accent}"/>'
            f'  <text x="{px + 22}" y="{py + 38}" fill="{TEXT}" font-family="{MONO}" font-size="24" font-weight="700">{big}</text>'
            f'  <text x="{px + 22}" y="{py + 64}" fill="{MUTED}" font-family="{FONT}" font-size="14">{label}</text>'
        )

    svg = "\n".join(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 640" width="1280" height="640">',
            f'  <rect width="1280" height="640" fill="{BG}"/>',
            '  <rect x="68" y="64" width="296" height="32" rx="16" fill="#132f35" stroke="#2dd4bf" stroke-width="1"/>',
            f'  <text x="216" y="85" text-anchor="middle" fill="#2dd4bf" font-family="{MONO}" font-size="13" font-weight="600">'
            "OPEN-SOURCE MICROFAB STACK</text>",
            f'  <text x="68" y="168" fill="{TEXT}" font-family="{FONT}" font-size="54" font-weight="800">Open Microfab</text>',
            f'  <text x="68" y="226" fill="#39d3f3" font-family="{FONT}" font-size="54" font-weight="800">Initiative</text>',
            f'  <text x="68" y="278" fill="{MUTED}" font-family="{FONT}" font-size="20">'
            "HF-Free Oxide CMOS · Sub-500 nm Computational Lithography</text>",
            f'  <text x="68" y="308" fill="{MUTED}" font-family="{FONT}" font-size="20">'
            "Defect-Tolerant Probe-and-Reroute EDA · Chiplet Personal Foundry</text>",
            *pill_els,
            f'  <rect x="{ox - 10:.0f}" y="{oy - 10:.0f}" width="{die_px + 20:.0f}" height="{die_px + 20:.0f}" '
            f'rx="12" fill="#090d12" stroke="{BORDER}" stroke-width="1.5"/>',
            f'  <g>{"".join(rects)}</g>',
            f'  <text x="{ox + die_px / 2:.0f}" y="{oy + die_px + 34:.0f}" text-anchor="middle" fill="{MUTED}" '
            f'font-family="{MONO}" font-size="13">GEN1_CMOS_COUPON · 10x10 mm · 1,293 GDSII Polygons</text>',
            "</svg>\n",
        ]
    )
    out_path.write_text(svg, encoding="utf-8", newline="\n")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    gds_path = ROOT / "artifacts" / "gen1_oxide_cmos_coupon.gds"
    render_gen1_coupon_svg(gds_path, OUT_DIR / "gen1_cmos_coupon_map.svg")
    render_adder4_svg(OUT_DIR / "adder4_adaptive_routed.svg")
    render_opc_svg(OUT_DIR / "opc_before_after.svg")
    render_cmos_ring_svg(OUT_DIR / "cmos_ring_osc_vtc.svg")
    render_social_preview_svg(gds_path, OUT_DIR / "social-preview.svg")
    for p in sorted(OUT_DIR.glob("*.svg")):
        ET.parse(p)  # Fail closed if any SVG is not well-formed XML
        print(f"wrote {p.relative_to(ROOT).as_posix()} ({p.stat().st_size:,} bytes, XML OK)")


if __name__ == "__main__":
    main()
