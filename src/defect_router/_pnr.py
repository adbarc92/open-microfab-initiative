"""Placement and rip-up-and-reroute search engine behind ``compiler.route_around_defects``.

A tile is ``(layer, y, x)`` with layer 0 = M2 (wires run along x) and 1 = M3 (wires run along y).
Each tile holds at most one net, so nets can never touch, not even end to end.
"""

from __future__ import annotations

import heapq
import itertools
from collections import Counter, deque

import networkx as nx

from defect_router.sea import LAYERS

Tile = tuple[int, int, int]
Site = tuple[int, int]

VIA_COST = 2.0
RIP_COST = 12.0  # cost of entering another net's tile, scaled up each time the tile is contested
RIPS_PER_NET = 40  # rip-up budget; once spent, remaining nets may only use free tiles
VIA_CUTS = ((-0.17, -0.17), (0.17, 0.17))  # redundant cut centers (dy, dx), in track pitches


def neighbors(tile: Tile) -> tuple[Tile, Tile, Tile]:
    layer, y, x = tile
    if layer == 0:
        return (0, y, x - 1), (0, y, x + 1), (1, y, x)
    return (1, y - 1, x), (1, y + 1, x), (0, y, x)


def _distance(a: Tile, b: Tile) -> int:
    return abs(a[1] - b[1]) + abs(a[2] - b[2])


def connected_regions(free: set[Tile]) -> list[set[Tile]]:
    """All mutually connected sets of free tiles, largest first."""
    regions: list[set[Tile]] = []
    todo = set(free)
    for start in sorted(free):
        if start not in todo:
            continue
        todo.discard(start)
        region, stack = {start}, [start]
        while stack:
            for nxt in neighbors(stack.pop()):
                if nxt in todo:
                    todo.discard(nxt)
                    region.add(nxt)
                    stack.append(nxt)
        regions.append(region)
    regions.sort(key=len, reverse=True)
    return regions


def largest_region(free: set[Tile]) -> set[Tile]:
    """Largest mutually connected set of free tiles."""
    regions = connected_regions(free)
    return regions[0] if regions else set()


def place(netlist: dict, sites: list[Site], center: tuple[float, float], spread: float) -> dict:
    """Greedy connectivity-driven placement; ``spread`` penalizes packing gates side by side."""
    graph = nx.Graph()
    graph.add_nodes_from(netlist["gates"])
    graph.add_edges_from((n["src"], d) for n in netlist["nets"] for d in n["dsts"])
    free, used, placed = set(sites), set(), {}

    def cost(site: Site, near: list[Site]) -> tuple:
        r, c = site
        crowd = sum(s in used for s in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)))
        wire = sum(abs(r - a) + abs(c - b) for a, b in near)
        return wire + spread * crowd, (r - center[0]) ** 2 + (c - center[1]) ** 2, site

    for root in netlist["gates"]:
        if root in placed:
            continue
        for gate in [root, *(v for _, v in nx.bfs_edges(graph, root))]:
            near = [placed[g] for g in graph[gate] if g in placed]
            site = min(cost(s, near) for s in free)[-1]
            placed[gate] = site
            used.add(site)
            free.remove(site)
    return placed


def _astar(
    starts: set[Tile], goal: Tile, allowed: set[Tile], own: set[Tile], penalty: dict[Tile, float]
) -> list[Tile] | None:
    """Cheapest path from any start tile to ``goal`` through allowed or own-pin tiles."""
    best, parent = dict.fromkeys(starts, 0.0), {}
    heap = [(float(_distance(t, goal)), t) for t in starts]
    heapq.heapify(heap)
    done = set()
    while heap:
        _, tile = heapq.heappop(heap)
        if tile == goal:
            path = [tile]
            while path[-1] in parent:
                path.append(parent[path[-1]])
            return path
        if tile in done:
            continue
        done.add(tile)
        for nxt in neighbors(tile):
            if nxt not in allowed and nxt not in own:
                continue
            step = 1.0 if nxt[0] == tile[0] else VIA_COST
            cost = best[tile] + step + penalty.get(nxt, 0.0)
            if cost < best.get(nxt, float("inf")):
                best[nxt], parent[nxt] = cost, tile
                heapq.heappush(heap, (cost + _distance(nxt, goal), nxt))
    return None


def _route_net(
    pins: list[Tile], allowed: set[Tile], penalty: dict[Tile, float]
) -> tuple[set[Tile], set] | None:
    """Grow one net as a tree from its driver; returns (tiles, tile-pair edges)."""
    source, *sinks = pins
    tiles, edges = {source}, set()
    for sink in sorted(sinks, key=lambda t: (_distance(t, source), t)):
        path = _astar(tiles, sink, allowed, set(pins), penalty)
        if path is None:
            return None
        tiles.update(path)
        edges.update(tuple(sorted(pair)) for pair in itertools.pairwise(path))
    return tiles, edges


