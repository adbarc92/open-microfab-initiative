"""Probe-and-reroute compiler: defect map + netlist -> verified wafer-unique M2/M3/VIA23."""

from __future__ import annotations

from collections import Counter

import networkx as nx

from defect_router._pnr import (
    Tile,
    assign_pins,
    connected_regions,
    neighbors,
    place,
    primary_pins,
    route_all,
    to_metal,
)
from defect_router.sea import LAYERS, PIN_OFFSETS, TRACKS_PER_SITE

WIRE_W, PAD_W, CUT_W = 0.5, 0.7, 0.2  # drawn widths, in track pitches


def _fabric(defect_map: dict) -> tuple[int, int, int, dict, set[Tile]]:
    rows, cols = defect_map["grid_shape"]
    tps = defect_map.get("tracks_per_site", TRACKS_PER_SITE)
    blocked = {(LAYERS.index(b["layer"]), b["y"], b["x"]) for b in defect_map["blocked_tracks"]}
    return rows, cols, tps, defect_map.get("pin_offsets", PIN_OFFSETS), blocked


def route_around_defects(netlist: dict, defect_map: dict) -> dict:
    """Place and route ``netlist``; nets that cannot be completed are listed in ``unrouted``."""
    rows, cols, tps, offsets, blocked = _fabric(defect_map)
    pins, open_inputs = assign_pins(netlist)

    def pin_tile(site: tuple[int, int], pin: str) -> Tile:
        return 0, site[0] * tps + offsets[pin][0], site[1] * tps + offsets[pin][1]

    # Every pin landing is a keep-out for through wires, including those of dead or unused sites.
    landings = {pin_tile((r, c), p) for r in range(rows) for c in range(cols) for p in offsets}
    grid = {(z, y, x) for z in (0, 1) for y in range(rows * tps) for x in range(cols * tps)}
    allowed = grid - blocked - landings
    passing = [tuple(e["site"]) for e in defect_map["sites"] if e["logic"] == "pass"]

    # Index free tiles by connected component once (O(N)), then pick the region with max usable sites.
    regions = connected_regions(allowed)
    tile_to_rid = {tile: rid for rid, reg in enumerate(regions) for tile in reg}
    sites_by_rid: dict[int, list[tuple[int, int]]] = {}
    for site in passing:
        pin_rids: list[set[int]] = []
        ok_site = True
        for pin in offsets:
            pt = pin_tile(site, pin)
            if pt in blocked:
                ok_site = False
                break
            rids = {tile_to_rid[n] for n in neighbors(pt) if n in tile_to_rid}
            if not rids:
                ok_site = False
                break
            pin_rids.append(rids)
        if ok_site:
            for rid in set.intersection(*pin_rids):
                sites_by_rid.setdefault(rid, []).append(site)

    if not sites_by_rid:
        raise ValueError(f"{len(netlist['gates'])} gates but only 0 usable sites")
    best_rid = max(sites_by_rid, key=lambda r: (len(sites_by_rid[r]), len(regions[r])))
    best_region = regions[best_rid]
    sites = sites_by_rid[best_rid]
    if len(sites) < len(netlist["gates"]):
        raise ValueError(f"{len(netlist['gates'])} gates but only {len(sites)} usable sites")

    best: tuple[dict, dict, dict] | None = None
    for spread in (0.0, 1.0, 2.0, 4.0):  # loosen placement only if routing does not complete
        placement = place(netlist, sites, ((rows - 1) / 2, (cols - 1) / 2), spread)
        tiles = {n: [pin_tile(placement[g], p) for g, p in members] for n, members in pins.items()}
        trees = route_all(tiles, best_region)
        if best is None or len(trees) > len(best[2]):
            best = placement, tiles, trees
        if len(trees) == len(pins):
            break
    placement, tiles, trees = best

    nets = []
    for name in (n for n in pins if n in trees):
        segments, vias = to_metal(trees[name])
        members = [
            {"gate": g, "pin": p, "y": y, "x": x}
            for (g, p), (_, y, x) in zip(pins[name], tiles[name], strict=True)
        ]
        nets.append({"name": name, "pins": members, "segments": segments, "vias": vias})
    return {
        "grid_shape": [rows, cols],
        "tracks_per_site": tps,
        "placement": {gate: list(site) for gate, site in placement.items()},
        "nets": nets,
        "unrouted": [n for n in pins if n not in trees],
        "open_inputs": open_inputs,
    }


