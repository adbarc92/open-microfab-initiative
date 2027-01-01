"""Laminar copper microchannel cold plate: thermal-hydraulic solver and parametric CAD."""

from __future__ import annotations

import math

# Liquid water at 20 C, 1 atm.
WATER_DENSITY_KG_M3 = 998.2
WATER_VISCOSITY_PA_S = 1.002e-3
WATER_CP_J_KG_K = 4182.0
WATER_K_W_MK = 0.598
COPPER_K_W_MK = 390.0

LAMINAR_RE_LIMIT = 2300.0
# Allowance for heat spreading and flow maldistribution relative to the ideal 1-D stack.
PRACTICAL_FACTOR_LOW = 1.5
PRACTICAL_FACTOR_HIGH = 2.2


def _require_positive(**values: float) -> None:
    for label, value in values.items():
        if not (math.isfinite(value) and value > 0):
            raise ValueError(f"{label} must be positive and finite, got {value!r}")


def _require_count(**values: int) -> None:
    for label, value in values.items():
        if value != int(value) or value < 1:
            raise ValueError(f"{label} must be a positive integer, got {value!r}")


def _require_channels_fit(die_side_mm: float, n_channels: int, ch_width_um: float, fin_width_um: float) -> None:
    array_mm = (n_channels * ch_width_um + (n_channels - 1) * fin_width_um) * 1e-3
    if array_mm > die_side_mm * (1.0 + 1e-9):
        raise ValueError(f"channel array is {array_mm:g} mm wide but the die side is {die_side_mm:g} mm")


def _shah_london_f_re(aspect: float) -> float:
    """Fanning ``f*Re`` for fully developed laminar flow; ``aspect`` = short/long side."""
    return 24.0 * (
        1.0 - 1.3553 * aspect + 1.9467 * aspect**2 - 1.7012 * aspect**3 + 0.9564 * aspect**4 - 0.2537 * aspect**5
    )


def _shah_london_nu_h1(aspect: float) -> float:
    """Fully developed laminar Nusselt number with all four walls at the H1 condition."""
    return 8.235 * (
        1.0 - 2.0421 * aspect + 3.0853 * aspect**2 - 2.4765 * aspect**3 + 1.0578 * aspect**4 - 0.1861 * aspect**5
    )


