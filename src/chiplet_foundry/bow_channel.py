"""BoW-lite link models: frequency-domain channel eye and CRC-16 protected retry."""

from __future__ import annotations

import binascii
import math
from typing import Any

import numpy as np

from chiplet_foundry.sap_interposer import microstrip_si_budget

MU0_H_M = 4e-7 * math.pi
BOND_INDUCTANCE_NH = {"wire_bond": 2.0, "flip_chip": 0.075, "adaptive_rdl": 0.02}

SAMPLES_PER_UI = 64
TAN_DELTA_REF_HZ = 1e9
CRC_BYTES = 2


def _prbs7(n_bits: int, seed: int) -> np.ndarray:
    """PRBS-7 (x^7 + x^6 + 1) bits; ``seed`` selects the starting LFSR state."""
    state = seed % 127 + 1
    bits = np.empty(n_bits, dtype=np.uint8)
    for i in range(n_bits):
        bits[i] = state >> 6
        state = ((state << 1) & 0x7F) | ((state >> 6) ^ (state >> 5) & 1)
    return bits


def _channel_transfer(
    f_hz: np.ndarray,
    line: dict[str, float],
    length_m: float,
    width_m: float,
    er: float,
    tan_delta: float,
    bond_h: float,
    r_source_ohm: float,
    c_rx_f: float,
    rho_ohm_m: float,
) -> np.ndarray:
    """``V_rx / V_source`` for driver R - bond L - RLGC line - bond L - receiver C."""
    jw = 2j * np.pi * f_hz
    delay_s_m = line["flight_time_ps"] * 1e-12 / length_m
    l_h_m, c_f_m = line["z0_ohm"] * delay_s_m, delay_s_m / line["z0_ohm"]

    # Causal skin effect: R_dc at low frequency, (1 + j) * R_s / w at high frequency.
    r_dc = line["r_total_ohm"] / length_m
    r_skin = np.sqrt(np.pi * f_hz * MU0_H_M * rho_ohm_m) / width_m
    z = np.sqrt(r_dc**2 + 2j * r_skin**2) + jw * l_h_m

    # Causal constant-loss-tangent shunt admittance, scaled by the field fraction in the dielectric.
    er_eff = line["er_eff"]
    fill = er * (er_eff - 1) / (er_eff * (er - 1)) if er > 1 else 0.0
    slope = 2 / np.pi * math.atan(fill * tan_delta)
    y = np.zeros_like(jw)
    y[1:] = jw[1:] * c_f_m * (jw[1:] / (2 * np.pi * TAN_DELTA_REF_HZ)) ** -slope

    gl = np.sqrt(z * y) * length_m
    # Ensure Re(gl) >= 0 so exp(-gl) and exp(-2*gl) never overflow even for extreme loss.
    gl = np.where(gl.real < 0, -gl, gl)
    z_near, z_far = r_source_ohm + jw * bond_h, jw * bond_h

    # Handle gl == 0 (DC / lossless zero-y) without 0/0, and scale nonzero gl by exp(-gl).
    h = np.empty_like(jw, dtype=np.complex128)
    zero = gl == 0
    if np.any(zero):
        a0 = 1.0
        b0 = z[zero] * length_m + z_near[zero] + z_far[zero]
        h[zero] = 1.0 / (a0 + b0 * jw[zero] * c_rx_f)
    nz = ~zero
    if np.any(nz):
        gl_nz = gl[nz]
        e1 = np.exp(-gl_nz)
        e2 = e1 * e1
        c_s = 0.5 * (1.0 + e2)  # cosh(gl) * exp(-gl)
        s_s = 0.5 * (1.0 - e2)  # sinh(gl) * exp(-gl)
        zc = np.sqrt(z[nz] / y[nz])
        a_s = c_s
        b_s = zc * s_s
        c_line_s = s_s / zc
        a_tot_s = a_s + z_near[nz] * c_line_s
        b_tot_s = b_s + z_near[nz] * a_s + a_tot_s * z_far[nz]
        h[nz] = e1 / (a_tot_s + b_tot_s * jw[nz] * c_rx_f)
    return h


