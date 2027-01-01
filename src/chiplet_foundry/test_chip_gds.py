"""Gen 1 HF-free oxide-CMOS test coupon, drawn flat as a binary GDSII stream.

Devices are bottom-gate, top-contact TFTs. Gate Al is anodized everywhere except under
``PAD_PROTECT``, so ``PASS_VIA`` reaches gates only on protected landing pads and reaches
source/drain metal directly. ``M2_ROUTE`` crosses gate Al on top of the polymer passivation.

Each row of devices hangs from a horizontal Al rib tied to the perimeter bus, one tether per
gate, which keeps every gate biased during anodization. ``laser_cut_sites_um`` lists where to
sever the tethers afterwards; until then all gates are shorted together.

``MOIRE_KERF`` is a drawing layer: merge it into the GATE exposure at mask preparation.
"""

from __future__ import annotations

import math
from collections import Counter
from pathlib import Path
from typing import Any

from chiplet_foundry.oxide_pdk import anodic_al2o3_spec
from litho_warp.gds_io import write_gds

CELL_NAME = "GEN1_CMOS_COUPON"
LAYER_MAP = {
    1: "GATE_AL",
    2: "PAD_PROTECT",
    3: "N_ACT_IGZO",
    4: "N_SD_TI_AU",
    5: "P_ACT_TESE",
    6: "P_SD_PD_AU",
    7: "PASS_VIA",
    8: "M2_ROUTE",
    99: "MOIRE_KERF",
}
GATE, PROTECT, N_ACT, N_SD, P_ACT, P_SD, VIA, M2, MOIRE = LAYER_MAP
CHANNEL_LAYERS = {"n": (N_ACT, N_SD), "p": (P_ACT, P_SD)}

ANODIZE_V = 15.0
MOIRE_PERIODS_UM = (8.0, 8.5)
TLM_SPACINGS_UM = (5.0, 10.0, 20.0, 40.0, 80.0)
TLM_WIDTH_UM = 100.0
MIM_SIDES_UM = (100.0, 200.0, 400.0)
FET_W_L_UM = ((100.0, 8.0), (100.0, 10.0), (100.0, 12.0), (100.0, 20.0), (50.0, 10.0), (200.0, 10.0))
LOGIC_L_UM = 10.0
LOGIC_W_UM = 80.0
RING_STAGES = 11

# Device rules (um)
GATE_LAP = 3.0  # gate overlap of each source/drain edge
ACTIVE_LAP = 12.0  # semiconductor under each contact
SD_LEN = 50.0
LANDING = 40.0  # unanodized gate landing pad
PROTECT_MARGIN = 5.0
VIA_SIZE = 20.0
VIA_MARGIN = 5.0  # enclosure of a via by M2 and by the metal below
STRAP = VIA_SIZE + 2 * VIA_MARGIN
WIRE = 20.0
PROBE = 100.0
NP_GAP = 80.0  # n-to-p separation in logic cells; holds the gate landing pad
CELL_PITCH = 130.0

# Floorplan (um). Block coordinates put the top edge of the row's rib at y = 0.
BUS_INSET = 50.0
BUS_W = 100.0
CLIP_PAD = 400.0
RIB_W = 30.0
TETHER_W = 10.0
CUT_Y = 30.0
BLOCK_GAP = 100.0
MIN_ROW_GAP = 50.0
MARK_ORIGIN = 250.0
MARK_SPAN = 272.0  # two 136 um synthetic periods
MARK_TRACK = 60.0
MARK_GAP = 30.0

Rect = tuple[int, float, float, float, float]


