"""Semi-additive copper interposer: plating, microstrip signal integrity, BoW-lite pad ring."""

from __future__ import annotations

import math
from itertools import combinations
from typing import Any

FARADAY_C_MOL = 96485.33212
CU_MOLAR_MASS_KG_MOL = 63.546e-3
CU_DENSITY_KG_M3 = 8960.0
CU_VALENCE = 2

C0_M_S = 299_792_458.0
ETA0_OHM = 376.730313668
# A line is treated as lumped while its one-way delay is at most 1/6 of the edge time.
UNTERMINATED_EDGE_RATIO = 6.0

# Pad-to-die-edge keepout for the seal ring and dicing tolerance.
PAD_EDGE_CLEARANCE_UM = 60.0
DATA_PADS_PER_SUPPLY = 4


def _require_positive(**values: float) -> None:
    for label, value in values.items():
        if not (math.isfinite(value) and value > 0):
            raise ValueError(f"{label} must be positive and finite, got {value!r}")


def faraday_cu_plating(
    current_density_a_dm2: float = 2.0,
    target_thickness_um: float = 5.0,
    efficiency: float = 0.95,
    seed_cu_nm: float = 75.0,
    overetch_factor: float = 1.0,
    trace_width_um: float = 20.0,
) -> dict[str, float]:
    """Cu(II) plating rate from Faraday's law and line loss from the isotropic seed etch.

    ``overetch_factor`` is the extra etch as a fraction of the seed thickness (1.0 = 100 %
    overetch), so the etch removes ``seed * (1 + overetch_factor)`` from each sidewall and
    from the top of the trace. Dimensions clamp to zero when the trace is etched away.
    """
    _require_positive(
        current_density_a_dm2=current_density_a_dm2,
        target_thickness_um=target_thickness_um,
        efficiency=efficiency,
        trace_width_um=trace_width_um,
    )
    if efficiency > 1:
        raise ValueError(f"efficiency cannot exceed 1, got {efficiency!r}")
    for label, value in {"seed_cu_nm": seed_cu_nm, "overetch_factor": overetch_factor}.items():
        if not (math.isfinite(value) and value >= 0):
            raise ValueError(f"{label} must be non-negative and finite, got {value!r}")

    current_density_a_m2 = current_density_a_dm2 * 100.0
    rate_m_s = (
        efficiency * current_density_a_m2 * CU_MOLAR_MASS_KG_MOL / (CU_VALENCE * FARADAY_C_MOL * CU_DENSITY_KG_M3)
    )
    rate_um_min = rate_m_s * 1e6 * 60.0
    seed_um = seed_cu_nm * 1e-3
    etch_um = seed_um * (1.0 + overetch_factor)
    return {
        "rate_um_min": rate_um_min,
        "time_min": target_thickness_um / rate_um_min,
        "undercut_per_side_um": etch_um,
        "final_width_um": max(0.0, trace_width_um - 2.0 * etch_um),
        "final_thickness_um": max(0.0, target_thickness_um + seed_um - etch_um),
    }


def _hj_z0_air(u: float) -> float:
    """Hammerstad-Jensen impedance of a zero-thickness microstrip in air, ``u = w/h``."""
    f = 6.0 + (2.0 * math.pi - 6.0) * math.exp(-((30.666 / u) ** 0.7528))
    return ETA0_OHM / (2.0 * math.pi) * math.log(f / u + math.sqrt(1.0 + (2.0 / u) ** 2))


def _hj_er_eff(u: float, er: float) -> float:
    """Hammerstad-Jensen static effective permittivity of a zero-thickness microstrip."""
    a = (
        1.0
        + math.log((u**4 + (u / 52.0) ** 2) / (u**4 + 0.432)) / 49.0
        + math.log(1.0 + (u / 18.1) ** 3) / 18.7
    )
    b = 0.564 * ((er - 0.9) / (er + 3.0)) ** 0.053
    return (er + 1.0) / 2.0 + (er - 1.0) / 2.0 * (1.0 + 10.0 / u) ** (-a * b)


