"""Long-channel field-effect extraction from oxide TFT transfer sweeps."""

import re

import numpy as np
from scipy.constants import Boltzmann, elementary_charge


def _vectors(*values):
    arrays = [np.asarray(value, dtype=float) for value in values]
    if any(
        a.ndim != 1 or a.shape != arrays[0].shape or not np.all(np.isfinite(a))
        for a in arrays
    ):
        raise ValueError("Expected equal-length, finite measurement vectors")
    return arrays


def _line(x, y):
    if len(x) < 2 or np.ptp(x) == 0:
        raise ValueError("Insufficient distinct samples for regression")
    dx = x - x.mean()
    slope = dx @ (y - y.mean()) / (dx @ dx)
    return slope, y.mean() - slope * x.mean()


def _subthreshold_swing(gate, current, threshold):
    # Fit the exponential region below threshold, excluding the leakage
    # floor and the knee by trimming the measured log-current span.
    mask = (gate < threshold) & (current > 0)
    sub_gate = gate[mask]
    log_i = np.log10(current[mask])
    if log_i.size < 3:
        raise ValueError("Subthreshold region is unresolved")
    # A near-zero noise excursion is not a useful measure of off current.
    # Estimate the floor from the lowest fifth of gate voltages and keep
    # the fit above both that noise band and the bottom quarter of the span.
    off = log_i[sub_gate <= np.quantile(sub_gate, 0.2)]
    floor = np.median(off)
    span = log_i.max() - floor
    low = floor + max(np.log10(5), 0.25 * span)
    high = floor + 0.9 * span
    window = (log_i >= low) & (log_i <= high)
    slope, _ = _line(sub_gate[window], log_i[window])
    if slope <= 0:
        raise ValueError("No increasing subthreshold branch")
    return 1 / slope


def extract_tft_parameters(
    vg, id_lin, id_sat, vds_lin, vds_sat, w_um, l_um, cox_f_cm2, temp_k=300.0
) -> dict[str, float]:
    """Extract long-channel parameters from matched sweeps (V, A, um, F/cm²).

    Use negative drain biases and signed gate voltages for p-channel devices.
    The apparent trap density attributes all excess swing to interface traps,
    neglecting depletion capacitance. Geometry and Cox accompany the results
    for conversion to a SPICE model.
    """
    gate, linear, saturated = _vectors(vg, id_lin, id_sat)
    if not np.isfinite([vds_lin, vds_sat, w_um, l_um, cox_f_cm2, temp_k]).all():
        raise ValueError("Device parameters must be finite")
    if min(w_um, l_um, cox_f_cm2, temp_k) <= 0 or vds_lin * vds_sat <= 0:
        raise ValueError(
            "Need positive geometry, Cox, Kelvin temperature and like-signed biases"
        )
    sign = np.sign(vds_lin)
    gate = sign * gate
    linear, saturated = np.abs(linear), np.abs(saturated)
    if not gate.size or linear.max() == 0 or saturated.max() == 0:
        raise ValueError("No measurable transfer curve")

    # Id = mu*Cox*(W/L)*Vds*(Vgs - Vth - Vds/2). The high-current
    # branch provides a first threshold estimate to select bias regimes.
    scale = cox_f_cm2 * w_um / l_um
    drain = abs(vds_lin)
    on = linear >= 0.2 * linear.max()
    gm, intercept = _line(gate[on], linear[on])
    if gm <= 0:
        raise ValueError("No increasing linear branch")
    threshold = -intercept / gm - drain / 2
    overdrive = gate - threshold

    # Only fit sqrt(Id) in pinch-off, where Vds >= Vgs - Vth.
    limit = min(abs(vds_sat), overdrive.max())
    pinch_off = (overdrive >= 0.2 * limit) & (overdrive <= limit)
    slope, offset = _line(gate[pinch_off], np.sqrt(saturated[pinch_off]))
    if slope <= 0:
        raise ValueError("No increasing saturation branch")
    vth = -offset / slope
    triode = on & (gate - vth >= drain)
    gm, _ = _line(gate[triode], linear[triode])
    if gm <= 0:
        raise ValueError("No increasing triode branch")

    swing = _subthreshold_swing(gate, linear, vth)
    ideal = np.log(10) * Boltzmann * temp_k / elementary_charge
    dit = cox_f_cm2 / elementary_charge * max(0, swing / ideal - 1)
    off_region = saturated[gate <= np.quantile(gate, 0.15)]
    off = float(np.median(off_region)) if off_region.size else float(saturated.min())
    return {
        "mu_lin_cm2_vs": float(gm / (scale * drain)),
        "mu_sat_cm2_vs": float(2 * slope**2 / scale),
        "vth_v": float(sign * vth),
        "ss_mv_dec": float(1000 * swing),
        "on_off_ratio": float(saturated.max() / off) if off else np.inf,
        "dit_cm2_ev": float(dit),
        "w_um": float(w_um),
        "l_um": float(l_um),
        "cox_f_cm2": float(cox_f_cm2),
    }


