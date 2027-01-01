"""Binary GDSII export of a wafer-unique adaptive layout and its defect map."""

from __future__ import annotations

import math
from pathlib import Path

from defect_router.compiler import _extract_net, _fabric, export_adaptive_polygons
from litho_warp.gds_io import write_gds

CELL_NAME = "ADAPTIVE_CHIP"
GDS_LAYERS = {
    "USABLE_SITES": 1,
    "DEAD_SITES": 2,
    "M2": 10,
    "M3": 11,
    "VIA23": 12,
    "BLOCKED_TRACKS": 20,  # datatype 0 = blocked M2 tile, 1 = blocked M3 tile
}


def _square(row: int, col: int, size: float) -> list[tuple[float, float]]:
    x0, y0, x1, y1 = (v * size for v in (col, row, col + 1, row + 1))
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def export_routed_gds(
    routed: dict, defect_map: dict, path: str | Path, pitch_um: float = 20.0
) -> dict:
    """Write cell ``ADAPTIVE_CHIP`` (microns, origin lower left); returns polygon counts and path.

    ``via_count`` counts individual cuts, so each redundant double via contributes two.
    """
    if not (math.isfinite(pitch_um) and pitch_um > 0):
        raise ValueError("pitch_um must be positive and finite")
    rows, cols, tps, _, blocked = _fabric(defect_map)
    if list(routed["grid_shape"]) != [rows, cols] or routed["tracks_per_site"] != tps:
        raise ValueError("routed layout and defect_map describe different fabrics")

    usable_sites = {
        tuple(entry["site"]) for entry in defect_map["sites"] if entry["logic"] == "pass"
    }
    for gate, site in routed["placement"].items():
        if tuple(site) not in usable_sites:
            raise ValueError(
                f"routed gate {gate!r} at site {tuple(site)} is not usable in defect_map"
            )
    extract_errors: list[str] = []
    for net in routed["nets"]:
        metal = _extract_net(net, extract_errors)
        if extract_errors:
            raise ValueError(f"invalid routed geometry: {extract_errors}")
        hits = sorted(tile for tile in metal.nodes if tile in blocked)
        if hits:
            raise ValueError(f"routed net {net['name']!r} uses blocked tiles in defect_map: {hits}")

    polygons: list[dict] = []
    counts = dict.fromkeys(GDS_LAYERS, 0)

    def add(name: str, points: list, datatype: int = 0) -> None:
        polygons.append({"layer": GDS_LAYERS[name], "datatype": datatype, "points": points})
        counts[name] += 1

    for entry in defect_map["sites"]:
        name = "USABLE_SITES" if entry["logic"] == "pass" else "DEAD_SITES"
        add(name, _square(*entry["site"], pitch_um))
    for name, shapes in export_adaptive_polygons(routed, pitch_um)["layers"].items():
        for shape in shapes:
            add(name, shape["points"])
    for layer, y, x in sorted(blocked):
        add("BLOCKED_TRACKS", _square(y, x, pitch_um / tps), datatype=layer)

    out = write_gds(path, {CELL_NAME: polygons})
    return {
        "path": str(out),
        "cell": CELL_NAME,
        "usable_site_count": counts["USABLE_SITES"],
        "dead_site_count": counts["DEAD_SITES"],
        "m2_count": counts["M2"],
        "m3_count": counts["M3"],
        "via_count": counts["VIA23"],
        "blocked_track_count": counts["BLOCKED_TRACKS"],
    }