def _extract_net(net: dict, errors: list[str]) -> nx.Graph:
    """Rebuild one net's tile connectivity from its drawn wires, pin landings and vias."""
    graph, cuts = nx.Graph(), {}
    graph.add_nodes_from((0, p["y"], p["x"]) for p in net["pins"])
    for s in net["segments"]:
        layer = LAYERS.index(s["layer"])
        (ya, yb), (xa, xb) = sorted((s["y0"], s["y1"])), sorted((s["x0"], s["x1"]))
        if (ya != yb) if layer == 0 else (xa != xb):
            errors.append(f"net {net['name']}: wrong-way {s['layer']} wire")
        run = [(layer, y, x) for y in range(ya, yb + 1) for x in range(xa, xb + 1)]
        nx.add_path(graph, run)
    max_offset = 0.5 * (PAD_W - CUT_W) + 1e-9
    for v in net["vias"]:
        dy, dx = float(v["dy"]), float(v["dx"])
        if abs(dy) > max_offset or abs(dx) > max_offset:
            errors.append(f"net {net['name']}: via cut outside landing pad at {(v['y'], v['x'])}")
            continue
        cuts.setdefault((v["y"], v["x"]), set()).add((dy, dx))
    for at, c_set in cuts.items():
        pts = sorted(c_set)
        has_overlap = any(
            max(abs(a[0] - b[0]), abs(a[1] - b[1])) < CUT_W - 1e-9
            for idx, a in enumerate(pts)
            for b in pts[idx + 1 :]
        )
        if len(pts) < 2 or has_overlap:
            errors.append(f"net {net['name']}: single or overlapping via at {at}")
        else:
            graph.add_edge((0, at[0], at[1]), (1, at[0], at[1]))
    return graph


def verify_routed_layout(netlist: dict, routed: dict, defect_map: dict) -> dict:
    """DRC/LVS from the emitted geometry only; uses none of the router's search or bookkeeping."""
    rows, cols, tps, offsets, blocked = _fabric(defect_map)
    errors: list[str] = []
    if list(routed.get("grid_shape", [])) != [rows, cols]:
        errors.append(f"routed grid_shape {routed.get('grid_shape')} != defect_map {[rows, cols]}")
    if routed.get("tracks_per_site") != tps:
        errors.append(f"routed tracks_per_site {routed.get('tracks_per_site')} != defect_map {tps}")
    good = {tuple(e["site"]) for e in defect_map["sites"] if e["logic"] == "pass"}
    placement = {g: tuple(s) for g, s in routed["placement"].items()}
    bad = [g for g, s in placement.items() if s not in good]
    errors += [f"gate {g} on non-passing site {placement[g]}" for g in bad]
    if set(placement) != set(netlist["gates"]):
        errors.append("placed gates do not match netlist gates")
    gate_at = {site: gate for gate, site in placement.items()}
    if len(gate_at) != len(placement):
        errors.append("two gates share a site")

    # A and B are interchangeable unless a primary input already drives that exact pin.
    primary = primary_pins(netlist)

    def label(gate: str | None, pin: str) -> tuple[str | None, str]:
        return gate, "Y" if pin == "Y" else "primary" if (gate, pin) in primary else "in"

    terminal = {
        (0, r * tps + dy, c * tps + dx): label(gate_at.get((r, c)), pin)
        for r in range(rows)
        for c in range(cols)
        for pin, (dy, dx) in offsets.items()
    }
    drawn = {net["name"]: net for net in routed["nets"]}
    if len(drawn) != len(routed["nets"]) or drawn.keys() - {n["name"] for n in netlist["nets"]}:
        errors.append("layout has duplicate or unknown nets")
    users: dict[Tile, set[str]] = {}
    unrouted = 0
    for net in netlist["nets"]:
        name = net["name"]
        if name not in drawn:
            unrouted += 1
            errors.append(f"net {name} is unrouted")
            continue
        graph = _extract_net(drawn[name], errors)
        for tile in graph:
            users.setdefault(tile, set()).add(name)
            if tile in blocked:
                errors.append(f"net {name} uses blocked track {tile}")
            if not (0 <= tile[1] < rows * tps and 0 <= tile[2] < cols * tps):
                errors.append(f"net {name} leaves the grid at {tile}")
        # LVS: compare gate terminals on metal connected to the driver pin with the netlist.
        driver = next((t for t in graph if terminal.get(t) == (net["src"], "Y")), None)
        reached = nx.node_connected_component(graph, driver) if driver else set()
        found = Counter(terminal[t] for t in reached if t in terminal)
        wanted = Counter([(net["src"], "Y"), *((d, "in") for d in net["dsts"])])
        if wanted - found:
            unrouted += 1
            errors.append(f"net {name} does not reach {list(wanted - found)}")
        if found - wanted:
            errors.append(f"net {name} touches foreign pins {list(found - wanted)}")
        if len(reached) != len(graph):
            errors.append(f"net {name} has metal not connected to its driver")
    shorted = {t: names for t, names in users.items() if len(names) > 1}
    errors += [f"short at {t} between {sorted(names)}" for t, names in shorted.items()]
    return {
        "ok": not errors,
        "errors": errors,
        "used_bad_sites": len(bad),
        "shorts": len(shorted),
        "unrouted_nets": unrouted,
    }