def extract_tlm_contact_resistance(
    lengths_um, total_resistances_ohm, width_um
) -> dict[str, float]:
    """Fit Rtotal = Rsh * L/W + 2*Rc/W, reporting single-contact Rc in Ω mm."""
    lengths, resistance = _vectors(lengths_um, total_resistances_ohm)
    if (
        not np.isfinite(width_um)
        or width_um <= 0
        or np.any(lengths < 0)
        or np.any(resistance < 0)
    ):
        raise ValueError("Invalid TLM geometry or resistance")
    squares = lengths / width_um
    sheet, intercept = _line(squares, resistance)
    if abs(intercept) <= 8 * np.spacing(resistance.max()):
        intercept = 0.0
    residual = resistance - (sheet * squares + intercept)
    total = np.sum((resistance - resistance.mean()) ** 2)
    return {
        "rc_ohm_mm": float(intercept * width_um / 2000),
        "rsh_ohm_sq": float(sheet),
        "r2": float(1 - residual @ residual / total) if total else 1.0,
    }


def generate_ngspice_model(params, model_name="IGZO_GEN1", polarity="n") -> str:
    """Generate a fixed-geometry, three-terminal level-1 model (D G S).

    Use low-field mobility for KP = mu*Cox (A/V²), with a source-tied
    body and optional width-normalized TLM contact resistance at each end.
    Vth is signed as in the extracted sweep.
    """
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", model_name):
        raise ValueError("Invalid SPICE model name")
    polarity = polarity.lower()
    if polarity not in ("n", "p"):
        raise ValueError("Polarity must be n or p")
    width, length = params["w_um"], params["l_um"]
    mobility, cox = params["mu_lin_cm2_vs"], params["cox_f_cm2"]
    vth = params["vth_v"]
    rc = params.get("rc_ohm_mm", 0.0)
    if not np.isfinite([width, length, mobility, cox, vth, rc]).all():
        raise ValueError("Model parameters must be finite")
    if min(width, length, mobility, cox) <= 0 or rc < 0:
        raise ValueError(
            "Invalid geometry, mobility, capacitance or contact resistance"
        )
    mos = f"{model_name}_MOS"
    lines = [
        f".subckt {model_name} D G S",
        f".model {mos} {polarity.upper()}MOS (LEVEL=1 VTO={vth:.12g} KP={mobility * cox:.12g})",
    ]
    drain, source = "D", "S"
    if rc:
        contact = rc * 1000 / width
        lines.extend([f"RD D DI {contact:.12g}", f"RS S SI {contact:.12g}"])
        drain, source = "DI", "SI"
    lines.append(
        f"M1 {drain} G {source} {source} {mos} W={width * 1e-6:.12g} L={length * 1e-6:.12g}"
    )
    lines.append(f".ends {model_name}")
    return "\n".join(lines) + "\n"