def solve_microchannel_cooler(
    n_dies: int = 4,
    power_per_die_w: float = 50.0,
    die_side_mm: float = 10.0,
    n_channels_per_die: int = 24,
    ch_width_um: float = 200.0,
    ch_depth_um: float = 1000.0,
    fin_width_um: float = 200.0,
    base_thickness_mm: float = 0.5,
    flow_ml_min_per_die: float = 300.0,
    tim_um: float = 30.0,
    tim_k: float = 5.0,
    nusselt: float | None = 5.0,
) -> dict[str, float]:
    """Solve identical, parallel-fed microchannel zones, one per square die.

    The per-die resistance is the series stack TIM + copper base + finned convection +
    mean coolant warming, referenced to the coolant inlet. Fins have an adiabatic tip
    because the resin lid carries no heat. The default ``nusselt`` of 5 is derated for
    that unheated lid; pass ``None`` for the Shah-London four-wall H1 value instead.

    ``core_dp_kpa`` is fully developed channel friction only, excluding entrance, manifold
    and loop losses. Raises ``ValueError`` outside the laminar regime the model covers.
    """
    _require_count(n_dies=n_dies, n_channels_per_die=n_channels_per_die)
    _require_positive(
        power_per_die_w=power_per_die_w,
        die_side_mm=die_side_mm,
        ch_width_um=ch_width_um,
        ch_depth_um=ch_depth_um,
        fin_width_um=fin_width_um,
        base_thickness_mm=base_thickness_mm,
        flow_ml_min_per_die=flow_ml_min_per_die,
        tim_um=tim_um,
        tim_k=tim_k,
    )
    _require_channels_fit(die_side_mm, n_channels_per_die, ch_width_um, fin_width_um)

    length_m = die_side_mm * 1e-3
    width_m = ch_width_um * 1e-6
    depth_m = ch_depth_um * 1e-6
    fin_m = fin_width_um * 1e-6
    die_area_m2 = length_m**2
    flow_m3_s = flow_ml_min_per_die * 1e-6 / 60.0
    aspect = min(width_m, depth_m) / max(width_m, depth_m)

    # Hydraulics
    velocity = flow_m3_s / (n_channels_per_die * width_m * depth_m)
    dh_m = 2.0 * width_m * depth_m / (width_m + depth_m)
    reynolds = WATER_DENSITY_KG_M3 * velocity * dh_m / WATER_VISCOSITY_PA_S
    if reynolds >= LAMINAR_RE_LIMIT:
        raise ValueError(f"Re = {reynolds:.0f} is not laminar (limit {LAMINAR_RE_LIMIT:.0f})")
    core_dp_pa = 2.0 * _shah_london_f_re(aspect) * WATER_VISCOSITY_PA_S * velocity * length_m / dh_m**2

    # Finned convection
    if nusselt is None:
        nusselt = _shah_london_nu_h1(aspect)
    _require_positive(nusselt=nusselt)
    h_w_m2k = nusselt * WATER_K_W_MK / dh_m
    m_depth = math.sqrt(2.0 * h_w_m2k / (COPPER_K_W_MK * fin_m)) * depth_m
    fin_efficiency = math.tanh(m_depth) / m_depth
    floor_area_m2 = n_channels_per_die * width_m * length_m
    sidewall_area_m2 = n_channels_per_die * 2.0 * depth_m * length_m

    # Series resistance stack
    capacity_rate_w_k = WATER_DENSITY_KG_M3 * flow_m3_s * WATER_CP_J_KG_K
    r_tim = tim_um * 1e-6 / (tim_k * die_area_m2)
    r_base = base_thickness_mm * 1e-3 / (COPPER_K_W_MK * die_area_m2)
    r_convection = 1.0 / (h_w_m2k * (floor_area_m2 + fin_efficiency * sidewall_area_m2))
    r_caloric = 1.0 / (2.0 * capacity_rate_w_k)
    r_per_die = r_tim + r_base + r_convection + r_caloric
    r_system = r_per_die / n_dies

    return {
        "velocity_m_s": velocity,
        "dh_um": dh_m * 1e6,
        "reynolds": reynolds,
        "core_dp_kpa": core_dp_pa * 1e-3,
        "water_dt_c": power_per_die_w / capacity_rate_w_k,
        "nusselt": nusselt,
        "h_w_m2k": h_w_m2k,
        "fin_efficiency": fin_efficiency,
        "r_tim_k_w": r_tim,
        "r_base_k_w": r_base,
        "r_convection_k_w": r_convection,
        "r_caloric_k_w": r_caloric,
        "r_per_die_k_w": r_per_die,
        "r_system_ideal_k_w": r_system,
        "r_system_practical_low_k_w": PRACTICAL_FACTOR_LOW * r_system,
        "r_system_practical_high_k_w": PRACTICAL_FACTOR_HIGH * r_system,
        "die_rise_ideal_c": power_per_die_w * r_per_die,
    }