class _Block:
    """Rectangles ``(layer, x0, y0, x1, y1)`` plus the tether cut sites they need."""

    def __init__(self) -> None:
        self.rects: list[Rect] = []
        self.cuts: list[tuple[float, float]] = []

    def rect(self, layer: int, x0: float, y0: float, x1: float, y1: float) -> None:
        self.rects.append((layer, min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def square(self, layer: int, x: float, y: float, size: float) -> None:
        self.rect(layer, x - size / 2, y - size / 2, x + size / 2, y + size / 2)

    def hwire(self, x0: float, x1: float, y: float) -> None:
        self.rect(M2, x0, y - WIRE / 2, x1, y + WIRE / 2)

    def gate_contact(self, x: float, y: float) -> None:
        self.square(GATE, x, y, LANDING)
        self.square(PROTECT, x, y, LANDING + 2 * PROTECT_MARGIN)
        self.square(VIA, x, y, VIA_SIZE)
        self.square(M2, x, y, STRAP)

    def strap(self, x0: float, y0: float, x1: float, y1: float) -> None:
        """M2 plate over source/drain metal with a single enclosed via."""
        self.rect(M2, x0, y0, x1, y1)
        self.rect(VIA, x0 + VIA_MARGIN, y0 + VIA_MARGIN, x1 - VIA_MARGIN, y1 - VIA_MARGIN)

    def tether(self, x: float, y_top: float) -> None:
        self.rect(GATE, x - TETHER_W / 2, -RIB_W / 2, x + TETHER_W / 2, y_top)
        self.cuts.append((x, CUT_Y))

    def bbox(self) -> tuple[float, float, float, float]:
        _, x0, y0, x1, y1 = zip(*self.rects, strict=True)
        return min(x0), min(y0), max(x1), max(y1)

    def place(self, other: _Block, dx: float, dy: float) -> None:
        self.rects += [(la, x0 + dx, y0 + dy, x1 + dx, y1 + dy) for la, x0, y0, x1, y1 in other.rects]
        self.cuts += [(x + dx, y + dy) for x, y in other.cuts]


def _tft(
    b: _Block, polarity: str, x: float, y: float, w: float, length: float, contacts: str = "LR"
) -> tuple[float, float]:
    """Draw a TFT with channel centre ``x`` and lower channel edge ``y``; current flows along x.

    ``contacts`` selects which (left/right) electrodes get a via and M2 strap. Returns the
    lower-x edge of the left and right strap positions.
    """
    active, metal = CHANNEL_LAYERS[polarity]
    half = length / 2
    b.rect(GATE, x - half - GATE_LAP, y - 10, x + half + GATE_LAP, y + w + 10)
    b.rect(active, x - half - ACTIVE_LAP, y, x + half + ACTIVE_LAP, y + w)
    b.rect(metal, x - half - SD_LEN, y - 3, x - half, y + w + 3)
    b.rect(metal, x + half, y - 3, x + half + SD_LEN, y + w + 3)
    left, right = x - half - SD_LEN, x + half + SD_LEN - STRAP
    for side, x0 in (("L", left), ("R", right)):
        if side in contacts:
            b.strap(x0, y, x0 + STRAP, y + w)
    return left, right


def _discrete_fet(polarity: str, w: float, length: float) -> _Block:
    b = _Block()
    y = 100.0
    left, right = _tft(b, polarity, 0.0, y, w, length)
    yc = y + w / 2
    for strap_x, pad_x in ((left, left - 40 - PROBE / 2), (right + STRAP, right + STRAP + 40 + PROBE / 2)):
        b.hwire(strap_x, pad_x, yc)
        b.square(M2, pad_x, yc, PROBE)
    y_gate = y + w + 45
    b.rect(GATE, -length / 2 - GATE_LAP, y + w, length / 2 + GATE_LAP, y_gate)
    b.gate_contact(0.0, y_gate)
    b.rect(M2, -WIRE / 2, y_gate, WIRE / 2, y_gate + 50)
    b.square(M2, 0.0, y_gate + 40 + PROBE / 2, PROBE)
    b.tether(0.0, y)
    return b


def _mim(side: float) -> _Block:
    """Al / anodic Al2O3 / Ti-Au capacitor; the Ti-Au plate (``side`` squared) sets the area."""
    b = _Block()
    y = 100.0
    top = y + side + 20
    b.rect(GATE, 0, y, side + 20, top)
    b.rect(N_SD, 10, y + 10, side + 10, y + side + 10)
    b.rect(GATE, 0, top - 10, LANDING, top + 30)
    b.gate_contact(LANDING / 2, top + 30)
    y_pad = top + 110
    b.rect(M2, 10, top + 30, 30, y_pad)
    b.square(M2, LANDING - PROBE / 2, y_pad, PROBE)
    b.strap(side + 10 - STRAP, y + 10, side + 10, y + side + 10)
    b.rect(M2, side + 10 - STRAP, y + side, side + 10, y_pad)
    b.square(M2, side - 30 + PROBE / 2, y_pad, PROBE)
    b.tether(side / 2, y + 10)
    return b


def _tlm(polarity: str) -> _Block:
    """Gated TLM bar: contacts alternate to probe pads above and below the channel."""
    active, metal = CHANNEL_LAYERS[polarity]
    b = _Block()
    contact_len = 80.0
    y0, y1 = 250.0, 250.0 + TLM_WIDTH_UM
    x = 0.0
    for i, spacing in enumerate((*TLM_SPACINGS_UM, 0.0)):
        b.rect(metal, x, y0 - 3, x + contact_len, y1 + 3)
        b.strap(x + 5, y0, x + contact_len - 5, y1)
        y_edge, y_pad = (y1, y1 + 90) if i % 2 == 0 else (y0, y0 - 90)
        b.rect(M2, x + 5, y_edge, x + contact_len - 5, y_pad)
        b.square(M2, x + contact_len / 2, y_pad, PROBE)
        x += contact_len + spacing
    b.rect(active, 0, y0, x, y1)
    b.rect(GATE, -10, y0 - 10, x + 10, y1 + 10)
    yc = (y0 + y1) / 2
    b.rect(GATE, -60, yc - 10, 0, yc + 10)
    b.gate_contact(-60, yc)
    b.hwire(-180, -60, yc)
    b.square(M2, -180, yc, PROBE)
    b.tether(-60, yc)
    return b


def _inverter_core(b: _Block, x: float, y: float) -> tuple[float, float, float, float]:
    """Draw an inverter (sources left, drains right) without rails.

    Returns ``(source_x, drain_x, y_mid, y_top)``: strap edges, the gate/output wiring level
    and the top of the pFET. Source straps reach 60 um below ``y`` and above ``y_top``.
    """
    w = LOGIC_W_UM
    y_p = y + w + NP_GAP
    y_mid, y_top = y + w + NP_GAP / 2, y_p + w
    source, drain = _tft(b, "n", x, y, w, LOGIC_L_UM)
    _tft(b, "p", x, y_p, w, LOGIC_L_UM)
    half_gate = LOGIC_L_UM / 2 + GATE_LAP
    b.rect(GATE, x - half_gate, y + w, x + half_gate, y_p)
    b.gate_contact(x, y_mid)
    b.rect(M2, source, y - 60, source + STRAP, y + 10)
    b.rect(M2, source, y_top - 10, source + STRAP, y_top + 60)
    b.rect(M2, drain, y, drain + STRAP, y_top)
    b.tether(x, y)
    return source, drain, y_mid, y_top


def _inverter() -> _Block:
    b = _Block()
    y = 200.0
    source, drain, y_mid, y_top = _inverter_core(b, 0.0, y)
    for x_pad, x_cell in ((-180.0, 0.0), (180.0, drain)):  # IN, OUT
        b.hwire(x_pad, x_cell, y_mid)
        b.square(M2, x_pad, y_mid, PROBE)
    b.square(M2, 0.0, y_top + 50 + PROBE / 2, PROBE)  # VDD
    b.rect(M2, -180, y - 60, source + STRAP, y - 30)
    b.square(M2, -180, y - 30 - PROBE / 2, PROBE)  # GND
    return b


def _nand2() -> _Block:
    """Parallel pFETs over series nFETs; A lands between the rows, B below the nFETs."""
    b = _Block()
    length, w_p, w_n = LOGIC_L_UM, LOGIC_W_UM, 2 * LOGIC_W_UM
    x_b = length + 2 * SD_LEN - STRAP  # A-right and B-left electrodes share one strap position
    y_n = 300.0
    y_p = y_n + w_n + NP_GAP
    y_mid, y_top = y_n + w_n + NP_GAP / 2, y_p + w_p
    source, _ = _tft(b, "n", 0.0, y_n, w_n, length, contacts="L")
    _, drain_n = _tft(b, "n", x_b, y_n, w_n, length, contacts="R")
    _, out_p = _tft(b, "p", 0.0, y_p, w_p, length)
    _, source_pb = _tft(b, "p", x_b, y_p, w_p, length, contacts="R")
    half_gate = length / 2 + GATE_LAP
    for x in (0.0, x_b):
        b.rect(GATE, x - half_gate, y_n + w_n, x + half_gate, y_p)
        b.tether(x, y_n)

    b.gate_contact(0.0, y_mid)
    b.hwire(-180, 0, y_mid)
    b.square(M2, -180, y_mid, PROBE)  # A
    y_b = y_n - 45
    b.rect(GATE, x_b - half_gate, y_b, x_b + half_gate, y_n)
    b.gate_contact(x_b, y_b)
    b.hwire(x_b, x_b + 180, y_b)
    b.square(M2, x_b + 180, y_b, PROBE)  # B

    b.rect(M2, out_p, y_mid - WIRE / 2, out_p + STRAP, y_p + 10)
    b.rect(M2, drain_n, y_n + w_n - 10, drain_n + STRAP, y_mid + WIRE / 2)
    b.hwire(out_p, x_b + 180, y_mid)
    b.square(M2, x_b + 180, y_mid, PROBE)  # OUT

    for x in (source, source_pb):
        b.rect(M2, x, y_top - 10, x + STRAP, y_top + 60)
    b.rect(M2, source, y_top + 30, source_pb + STRAP, y_top + 60)
    b.square(M2, x_b / 2, y_top + 50 + PROBE / 2, PROBE)  # VDD
    b.rect(M2, source, y_n - 60, source + STRAP, y_n + 10)
    b.rect(M2, -180, y_n - 60, source + STRAP, y_n - 30)
    b.square(M2, -180, y_n - 30 - PROBE / 2, PROBE)  # GND
    return b


def _ring_oscillator(stages: int) -> _Block:
    """Ring with M2 feedback around its VDD rail, plus a separately powered output buffer."""
    b = _Block()
    y = 200.0
    cells = [_inverter_core(b, i * CELL_PITCH, y) for i in range(stages)]
    x_last = (stages - 1) * CELL_PITCH
    x_buf = x_last + CELL_PITCH + 40  # leaves room for the feedback riser
    buf_source, buf_drain, y_mid, y_top = _inverter_core(b, x_buf, y)
    gates = [*(i * CELL_PITCH for i in range(1, stages)), x_buf]
    for (_, drain, _, _), x_next in zip(cells, gates, strict=True):
        b.hwire(drain, x_next, y_mid)

    x_rise, x_fall, y_fb = x_last + 80, -100.0, y_top + 180
    b.rect(M2, x_rise, y_mid - WIRE / 2, x_rise + WIRE, y_fb + WIRE)
    b.rect(M2, x_fall, y_fb, x_rise + WIRE, y_fb + WIRE)
    b.rect(M2, x_fall, y_mid - WIRE / 2, x_fall + WIRE, y_fb + WIRE)
    b.hwire(x_fall, 0, y_mid)

    first_source, last_source = cells[0][0], cells[-1][0]
    b.rect(M2, first_source, y_top + 30, last_source + STRAP, y_top + 60)
    b.square(M2, x_last / 2, y_top + 50 + PROBE / 2, PROBE)  # VDD_RING
    b.square(M2, buf_source + PROBE / 2, y_top + 50 + PROBE / 2, PROBE)  # VDD_BUF
    b.hwire(buf_drain, x_buf + 180, y_mid)
    b.square(M2, x_buf + 180, y_mid, PROBE)  # OUT
    b.rect(M2, -180, y - 60, buf_source + STRAP, y - 30)
    b.square(M2, -180, y - 30 - PROBE / 2, PROBE)  # GND
    return b


def _moire_station() -> _Block:
    """Lower-left station: an X mark below a Y mark, each with one track per period.

    Every track has a line on the common mark centre, so averaging along the lines yields the
    two-tone profile, at zero phase, that ``litho_warp.moire`` expects.
    """
    b = _Block()
    half = MARK_SPAN / 2
    y_mark = 2 * MARK_TRACK + MARK_GAP
    for track, period in enumerate(MOIRE_PERIODS_UM):
        t0 = track * MARK_TRACK
        n = math.floor((half - period / 4) / period)
        for k in range(-n, n + 1):
            lo, hi = half + k * period - period / 4, half + k * period + period / 4
            b.rect(MOIRE, lo, t0, hi, t0 + MARK_TRACK)
            b.rect(MOIRE, t0, y_mark + lo, t0 + MARK_TRACK, y_mark + hi)
    return b


def _al_is_one_net(rects: list[Rect]) -> bool:
    """True if all gate Al is one connected region, i.e. every gate is on the anodization bus."""
    al = [r[1:] for r in rects if r[0] == GATE]
    unseen = set(range(1, len(al)))
    stack = [0]
    while stack:
        ax0, ay0, ax1, ay1 = al[stack.pop()]
        hit = [i for i in unseen if al[i][0] < ax1 and ax0 < al[i][2] and al[i][1] < ay1 and ay0 < al[i][3]]
        unseen.difference_update(hit)
        stack += hit
    return not unseen


def generate_gen1_test_coupon_gds(
    path: str | Path, die_w_um: float = 10000.0, die_h_um: float = 10000.0
) -> dict[str, Any]:
    """Write the 8-mask coupon to ``path`` and return its layer counts and structure inventory.

    The die spans ``(0, 0)`` to ``(die_w_um, die_h_um)``. Structures keep their size; rows are
    centred and spread over the die height. Raises ``ValueError`` if the die is too small.
    FET ``l_um`` is the drawn source/drain gap. Backside-UV self-alignment instead sets the
    channel length to the gate strip, ``gate_um``.
    """
    for label, value in {"die_w_um": die_w_um, "die_h_um": die_h_um}.items():
        if not (math.isfinite(value) and value > 0):
            raise ValueError(f"{label} must be positive and finite, got {value!r}")

    rows = [
        [*(_mim(side) for side in MIM_SIDES_UM), _inverter(), _nand2()],
        [_ring_oscillator(RING_STAGES)],
        [_discrete_fet("n", w, length) for w, length in FET_W_L_UM],
        [_discrete_fet("p", w, length) for w, length in FET_W_L_UM],
        [_tlm("n"), _tlm("p")],
    ]
    boxes = [[block.bbox() for block in row] for row in rows]
    widths = [sum(x1 - x0 for x0, _, x1, _ in row) + BLOCK_GAP * (len(row) - 1) for row in boxes]
    heights = [RIB_W + max(y1 for *_, y1 in row) for row in boxes]

    bus_inner = BUS_INSET + BUS_W
    y_margin = MARK_ORIGIN + 2 * MARK_TRACK + MARK_GAP + MARK_SPAN  # rows stay clear of the marks
    min_w = max(widths) + 2 * (bus_inner + BLOCK_GAP)
    min_h = sum(heights) + 2 * y_margin + MIN_ROW_GAP * (len(rows) + 1)
    if die_w_um < min_w or die_h_um < min_h:
        raise ValueError(f"die {die_w_um:g} x {die_h_um:g} um is below the {min_w:g} x {min_h:g} um minimum")

    chip = _Block()
    x_out, y_out = die_w_um - BUS_INSET, die_h_um - BUS_INSET
    chip.rect(GATE, BUS_INSET, BUS_INSET, x_out, bus_inner)
    chip.rect(GATE, BUS_INSET, y_out - BUS_W, x_out, y_out)
    chip.rect(GATE, BUS_INSET, BUS_INSET, bus_inner, y_out)
    chip.rect(GATE, x_out - BUS_W, BUS_INSET, x_out, y_out)
    # Bare-Al pad for the anode clip.
    x_clip, y_clip = die_w_um / 2, BUS_INSET + CLIP_PAD / 2
    chip.square(GATE, x_clip, y_clip, CLIP_PAD)
    chip.square(PROTECT, x_clip, y_clip, CLIP_PAD + 2 * PROTECT_MARGIN)

    row_gap = (die_h_um - 2 * y_margin - sum(heights)) / (len(rows) + 1)
    y = y_margin
    for row, row_boxes, width, height in zip(rows, boxes, widths, heights, strict=True):
        y += row_gap
        chip.rect(GATE, BUS_INSET, y, x_out, y + RIB_W)
        x = (die_w_um - width) / 2
        for block, (x0, _, x1, _) in zip(row, row_boxes, strict=True):
            chip.place(block, x - x0, y + RIB_W)
            x += x1 - x0 + BLOCK_GAP
        y += height

    station = _moire_station()
    corners = [(mx, my) for mx in (False, True) for my in (False, True)]
    for mirror_x, mirror_y in corners:
        for layer, x0, y0, x1, y1 in station.rects:
            xs, ys = (MARK_ORIGIN + x0, MARK_ORIGIN + x1), (MARK_ORIGIN + y0, MARK_ORIGIN + y1)
            if mirror_x:
                xs = (die_w_um - xs[0], die_w_um - xs[1])
            if mirror_y:
                ys = (die_h_um - ys[0], die_h_um - ys[1])
            chip.rect(layer, xs[0], ys[0], xs[1], ys[1])

    polygons = [
        {"layer": layer, "datatype": 0, "points": [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]}
        for layer, x0, y0, x1, y1 in chip.rects
    ]
    out = write_gds(path, {CELL_NAME: polygons})

    cox_uf_cm2 = anodic_al2o3_spec(ANODIZE_V)["cox_uf_cm2"]
    fets = [{"w_um": w, "l_um": length, "gate_um": length + 2 * GATE_LAP} for w, length in FET_W_L_UM]
    return {
        "path": str(out),
        "cell": CELL_NAME,
        "die_um": (die_w_um, die_h_um),
        "layer_map": dict(LAYER_MAP),
        "layer_counts": dict(sorted(Counter(r[0] for r in chip.rects).items())),
        "polygon_count": len(polygons),
        "moire_stations": len(corners),
        "moire_periods_um": MOIRE_PERIODS_UM,
        "has_anodization_bus": _al_is_one_net(chip.rects),
        "laser_cut_sites_um": chip.cuts,
        # 1 uF/cm^2 = 0.01 pF/um^2
        "mim_capacitors": [{"area_um2": s * s, "c_nominal_pf": cox_uf_cm2 * 0.01 * s * s} for s in MIM_SIDES_UM],
        "tlm_ladders": {p: {"w_um": TLM_WIDTH_UM, "spacings_um": TLM_SPACINGS_UM} for p in CHANNEL_LAYERS},
        "nfet_array": fets,
        "pfet_array": [dict(fet) for fet in fets],
        "logic_cells": ["INV", "NAND2"],
        "ring_osc_stages": RING_STAGES,
    }