def _measure_eye(v_rx: np.ndarray, v_tx: np.ndarray, bits: np.ndarray) -> tuple[float, float]:
    """Worst-case vertical opening (V) at the best phase and the open width (UI)."""
    if not np.all(np.isfinite(v_rx)):
        return 0.0, 0.0
    n = v_rx.size
    xcorr = np.fft.irfft(np.fft.rfft(v_rx - v_rx.mean()) * np.conj(np.fft.rfft(v_tx - v_tx.mean())), n)
    # A window of 2 UI centred on the delayed bit centre contains the whole eye.
    phases = int(np.argmax(xcorr)) + np.arange(-SAMPLES_PER_UI // 2, 3 * SAMPLES_PER_UI // 2)
    samples = v_rx[(phases[:, None] + SAMPLES_PER_UI * np.arange(bits.size)) % n]
    ones = bits == 1
    opening = samples[:, ones].min(axis=1) - samples[:, ~ones].max(axis=1)

    best = int(np.argmax(opening))
    if not math.isfinite(float(opening[best])) or opening[best] <= 0:
        return 0.0, 0.0
    closed = np.flatnonzero(opening <= 0)
    lo = closed[closed < best].max(initial=-1)
    hi = closed[closed > best].min(initial=opening.size)
    # Interpolate each zero crossing between its closed and open neighbours.
    left = lo - opening[lo] / (opening[lo + 1] - opening[lo]) if lo >= 0 else 0.0
    right = hi - opening[hi] / (opening[hi - 1] - opening[hi]) * -1 if hi < opening.size else opening.size - 1.0
    return float(opening[best]), float(min(1.0, (right - left) / SAMPLES_PER_UI))


def simulate_bow_channel_eye(
    bit_rate_gbps: float = 2.0,
    length_mm: float = 10.0,
    width_um: float = 20.0,
    thickness_um: float = 5.0,
    dielectric_h_um: float = 10.0,
    er: float = 3.4,
    bond_inductance_nh: float = 0.075,
    v_swing_v: float = 0.75,
    n_bits: int = 127,
    seed: int = 7,
    tan_delta: float = 0.01,
    c_rx_pf: float = 2.0,
    r_source_ohm: float = 50.0,
    edge_ui: float = 0.2,
    rho_ohm_m: float = 1.68e-8,
) -> dict[str, Any]:
    """Eye of a source-terminated NRZ link over an interposer microstrip.

    ``bond_inductance_nh`` sits at both ends of the line and the receiver is purely capacitive.
    The PRBS pattern repeats, so the FFT solution is its periodic steady state. The eye covers
    intersymbol interference only: no crosstalk, supply noise or jitter. Closed eyes report zero
    height and width. ``insertion_loss_db_nyquist`` is ``20 log10 |V_rx / V_source|`` and is
    negative for loss. ``bond_comparison`` repeats the run for each bond type.
    """
    positive = {
        "bit_rate_gbps": bit_rate_gbps,
        "v_swing_v": v_swing_v,
        "r_source_ohm": r_source_ohm,
    }
    for label, value in positive.items():
        if not (math.isfinite(value) and value > 0):
            raise ValueError(f"{label} must be positive and finite, got {value!r}")
    for label, value in {
        "bond_inductance_nh": bond_inductance_nh,
        "tan_delta": tan_delta,
        "c_rx_pf": c_rx_pf,
    }.items():
        if not (math.isfinite(value) and value >= 0):
            raise ValueError(f"{label} must be non-negative and finite, got {value!r}")
    if not 0 <= edge_ui <= 1:
        raise ValueError(f"edge_ui must be between 0 and 1, got {edge_ui!r}")
    if n_bits < 16:
        raise ValueError(f"n_bits must be at least 16, got {n_bits!r}")

    line = microstrip_si_budget(width_um, thickness_um, dielectric_h_um, er, length_mm, rho_ohm_m)
    ui_s = 1e-9 / bit_rate_gbps
    bits = _prbs7(n_bits, seed)
    nrz = np.repeat(bits * v_swing_v, SAMPLES_PER_UI)
    f_hz = np.fft.rfftfreq(nrz.size, ui_s / SAMPLES_PER_UI)
    # sinc() turns each ideal step into a linear ramp lasting edge_ui.
    tx_spectrum = np.fft.rfft(nrz) * np.sinc(f_hz * edge_ui * ui_s)
    v_tx = np.fft.irfft(tx_spectrum, nrz.size)

    def run(bond_nh: float) -> dict[str, Any]:
        def transfer(f: np.ndarray) -> np.ndarray:
            return _channel_transfer(
                f,
                line,
                length_mm * 1e-3,
                width_um * 1e-6,
                er,
                tan_delta,
                bond_nh * 1e-9,
                r_source_ohm,
                c_rx_pf * 1e-12,
                rho_ohm_m,
            )

        v_rx = np.fft.irfft(tx_spectrum * transfer(f_hz), nrz.size)
        height_v, width_ui = _measure_eye(v_rx, v_tx, bits)
        h_nyquist = transfer(np.array([0.0, 0.5 / ui_s]))[1]
        il_db = float(20 * np.log10(max(abs(h_nyquist), 1e-15)))
        return {
            "bond_inductance_nh": bond_nh,
            "eye_height_mv": height_v * 1e3,
            "eye_width_ui": width_ui,
            "eye_open": height_v > 0,
            "insertion_loss_db_nyquist": il_db,
        }

    return {
        **run(bond_inductance_nh),
        "z0_ohm": line["z0_ohm"],
        "flight_time_ps": line["flight_time_ps"],
        "bond_comparison": {name: run(bond_nh) for name, bond_nh in BOND_INDUCTANCE_NH.items()},
    }


def crc16_ccitt(data: bytes) -> int:
    """CRC-16/CCITT-FALSE: polynomial 0x1021, initial value 0xFFFF, no reflection or final XOR."""
    return binascii.crc_hqx(data, 0xFFFF)


def simulate_bow_link_retry(
    n_frames: int = 500,
    frame_bytes: int = 64,
    ber: float = 1e-5,
    seed: int = 0,
    max_retries: int = 16,
) -> dict[str, Any]:
    """Send random frames with a CRC-16 trailer over a binary symmetric channel with ARQ.

    ``frame_bytes`` is payload only. A CRC mismatch triggers a resend, up to ``max_retries`` per
    frame. Retry requests use the dedicated sideband pads and are assumed error-free and free of
    turnaround time. ``uncorrected_errors`` counts frames that were dropped or were accepted with
    a corrupted payload. ``goodput_efficiency`` is correct payload bits per bit sent.
    """
    if n_frames < 1 or frame_bytes < 1 or max_retries < 0:
        raise ValueError("n_frames and frame_bytes must be at least 1 and max_retries non-negative")
    if not 0 <= ber <= 1:
        raise ValueError(f"ber must be between 0 and 1, got {ber!r}")

    rng = np.random.default_rng(seed)
    wire_bytes = frame_bytes + CRC_BYTES
    transmissions = crc_detected = undetected = dropped = 0
    for _ in range(n_frames):
        payload = rng.bytes(frame_bytes)
        sent = np.frombuffer(payload + crc16_ccitt(payload).to_bytes(CRC_BYTES, "big"), dtype=np.uint8)
        for _attempt in range(max_retries + 1):
            transmissions += 1
            received = (sent ^ np.packbits(rng.random(8 * wire_bytes) < ber)).tobytes()
            body, trailer = received[:frame_bytes], received[frame_bytes:]
            if crc16_ccitt(body) == int.from_bytes(trailer, "big"):
                undetected += body != payload
                break
            crc_detected += 1
        else:
            dropped += 1

    uncorrected = undetected + dropped
    return {
        "n_frames": n_frames,
        "transmissions": transmissions,
        "retransmissions": transmissions - n_frames,
        "crc_detected_errors": crc_detected,
        "undetected_errors": undetected,
        "dropped_frames": dropped,
        "uncorrected_errors": uncorrected,
        "goodput_efficiency": (n_frames - uncorrected) * frame_bytes / (transmissions * wire_bytes),
    }