def route_all(pin_tiles: dict[str, list[Tile]], allowed: set[Tile]) -> dict[str, set]:
    """Route all nets, ripping up and requeueing nets in the way. Unroutable nets are omitted."""
    owner: dict[Tile, str] = {}
    history: Counter[Tile] = Counter()
    trees: dict[str, tuple[set[Tile], set]] = {}

    def longest(name: str) -> int:
        source, *sinks = pin_tiles[name]
        return max((_distance(source, s) for s in sinks), default=0)

    queue = deque(sorted(pin_tiles, key=longest))
    rips_left = RIPS_PER_NET * len(queue)
    while queue:
        name = queue.popleft()
        usable = allowed if rips_left > 0 else allowed - owner.keys()
        penalty = {t: RIP_COST * (1 + history[t]) for t in owner}
        tree = _route_net(pin_tiles[name], usable, penalty)
        if tree is None:
            continue
        contested = tree[0] & owner.keys()
        history.update(contested)
        for victim in sorted({owner[t] for t in contested}):
            for tile in trees.pop(victim)[0]:
                del owner[tile]
            queue.append(victim)
            rips_left -= 1
        owner.update(dict.fromkeys(tree[0], name))
        trees[name] = tree
    return {name: edges for name, (_, edges) in trees.items()}


def primary_pins(netlist: dict) -> dict[tuple[str, str], str]:
    """Map each ``(gate, pin)`` driven from off-fabric to its primary input name."""
    gates, owner = set(netlist["gates"]), {}
    for name, members in netlist.get("primary_inputs", {}).items():
        for gate, pin in members:
            if gate not in gates or pin not in ("A", "B"):
                raise ValueError(f"primary input {name!r} references unknown pin {gate}.{pin}")
            if (gate, pin) in owner:
                raise ValueError(f"pin {gate}.{pin} has more than one primary input")
            owner[gate, pin] = name
    return owner


def assign_pins(netlist: dict) -> tuple[dict[str, list[tuple[str, str]]], dict[str, list[str]]]:
    """Assign each netlist source to ``Y`` and each destination to a free ``A``/``B`` input.

    Pins claimed by ``primary_inputs`` are never given to a routed net. The second result lists the
    input pins left with neither a net nor a primary input.
    """
    gates, primary = set(netlist["gates"]), primary_pins(netlist)
    free_in = {g: [p for p in ("A", "B") if (g, p) not in primary] for g in netlist["gates"]}
    used_drivers: set[str] = set()
    pins: dict[str, list[tuple[str, str]]] = {}
    for net in netlist["nets"]:
        name, src, dsts = net["name"], net["src"], net["dsts"]
        if name in pins:
            raise ValueError(f"duplicate net name {name!r}")
        if src not in gates:
            raise ValueError(f"net {name!r} references unknown driver {src!r}")
        if src in used_drivers:
            raise ValueError(f"gate {src!r} drives multiple nets")
        used_drivers.add(src)
        members: list[tuple[str, str]] = [(src, "Y")]
        for dst in dsts:
            if dst not in gates:
                raise ValueError(f"net {name!r} references unknown sink {dst!r}")
            if not free_in[dst]:
                raise ValueError(f"NAND2 gate {dst!r} has more than 2 inputs")
            members.append((dst, free_in[dst].pop(0)))
        pins[name] = members
    open_inputs = {g: rem for g, rem in free_in.items() if rem}
    return pins, open_inputs


def to_metal(edges: set[tuple[Tile, Tile]]) -> tuple[list[dict], list[dict]]:
    """Merge unit tile edges into maximal M2/M3 segments and redundant double vias."""
    m2_adj: dict[int, list[int]] = {}
    m3_adj: dict[int, list[int]] = {}
    via_locs: set[tuple[int, int]] = set()
    for a, b in edges:
        if a[0] != b[0]:
            via_locs.add((a[1], a[2]))
        elif a[0] == 0:
            m2_adj.setdefault(a[1], []).append(min(a[2], b[2]))
        else:
            m3_adj.setdefault(a[2], []).append(min(a[1], b[1]))

    segments: list[dict] = []
    for y in sorted(m2_adj):
        xs = sorted(set(m2_adj[y]))
        start = end = xs[0]
        for x in xs[1:]:
            if x == end + 1:
                end = x
            else:
                segments.append({"layer": LAYERS[0], "y0": y, "x0": start, "y1": y, "x1": end + 1})
                start = end = x
        segments.append({"layer": LAYERS[0], "y0": y, "x0": start, "y1": y, "x1": end + 1})

    for x in sorted(m3_adj):
        ys = sorted(set(m3_adj[x]))
        start = end = ys[0]
        for y in ys[1:]:
            if y == end + 1:
                end = y
            else:
                segments.append({"layer": LAYERS[1], "y0": start, "x0": x, "y1": end + 1, "x1": x})
                start = end = y
        segments.append({"layer": LAYERS[1], "y0": start, "x0": x, "y1": end + 1, "x1": x})

    vias = [
        {"y": y, "x": x, "dy": dy, "dx": dx}
        for y, x in sorted(via_locs)
        for dy, dx in VIA_CUTS
    ]
    return segments, vias