def export_nextpnr_preplace(defect_map: dict) -> str:
    """Python for nextpnr ``--pre-place`` that occupies every dead NAND2 bel."""
    dead = [tuple(e["site"]) for e in defect_map["sites"] if e["logic"] != "pass"]
    return f'''"""Auto-generated: reserve defective NAND2 sites before placement."""
BEL_FORMAT = "X{{col}}Y{{row}}_NAND2"  # must match the architecture's bel names
DEAD_SITES = {dead!r}  # (row, col)


def blackout_dead_sites(ctx):
    known = set(ctx.getBels())
    for row, col in DEAD_SITES:
        bel = BEL_FORMAT.format(row=row, col=col)
        if bel not in known:
            raise RuntimeError("defect map names unknown bel " + bel)
        cell = ctx.createCell("DEFECT_" + bel, ctx.getBelType(bel))
        ctx.bindBel(bel, cell, STRENGTH_LOCKED)


if "ctx" in globals():  # nextpnr injects ctx and STRENGTH_LOCKED
    blackout_dead_sites(ctx)
'''


def export_openroad_blockages(defect_map: dict, pitch_um: float = 20.0) -> str:
    """OpenROAD Tcl: placement blockages on dead sites, routing obstructions on blocked tiles."""
    _, _, tps, _, blocked = _fabric(defect_map)

    def region(y: int, x: int, size: float) -> str:
        return "{" + " ".join(f"{v * size:.4f}" for v in (x, y, x + 1, y + 1)) + "}"

    lines = ["# Auto-generated from wafer defect map; coordinates in microns"]
    for entry in defect_map["sites"]:
        if entry["logic"] != "pass":
            lines.append(f"create_blockage -region {region(*entry['site'], pitch_um)}")
    for layer, y, x in sorted(blocked):
        box = region(y, x, pitch_um / tps)
        lines.append(f"create_obstruction -layer {LAYERS[layer]} -region {box}")
    return "\n".join(lines) + "\n"


def export_adaptive_polygons(routed: dict, pitch_um: float = 20.0) -> dict:
    """Wafer-unique M2/M3/VIA23 rectangles in microns (origin lower left) and an SVG preview."""
    track = pitch_um / routed["tracks_per_site"]
    layers: dict[str, list[dict]] = {"M2": [], "M3": [], "VIA23": []}

    def draw(layer: str, net: str, y0: float, x0: float, y1: float, x1: float, w: float) -> None:
        left, right = ((v + 0.5) * track for v in (x0 - w / 2, x1 + w / 2))
        low, high = ((v + 0.5) * track for v in (y0 - w / 2, y1 + w / 2))
        corners = ((left, low), (right, low), (right, high), (left, high))
        points = [[round(x, 4), round(y, 4)] for x, y in corners]
        layers[layer].append({"net": net, "points": points})

    for net in routed["nets"]:
        name = net["name"]
        for s in net["segments"]:
            y0, y1 = sorted((s["y0"], s["y1"]))
            x0, x1 = sorted((s["x0"], s["x1"]))
            draw(s["layer"], name, y0, x0, y1, x1, WIRE_W)
        turns = {(v["y"], v["x"]) for v in net["vias"]}
        landings = {(p["y"], p["x"]) for p in net["pins"]}
        for layer, pads in (("M2", turns | landings), ("M3", turns)):
            for y, x in sorted(pads):
                draw(layer, name, y, x, y, x, PAD_W)
        for v in net["vias"]:
            y, x = v["y"] + v["dy"], v["x"] + v["dx"]
            draw("VIA23", name, y, x, y, x, CUT_W)

    groups = []
    for layer, color in (("M2", "#1f77b4"), ("M3", "#d62728"), ("VIA23", "#111111")):
        outlines = (" ".join(f"{x},{y}" for x, y in shape["points"]) for shape in layers[layer])
        shapes = "".join(f'<polygon points="{outline}"/>' for outline in outlines)
        groups.append(f'<g id="{layer}" fill="{color}" fill-opacity="0.6">{shapes}</g>')
    rows, cols = routed["grid_shape"]
    width, height = cols * pitch_um, rows * pitch_um
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">'
        f'<g transform="matrix(1 0 0 -1 0 {height})">{"".join(groups)}</g></svg>'
    )
    return {"layers": layers, "svg": svg}
