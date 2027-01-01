// Monolithic nested XY flexure stage, 7075-T6 aluminium. Units: mm.
// Travel +-15 um per axis; peak leaf stress 4.8 MPa
// Stiffness 77.4 N/mm per axis; drive force 1.16 N
$fn = 64;
plate_h = 10;
leaf_t = 0.6;
leaf_l = 20;
gap = 1;
stage = 30;
aperture_d = 16;
ring_w = 10;
frame_w = 14;
bore_d = 6;
mount_d = 6.4;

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
