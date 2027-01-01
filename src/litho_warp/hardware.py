"""Hardware models for the sub-500 nm stepper upgrade kit.

Covers the optical-pickup (OPU) focus servo, the statistical overlay budget, the
bill of materials and the XY flexure stage geometry.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

# Closed-form lag of the flexure-guided Z actuator (about 500 Hz bandwidth).
_ACTUATOR_TAU_S = 0.3e-3
# Half of the 0.5 um worst-case depth of focus quoted for 0.45-0.65 NA objectives.
_FOCUS_TOLERANCE_NM = 250.0

_OVERLAY_LIMIT_NM = 500.0
_DEFAULT_SIGMAS_NM = {
    "moire": 15.0,
    "cam_dmd": 40.0,
    "stage": 55.0,
    "drift": 30.0,
    "distortion": 35.0,
    "process": 45.0,
    "raster": 40.0,
}

# 7075-T6 aluminium plate.
_YOUNGS_MODULUS_PA = 71.7e9
_YIELD_STRENGTH_PA = 503e6
_STRESS_SAFETY_FACTOR = 3.0


def _astigmatic_focus_reading_nm(defocus_nm: float, z_peak_nm: float) -> float:
    """Defocus reported by an astigmatic four-quadrant detector.

    For a Gaussian beam whose astigmatic foci sit at +-a with Rayleigh range
    z_R, the spot on the detector is an ellipse at 45 degrees to the quadrants.
    The normalised signal ((A+C)-(B+D))/sum equals (2/pi) asin(rho), with
    rho = 2 a z / (z^2 + a^2 + z_R^2). It peaks at z_peak = sqrt(a^2 + z_R^2);
    here a = z_R. The reading is scaled to unit slope at best focus.
    """
    rho = math.sqrt(2.0) * z_peak_nm * defocus_nm / (defocus_nm**2 + z_peak_nm**2)
    return z_peak_nm / math.sqrt(2.0) * math.asin(rho)


def simulate_opu_focus_loop(
    z_disturbance_nm: np.ndarray,
    dt_s: float = 1e-3,
    kp: float = 0.35,
    ki: float = 35.0,
    kd: float = 0.0002,
    s_curve_range_nm: float = 3000.0,
) -> dict[str, Any]:
    """Simulate the sampled Z-focus servo against a surface-height disturbance.

    Each control cycle the PID output is issued as an *incremental* move of the Z
    actuator, which then follows its setpoint with a first-order lag. ``kp`` is
    therefore the fraction of the measured error corrected per cycle, ``ki`` has
    units 1/s and ``kd`` units s. The error is measured through the nonlinear
    astigmatic S-curve, whose peak-to-peak width is ``s_curve_range_nm``.

    Coarse focus is assumed to be at zero height when the loop closes. If the
    error leaves the S-curve peaks the reading is no longer monotonic, so the
    servo opens and holds position for the rest of the run.

    ``locked`` is True when the error stayed within the S-curve throughout and
    within +-250 nm over the second half of the run. ``rms_error_nm`` covers the
    whole trace, including the initial transient. Sensor noise is not modelled.
    """
    disturbance = np.asarray(z_disturbance_nm, dtype=float)
    if disturbance.ndim != 1 or disturbance.size == 0 or not np.all(np.isfinite(disturbance)):
        raise ValueError("z_disturbance_nm must be a non-empty finite 1D array")
    if not (dt_s > 0 and s_curve_range_nm > 0):
        raise ValueError("dt_s and s_curve_range_nm must be positive")

    z_peak_nm = 0.5 * s_curve_range_nm
    follow = -math.expm1(-dt_s / _ACTUATOR_TAU_S)
    z_error = np.empty_like(disturbance)
    position = setpoint = integral = 0.0
    previous: float | None = None
    in_range = True

    for i, height in enumerate(disturbance.tolist()):
        error = height - position
        z_error[i] = error
        in_range = in_range and abs(error) <= z_peak_nm
        if in_range:
            reading = _astigmatic_focus_reading_nm(error, z_peak_nm)
            integral += reading * dt_s
            derivative = 0.0 if previous is None else (reading - previous) / dt_s
            previous = reading
            setpoint += kp * reading + ki * integral + kd * derivative
            position += follow * (setpoint - position)

    settled = z_error[z_error.size // 2 :]
    return {
        "z_error_nm": z_error,
        "rms_error_nm": float(np.sqrt(np.mean(z_error**2))),
        "locked": bool(in_range and np.abs(settled).max() <= _FOCUS_TOLERANCE_NM),
    }


def monte_carlo_overlay_budget(
    n_sites: int = 10000,
    seed: int = 42,
    systematic_reserve_nm: float = 100.0,
    **sigmas_nm: float,
) -> dict[str, Any]:
    """Monte Carlo radial overlay from independent Gaussian error sources.

    Keyword arguments override the default per-axis 1-sigma values (``moire``,
    ``cam_dmd``, ``stage``, ``drift``, ``distortion``, ``process``, ``raster``).
    The systematic reserve is added to every radial error, i.e. it is assumed to
    point in the worst direction. ``rss_1sigma_nm`` is the analytic per-axis RSS;
    ``p9973_radial_nm`` is the sampled 99.73rd percentile.
    """
    unknown = set(sigmas_nm) - set(_DEFAULT_SIGMAS_NM)
    if unknown:
        raise TypeError(f"unknown overlay components: {', '.join(sorted(unknown))}")
    sigmas = np.array(list({**_DEFAULT_SIGMAS_NM, **sigmas_nm}.values()), dtype=float)
    if not np.all(np.isfinite(sigmas)) or np.any(sigmas < 0):
        raise ValueError("overlay sigmas must be finite and non-negative")
    if not (math.isfinite(systematic_reserve_nm) and systematic_reserve_nm >= 0.0):
        raise ValueError("systematic_reserve_nm must be finite and non-negative")
    if n_sites < 1:
        raise ValueError("n_sites must be at least 1")

    rng = np.random.default_rng(seed)
    xy = np.zeros((n_sites, 2))
    for sigma in sigmas:
        xy += rng.normal(0.0, sigma, size=xy.shape)
    radial = np.hypot(xy[:, 0], xy[:, 1]) + systematic_reserve_nm
    p9973 = float(np.percentile(radial, 99.73))
    return {
        "rss_1sigma_nm": float(np.sqrt(np.sum(sigmas**2))),
        "p9973_radial_nm": p9973,
        "passed_sub500nm": bool(p9973 < _OVERLAY_LIMIT_NM),
    }


def generate_upgrade_kit_bom() -> list[dict[str, Any]]:
    """Incremental bill of materials for the $895 upgrade (Pillar 1, section 1.2)."""
    rows = [
        (
            "XY fine stage",
            "Monolithic compound flexure with 2 preloaded fine actuators (+-15 um)",
            175.0,
        ),
        (
            "Z focus loop",
            "Flexure objective mount with recovered DVD/BD astigmatic OPU sensor",
            65.0,
        ),
        (
            "Rigid reference",
            "Aluminium optical reference plate, steel supports, elastomer isolation feet",
            120.0,
        ),
        (
            "Coaxial alignment",
            "Non-exposing red LED, dichroic, filters and polarisation control",
            85.0,
        ),
        (
            "Calibration artifact",
            "Chrome-on-glass coordinate grid with reference gratings",
            150.0,
        ),
        (
            "Higher-NA objective",
            "Used 0.45 NA objective transmitting 405-410 nm (qualify at 0.25 NA first)",
            180.0,
        ),
        (
            "Electronics and enclosure",
            "Temperature sensors, draft shield, low-noise drivers, photodiode amp/ADC",
            120.0,
        ),
    ]
    return [{"subsystem": s, "item": i, "cost_usd": c} for s, i, c in rows]


_FLEXURE_SCAD_BODY = """
eps = 0.01;                          // overlap so joined solids stay manifold
mid_x = stage + 2*leaf_l + 2*ring_w; // intermediate (X) stage outer size
mid_y = stage + 2*gap + 2*ring_w;
frame_in_x = mid_x + 2*gap;
frame_in_y = mid_y + 2*leaf_l;
frame_x = frame_in_x + 2*frame_w;
frame_y = frame_in_y + 2*frame_w;