def microstrip_si_budget(
    width_um: float = 20.0,
    thickness_um: float = 5.0,
    dielectric_h_um: float = 10.0,
    er: float = 3.4,
    length_mm: float = 5.0,
    rho_ohm_m: float = 1.68e-8,
) -> dict[str, float]:
    """Quasi-static microstrip budget (Hammerstad & Jensen, IEEE MTT-S 1980).

    Finite conductor thickness enters through the homogeneous (``u1``) and mixed-dielectric
    (``ur``) effective widths. Resistance is DC only; ``rc_delay_ps`` is the distributed
    (Elmore) value ``0.5 * R * C`` of the line.
    """
    _require_positive(
        width_um=width_um,
        thickness_um=thickness_um,
        dielectric_h_um=dielectric_h_um,
        length_mm=length_mm,
        rho_ohm_m=rho_ohm_m,
    )
    if not (math.isfinite(er) and er >= 1):
        raise ValueError(f"er must be finite and at least 1, got {er!r}")

    u = width_um / dielectric_h_um
    t = thickness_um / dielectric_h_um
    du1 = t / math.pi * math.log(1.0 + 4.0 * math.e * math.tanh(math.sqrt(6.517 * u)) ** 2 / t)
    dur = 0.5 * (1.0 + 1.0 / math.cosh(math.sqrt(er - 1.0))) * du1
    z_air_u1 = _hj_z0_air(u + du1)
    z_air_ur = _hj_z0_air(u + dur)
    er_eff_ur = _hj_er_eff(u + dur, er)

    z0_ohm = z_air_ur / math.sqrt(er_eff_ur)
    er_eff = er_eff_ur * (z_air_u1 / z_air_ur) ** 2

    length_m = length_mm * 1e-3
    r_ohm_m = rho_ohm_m / (width_um * 1e-6 * thickness_um * 1e-6)
    delay_s_m = math.sqrt(er_eff) / C0_M_S
    c_f_m = delay_s_m / z0_ohm
    flight_time_ps = delay_s_m * length_m * 1e12
    return {
        "z0_ohm": z0_ohm,
        "er_eff": er_eff,
        "r_ohm_cm": r_ohm_m * 1e-2,
        "r_total_ohm": r_ohm_m * length_m,
        "c_pf_mm": c_f_m * 1e9,
        "flight_time_ps": flight_time_ps,
        "rc_delay_ps": 0.5 * r_ohm_m * c_f_m * length_m**2 * 1e12,
        "min_unterminated_tr_ps": UNTERMINATED_EDGE_RATIO * flight_time_ps,
    }


def _bow_lite_netlist(n_data: int) -> list[tuple[str, str]]:
    """Ordered ``(name, type)`` pads: ``n_data`` + 22 signals, interleaved with supplies."""
    supply_count = 0

    def supply() -> tuple[str, str]:
        nonlocal supply_count
        kind = "ground" if supply_count % 2 == 0 else "power"
        name = f"{'VSS' if kind == 'ground' else 'VDD'}{supply_count // 2}"
        supply_count += 1
        return name, kind

    ring: list[tuple[str, str]] = []
    for bit in range(n_data):
        if bit == n_data // 2:  # centre the forwarded clock to minimise data-to-clock skew
            ring += [("CLK_P", "clock"), ("CLK_N", "clock")]
        ring.append((f"D{bit}", "data"))
        if (bit + 1) % DATA_PADS_PER_SUPPLY == 0:
            ring.append(supply())

    groups = (
        [(name, "control") for name in ("RESET_N", "LINK_EN", "LINK_READY", "TX_DIR")],
        [(name, "jtag") for name in ("TCK", "TMS", "TDI", "TDO", "TRST_N")]
        + [(name, "bist") for name in ("BIST_EN", "BIST_DONE", "BIST_FAIL")],
        [(f"CRC{i}", "crc") for i in range(4)]
        + [("RETRY_REQ", "retry"), ("RETRY_ACK", "retry"), ("AUX0", "aux"), ("AUX1", "aux")],
    )
    for group in groups:
        ring += group
    # Close with at least one more VSS/VDD pair, keeping the two rails balanced.
    for _ in range(2 + supply_count % 2):
        ring.append(supply())
    return ring


