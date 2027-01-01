// Multi-die microchannel cold plate with resin manifold (all dimensions in mm)
n_dies     = 4;
die_side   = 10;
n_channels = 24;   // per die
ch_width   = 0.2;
ch_depth   = 1;
fin_width  = 0.2;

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