_SCAD_BODY = """
// ---- Fixed design choices (mm) ----
base_t       = 0.5;    // copper left between channel floor and die
header_l     = 2.0;    // channel run-out under each manifold slot
zone_gap     = 4.0;    // spacing between die zones
border       = 16.0;   // die-array edge to part edge
main_d       = 6.0;    // supply / return bore
port_d       = 8.6;    // G1/8 tap drill
port_l       = 8.0;
bore_z       = 7.0;    // height of all bores above the sealing face
manifold_h   = 14.0;
oring_gap    = 3.5;    // die-array edge to groove
groove_w     = 2.4;    // for 1.78 mm (AS568 -0xx) Viton cord
groove_d     = 1.35;   // ~24 % squeeze
screw_d      = 3.4;    // M3 clearance
screw_inset  = 4.0;
explode      = 15.0;   // assembly view separation
eps          = 0.01;
$fn          = 48;

// ---- Derived layout ----
cols       = ceil(sqrt(n_dies));
rows       = ceil(n_dies / cols);
zone_l     = die_side + 2 * header_l;
array_w    = cols * die_side + (cols - 1) * zone_gap;
array_h    = rows * zone_l + (rows - 1) * zone_gap;
part_w     = array_w + 2 * border;
part_h     = array_h + 2 * border;
plate_t    = base_t + ch_depth;
channels_w = n_channels * ch_width + (n_channels - 1) * fin_width;
gallery_d  = min(4.0, 0.7 * (die_side + header_l));
main_inset = border - main_d / 2 - 2.0;

function zone_x(i)     = border + (i % cols) * (die_side + zone_gap);
function row_y(r)      = border + r * (zone_l + zone_gap);
function zone_y(i)     = row_y(floor(i / cols));
function row_count(r)  = min(cols, n_dies - r * cols);
function inlet_y(r)    = row_y(r) + header_l / 2;
function outlet_y(r)   = row_y(r) + zone_l - header_l / 2;

module screw_holes(height) {
    for (x = [screw_inset, part_w - screw_inset], y = [screw_inset, part_h - screw_inset])
        translate([x, y, -eps]) cylinder(d = screw_d, h = height + 2 * eps);
}

module bore_x(x0, x1, y, d) {
    translate([x0, y, bore_z]) rotate([0, 90, 0]) cylinder(d = d, h = x1 - x0);
}

module bore_y(x, y0, y1, d) {
    translate([x, y0, bore_z]) rotate([-90, 0, 0]) cylinder(d = d, h = y1 - y0);
}

module oring_groove() {
    translate([border, border, -eps])
        linear_extrude(height = groove_d + eps)
            difference() {
                offset(r = oring_gap + groove_w) square([array_w, array_h]);
                offset(r = oring_gap) square([array_w, array_h]);
            }
}

// Machined/skived copper: dies contact z = 0, channels open toward the manifold.
module cu_coldplate() {
    difference() {
        cube([part_w, part_h, plate_t]);
        for (i = [0 : n_dies - 1], k = [0 : n_channels - 1])
            translate([
                zone_x(i) + (die_side - channels_w) / 2 + k * (ch_width + fin_width),
                zone_y(i),
                base_t
            ])
                cube([ch_width, zone_l, ch_depth + eps]);
        screw_holes(plate_t);
    }
}

// Resin lid: slots feed both ends of every channel; z = 0 seals on the fin tips.
module msla_manifold() {
    difference() {
        cube([part_w, part_h, manifold_h]);

        for (i = [0 : n_dies - 1], y = [0, zone_l - header_l])
            translate([zone_x(i) + (die_side - channels_w) / 2, zone_y(i) + y, -eps])
                cube([channels_w, header_l, bore_z + eps]);

        // Row galleries: inlets from the left main, outlets to the right main.
        for (r = [0 : rows - 1]) {
            bore_x(main_inset, zone_x(row_count(r) - 1) + die_side, inlet_y(r), gallery_d);
            bore_x(border, part_w - main_inset, outlet_y(r), gallery_d);
        }

        // Supply and return mains with threaded ports on the front face.
        bore_y(main_inset, -eps, inlet_y(rows - 1) + gallery_d / 2, main_d);
        bore_y(part_w - main_inset, -eps, outlet_y(rows - 1) + gallery_d / 2, main_d);
        bore_y(main_inset, -eps, port_l, port_d);
        bore_y(part_w - main_inset, -eps, port_l, port_d);

        oring_groove();
        screw_holes(manifold_h);
    }
}

color("peru") cu_coldplate();
color("lightblue", 0.6) translate([0, 0, plate_t + explode]) msla_manifold();
"""


def generate_coldplate_scad(
    n_dies: int = 4,
    die_side_mm: float = 10.0,
    n_channels_per_die: int = 24,
    ch_width_um: float = 200.0,
    ch_depth_um: float = 1000.0,
    fin_width_um: float = 200.0,
) -> str:
    """OpenSCAD source (mm) for the copper cold plate and its O-ring-sealed resin manifold.

    All derived geometry is computed in OpenSCAD, so editing the header variables of the
    generated file re-flows the whole design.
    """
    _require_count(n_dies=n_dies, n_channels_per_die=n_channels_per_die)
    _require_positive(
        die_side_mm=die_side_mm, ch_width_um=ch_width_um, ch_depth_um=ch_depth_um, fin_width_um=fin_width_um
    )
    _require_channels_fit(die_side_mm, n_channels_per_die, ch_width_um, fin_width_um)
    parameters = f"""\
// Multi-die microchannel cold plate with resin manifold (all dimensions in mm)
n_dies     = {int(n_dies)};
die_side   = {die_side_mm:.10g};
n_channels = {int(n_channels_per_die)};   // per die
ch_width   = {ch_width_um * 1e-3:.10g};
ch_depth   = {ch_depth_um * 1e-3:.10g};
fin_width  = {fin_width_um * 1e-3:.10g};
"""
    return parameters + _SCAD_BODY