module ring(outer_x, outer_y, inner_x, inner_y) {
    difference() {
        cube([outer_x, outer_y, plate_h], center = true);
        cube([inner_x, inner_y, plate_h + 2], center = true);
    }
}

// Two leaves per side, running along X: compliant in Y only.
module leaf_set(body_x, body_y) {
    for (sx = [-1, 1], sy = [-1, 1])
        translate([sx*(body_x + leaf_l)/2, sy*(body_y - leaf_t)/2, 0])
            cube([leaf_l + 2*eps, leaf_t, plate_h], center = true);
}

module inner_stage() {
    difference() {
        cube([stage, stage, plate_h], center = true);
        cylinder(d = aperture_d, h = plate_h + 2, center = true);
    }
}

module actuator_bore(length) {
    rotate([0, 90, 0]) cylinder(d = bore_d, h = length);
}

module xy_flexure_mount() {
    union() {
        inner_stage();
        leaf_set(stage, stage);                    // Y motion of the inner stage
        difference() {
            ring(mid_x, mid_y, stage + 2*leaf_l, stage + 2*gap);
            // clearance for the Y actuator tip to reach the inner stage
            rotate([0, 0, 90]) actuator_bore(frame_y);
        }
        rotate([0, 0, 90]) leaf_set(mid_y, mid_x); // X motion of the intermediate stage
        difference() {
            ring(frame_x, frame_y, frame_in_x, frame_in_y);
            actuator_bore(frame_x);                // X actuator
            rotate([0, 0, 90]) actuator_bore(frame_y); // Y actuator
            for (sx = [-1, 1], sy = [-1, 1])
                translate([sx*(frame_x - frame_w)/2, sy*(frame_y - frame_w)/2, 0])
                    cylinder(d = mount_d, h = plate_h + 2, center = true);
        }
    }
}