def _pad_gap_um(a: dict[str, Any], b: dict[str, Any]) -> float:
    """Edge-to-edge separation of two axis-aligned square pads; <= 0 if they touch or overlap."""
    reach = (a["size_um"] + b["size_um"]) / 2.0
    dx = abs(a["x_um"] - b["x_um"]) - reach
    dy = abs(a["y_um"] - b["y_um"]) - reach
    if dx > 0 and dy > 0:
        return math.hypot(dx, dy)
    return max(dx, dy)


def generate_bow_lite_padring(
    die_w_um: float = 3000.0,
    die_h_um: float = 3000.0,
    pad_size_um: float = 70.0,
    pad_pitch_um: float = 180.0,
    n_data: int = 16,
) -> dict[str, Any]:
    """Single-row wire-bond pad ring for a BoW-lite link (38 signal I/Os at ``n_data=16``).

    Pads run counter-clockwise from the south-west corner in netlist order, centred on each
    side at ``pad_pitch_um``. Coordinates are pad centres with the origin at the lower-left
    die corner. ``total_ios`` counts signals only; ``total_pads`` adds the supply pads.
    Clearance and overlap are measured from the finished geometry. Raises ``ValueError`` if
    the perimeter cannot hold the ring at the requested pitch.
    """
    _require_positive(die_w_um=die_w_um, die_h_um=die_h_um, pad_size_um=pad_size_um, pad_pitch_um=pad_pitch_um)
    if n_data < 1:
        raise ValueError(f"n_data must be at least 1, got {n_data!r}")

    netlist = _bow_lite_netlist(n_data)
    inset = PAD_EDGE_CLEARANCE_UM + pad_size_um / 2.0
    min_dim = 2.0 * inset + pad_size_um
    if die_w_um < min_dim or die_h_um < min_dim:
        raise ValueError(
            f"die dimensions {die_w_um:g} x {die_h_um:g} um cannot accommodate pad ring "
            f"edge clearance (minimum {min_dim:g} um per side)"
        )
    lengths = {"south": die_w_um, "east": die_h_um, "north": die_w_um, "west": die_h_um}

    # Keep one pitch between each row end and the adjacent side's pad row.
    capacity = {}
    for side, length in lengths.items():
        span = length - 2.0 * (inset + pad_pitch_um)
        capacity[side] = math.floor(span / pad_pitch_um + 1e-9) + 1 if span >= 0 else 0
    if sum(capacity.values()) < len(netlist):
        raise ValueError(
            f"{len(netlist)} pads at {pad_pitch_um:g} um pitch do not fit a "
            f"{die_w_um:g} x {die_h_um:g} um die (capacity {sum(capacity.values())})"
        )

    # Fill sides evenly relative to their capacity.
    counts = dict.fromkeys(lengths, 0)
    for _ in netlist:
        side = min((s for s in counts if counts[s] < capacity[s]), key=lambda s: counts[s] / capacity[s])
        counts[side] += 1

    pads: list[dict[str, Any]] = []
    remaining = iter(netlist)
    for side, count in counts.items():
        for slot in range(count):
            name, kind = next(remaining)
            offset = (slot - (count - 1) / 2.0) * pad_pitch_um
            x, y = {
                "south": (die_w_um / 2.0 + offset, inset),
                "east": (die_w_um - inset, die_h_um / 2.0 + offset),
                "north": (die_w_um / 2.0 - offset, die_h_um - inset),
                "west": (inset, die_h_um / 2.0 - offset),
            }[side]
            pads.append({"name": name, "type": kind, "side": side, "x_um": x, "y_um": y, "size_um": pad_size_um})

    min_edge_clearance = min(
        min(p["x_um"], die_w_um - p["x_um"], p["y_um"], die_h_um - p["y_um"]) - p["size_um"] / 2.0 for p in pads
    )
    min_spacing = min(_pad_gap_um(a, b) for a, b in combinations(pads, 2))
    return {
        "pads": pads,
        "total_ios": sum(p["type"] not in ("power", "ground") for p in pads),
        "total_pads": len(pads),
        "min_edge_clearance_um": min_edge_clearance,
        "min_pad_spacing_um": min_spacing,
        "overlap_free": min_spacing > 0,
    }
