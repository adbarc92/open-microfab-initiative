"""NAND2 ripple adder generator, logic simulation of extracted layouts and routed-yield trials."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

import networkx as nx
import numpy as np

from defect_router._pnr import assign_pins, primary_pins
from defect_router.compiler import (
    _extract_net,
    _fabric,
    route_around_defects,
    verify_routed_layout,
)
from defect_router.sea import DefectSea, final_metal_survival, run_multiplexed_bist


def build_nand2_ripple_adder(bits: int = 4) -> dict:
    """Pure-NAND2 ripple-carry adder: ``9 * bits`` gates, pins a*/b*/cin -> s*/cout.

    ``nets`` holds only gate-to-gate wiring. ``primary_inputs`` maps each input to the gate pins it
    drives from outside the routed fabric, and ``primary_outputs`` maps each output to its gate.
    """
    if bits < 1:
        raise ValueError("bits must be at least 1")
    gates: list[str] = []
    sinks: dict[str, list[str]] = {}  # driving gate -> gates it feeds
    inputs: dict[str, list[tuple[str, str]]] = {"cin": []}
    outputs: dict[str, str] = {}

    def nand(gate: str, *sources: str) -> str:
        gates.append(gate)
        for pin, source in zip("AB", sources, strict=True):
            if source in inputs:
                inputs[source].append((gate, pin))
            else:
                sinks.setdefault(source, []).append(gate)
        return gate

    carry = "cin"
    for i in range(bits):
        a, b, fa = f"a{i}", f"b{i}", f"fa{i}"
        inputs[a], inputs[b] = [], []
        nab = nand(f"{fa}_nab", a, b)
        half = nand(f"{fa}_xor", nand(f"{fa}_xa", a, nab), nand(f"{fa}_xb", nab, b))
        nhc = nand(f"{fa}_nhc", half, carry)
        left, right = nand(f"{fa}_sh", half, nhc), nand(f"{fa}_sc", nhc, carry)
        outputs[f"s{i}"] = nand(f"{fa}_sum", left, right)
        carry = nand(f"{fa}_cout", nhc, nab)
    outputs["cout"] = carry
    nets = [{"name": f"n_{g}", "src": g, "dsts": sinks[g]} for g in gates if g in sinks]
    return {
        "gates": gates,
        "nets": nets,
        "primary_inputs": inputs,
        "primary_outputs": outputs,
    }


def _extract_drivers(routed: dict, defect_map: dict) -> dict[tuple[str, str], str]:
    """Map each wired gate input pin to its driving gate, using geometry and not net names."""
    _, _, tps, offsets, _ = _fabric(defect_map)
    pin_at = {
        (0, r * tps + dy, c * tps + dx): (gate, pin)
        for gate, (r, c) in routed["placement"].items()
        for pin, (dy, dx) in offsets.items()
    }
    errors: list[str] = []
    metal = nx.compose_all([nx.Graph(), *(_extract_net(net, errors) for net in routed["nets"])])
    drivers: dict[tuple[str, str], str] = {}
    for island in nx.connected_components(metal):
        pins = [pin_at[tile] for tile in island if tile in pin_at]
        sources = [gate for gate, pin in pins if pin == "Y"]
        if len(sources) != 1:
            errors.append(f"metal joining {sorted(pins)} has {len(sources)} drivers")
            continue
        drivers.update({(gate, pin): sources[0] for gate, pin in pins if pin != "Y"})
    if errors:
        raise ValueError(f"extraction failed: {errors}")
    return drivers


def _nand(a: int | None, b: int | None) -> int | None:
    """NAND2 over 0, 1 and None (unknown): a single 0 input forces the output high."""
    if a == 0 or b == 0:
        return 1
    return None if a is None or b is None else 0


def _settle(
    gates: list[str],
    drivers: Mapping[tuple[str, str], str],
    forced: Mapping[tuple[str, str], int],
) -> dict[str, int | None]:
    """Steady-state gate outputs, starting from unknown; undetermined gates stay None."""
    state: dict[str, int | None] = dict.fromkeys(gates)

    def level(pin: tuple[str, str]) -> int | None:
        return forced[pin] if pin in forced else state[drivers[pin]]

    changed = True
    while changed:  # gates only ever go from unknown to known, so this terminates
        changed = False
        for gate in gates:
            if state[gate] is None:
                state[gate] = _nand(level((gate, "A")), level((gate, "B")))
                changed |= state[gate] is not None
    return state


def simulate_extracted_netlist(
    netlist: dict,
    routed: dict,
    defect_map: dict,
    input_vectors: Sequence[Mapping[str, int]],
) -> list[dict[str, int]]:
    """Evaluate the gates as wired by the drawn metal; each vector starts from unknown state.

    Raises ``ValueError`` if the layout fails DRC/LVS, an input pin floats, a vector is malformed,
    or an output has no steady state determined by the inputs alone.
    """
    report = verify_routed_layout(netlist, routed, defect_map)
    if not report["ok"]:
        raise ValueError(f"routed layout failed verification: {report['errors']}")
    gates, outputs = netlist["gates"], netlist.get("primary_outputs", {})
    unknown = set(outputs.values()) - set(gates)
    if unknown:
        raise ValueError(f"primary outputs reference unknown gates {sorted(unknown)}")
    primary, drivers = primary_pins(netlist), _extract_drivers(routed, defect_map)
    driven = primary.keys() | drivers.keys()
    floating = [(g, p) for g in gates for p in "AB" if (g, p) not in driven]
    if floating:
        raise ValueError(f"floating gate inputs {floating}")

    names = set(netlist.get("primary_inputs", {}))
    results = []
    for index, vector in enumerate(input_vectors):
        if set(vector) != names or any(v not in (0, 1) for v in vector.values()):
            raise ValueError(f"vector {index} must assign 0 or 1 to exactly {sorted(names)}")
        state = _settle(gates, drivers, {pin: vector[name] for pin, name in primary.items()})
        unsettled = [name for name, gate in outputs.items() if state[gate] is None]
        if unsettled:
            raise ValueError(f"vector {index}: outputs {unsettled} have no unique steady state")
        results.append({name: state[gate] for name, gate in outputs.items()})
    return results


def monte_carlo_routed_yield(
    netlist: dict,
    rows: int,
    cols: int,
    p_transistor: float = 0.94,
    track_defect_rate: float = 0.01,
    n_trials: int = 20,
    final_metal_ppm: float = 5.0,
    seed: int = 42,
) -> dict:
    """Fraction of random wafers on which ``netlist`` places, routes and passes DRC/LVS.

    ``routed_yield`` excludes defects added by the final metal itself; those are given separately
    by the analytical ``expected_final_metal_survival``.
    """
    if n_trials < 1:
        raise ValueError("n_trials must be at least 1")
    survival = final_metal_survival(len(netlist["gates"]), final_metal_ppm)
    assign_pins(netlist)  # a malformed netlist is a caller error, not yield loss
    passed, usable = 0, []
    for trial_seed in np.random.SeedSequence(seed).generate_state(n_trials):
        sea = DefectSea(
            rows,
            cols,
            p_transistor=p_transistor,
            track_defect_rate=track_defect_rate,
            seed=int(trial_seed),
        )
        defect_map = run_multiplexed_bist(sea)
        usable.append(defect_map["usable_count"])
        try:
            routed = route_around_defects(netlist, defect_map)
        except ValueError:  # too few usable sites on this wafer
            continue
        passed += verify_routed_layout(netlist, routed, defect_map)["ok"]
    return {
        "n_trials": n_trials,
        "routed_pass_count": passed,
        "routed_yield": passed / n_trials,
        "mean_usable_sites": float(np.mean(usable)),
        "expected_final_metal_survival": survival,
    }