xy_flexure_mount();
"""


def generate_flexure_mount_scad(travel_um: float = 15.0, plate_thickness_mm: float = 10.0) -> str:
    """Parametric OpenSCAD source for a monolithic nested XY flexure stage.

    Each axis is guided by four fixed-guided leaves, two on each side of the
    moving body, so the arcuate motion of opposite leaves cancels by symmetry.
    Leaf length is the larger of 20 mm and the length that keeps the peak bending
    stress ``3 E t d / L^2`` at full travel below one third of yield for 7075-T6.
    The resulting stress, stiffness and drive force are written to the header;
    they assume small deflections, i.e. travel well below the 0.6 mm leaf thickness.
    """
    if not (math.isfinite(travel_um) and travel_um > 0):
        raise ValueError("travel_um must be positive and finite")
    if not (math.isfinite(plate_thickness_mm) and plate_thickness_mm > 0):
        raise ValueError("plate_thickness_mm must be positive and finite")

    travel_m = travel_um * 1e-6
    leaf_t_mm = 0.6
    leaf_t_m = leaf_t_mm * 1e-3
    allowable_pa = _YIELD_STRENGTH_PA / _STRESS_SAFETY_FACTOR
    min_leaf_m = math.sqrt(3.0 * _YOUNGS_MODULUS_PA * leaf_t_m * travel_m / allowable_pa)
    leaf_l_mm = max(20.0, math.ceil(min_leaf_m * 1e3))
    leaf_l_m = leaf_l_mm * 1e-3

    stress_mpa = 3.0 * _YOUNGS_MODULUS_PA * leaf_t_m * travel_m / leaf_l_m**2 / 1e6
    # Four fixed-guided leaves, each 12 E I / L^3 = E b t^3 / L^3.
    stiffness_n_m = (
        4.0 * _YOUNGS_MODULUS_PA * plate_thickness_mm * 1e-3 * (leaf_t_m / leaf_l_m) ** 3
    )
    gap_mm = max(1.0, 4.0 * travel_um * 1e-3)
    bore_mm = min(6.0, 0.6 * plate_thickness_mm)

    header = f"""// Monolithic nested XY flexure stage, 7075-T6 aluminium. Units: mm.
// Travel +-{travel_um:g} um per axis; peak leaf stress {stress_mpa:.1f} MPa
// Stiffness {stiffness_n_m / 1e3:.1f} N/mm per axis; drive force {stiffness_n_m * travel_m:.2f} N
$fn = 64;
plate_h = {plate_thickness_mm:g};
leaf_t = {leaf_t_mm:g};
leaf_l = {leaf_l_mm:g};
gap = {gap_mm:g};
stage = 30;
aperture_d = 16;
ring_w = 10;
frame_w = 14;
bore_d = {bore_mm:g};
mount_d = 6.4;
"""
    return header + _FLEXURE_SCAD_BODY
