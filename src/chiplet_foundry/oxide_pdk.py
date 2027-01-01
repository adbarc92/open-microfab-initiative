"""HF-free complementary-oxide process kit: anodic gate dielectric and traveler DRC.

Traveler steps are plain dicts. ``name``, ``chemicals`` and ``temp_c`` are expected on
every step; the optional keys understood by :func:`validate_process_traveler` are:

``process``            ``"anodize"`` or ``"bus_isolation"`` (otherwise inferred from ``name``)
``deposits``           materials left on the wafer by the step
``exposed_materials``  materials in contact with the step's chemistry
``exposure``           lithographic exposure side, e.g. ``"backside_uv"``
``mask``, ``description``  documentation only
"""

from __future__ import annotations

import math
import re
import unicodedata
from collections.abc import Iterable, Mapping
from typing import Any

EPS0_F_M = 8.8541878128e-12

# Below ~10 nm, developer/rinse loss consumes a meaningful share of the barrier oxide.
MIN_ROBUST_THICKNESS_NM = 10.0
# Half of the ~6 MV/cm breakdown reported for anodized Al2O3-based stacks.
MAX_OPERATING_FIELD_MV_CM = 3.0
# Te/TeSe oxidizes and degrades above this temperature.
TESE_MAX_TEMP_C = 150.0


def anodic_al2o3_spec(
    anodize_v: float,
    ratio_nm_per_v: float = 1.3,
    kappa: float = 8.5,
    vdd: float = 3.0,
) -> dict[str, Any]:
    """Barrier-oxide thickness, areal capacitance and operating field of anodic Al2O3.

    Barrier anodization is field-limited, so thickness is proportional to the forming
    voltage. ``safe_processing_margin`` requires both a thickness that tolerates wet
    processing and an operating field at or below ``MAX_OPERATING_FIELD_MV_CM``.
    """
    for label, value in {
        "anodize_v": anodize_v,
        "ratio_nm_per_v": ratio_nm_per_v,
        "kappa": kappa,
        "vdd": vdd,
    }.items():
        if not (math.isfinite(value) and value > 0):
            raise ValueError(f"{label} must be positive and finite, got {value!r}")

    thickness_nm = anodize_v * ratio_nm_per_v
    cox_f_m2 = EPS0_F_M * kappa / (thickness_nm * 1e-9)
    field_mv_cm = vdd / thickness_nm * 10.0  # 1 V/nm = 10 MV/cm
    return {
        "thickness_nm": thickness_nm,
        "cox_uf_cm2": cox_f_m2 * 100.0,  # 1 F/m^2 = 100 uF/cm^2
        "field_mv_cm": field_mv_cm,
        "safe_processing_margin": bool(
            thickness_nm >= MIN_ROBUST_THICKNESS_NM and field_mv_cm <= MAX_OPERATING_FIELD_MV_CM
        ),
    }


def default_gen1_cmos_traveler() -> list[dict[str, Any]]:
    """Gen 1 (3 V, 8-12 um) IGZO/TeSe CMOS flow on glass.

    Eight masks: GATE, PAD, N-ACT, N-SD, P-ACT, P-SD, VIA, M2.
    """
    resist = "AZ 1518 photoresist"
    developer = "AZ Developer 1:1"
    solvents = ["acetone", "isopropanol"]
    return [
        {
            "name": "SUBSTRATE_CLEAN",
            "chemicals": ["detergent", *solvents, "DI water"],
            "temp_c": 120.0,
            "description": "Clean 0.3-0.7 mm UV-transmitting borosilicate glass; dehydration bake.",
        },
        {
            "name": "GATE",
            "mask": "GATE",
            "chemicals": [resist, developer, "Al evaporation source", *solvents],
            "deposits": ["Al"],
            "exposure": "frontside",
            "temp_c": 100.0,
            "description": "Lift off 120-180 nm tapered Al gates, perimeter supply bus and Moire marks.",
        },
        {
            "name": "PAD_MASK",
            "mask": "PAD",
            "chemicals": [resist, developer],
            "exposed_materials": ["Al"],
            "exposure": "frontside",
            "temp_c": 110.0,
            "description": "Cover 30-50 um gate landing pads so they stay metallic (no oxide etch needed).",
        },
        {
            "name": "ANODIZE_GATE_OXIDE",
            "process": "anodize",
            "chemicals": ["1 mM citric acid", "DI water"],
            "deposits": ["Al2O3"],
            "exposed_materials": ["Al", "Al2O3"],
            "anodize_v": 15.0,
            "temp_c": 25.0,
            "description": "Form ~19.5 nm barrier oxide at 15 V; stop below 0.015 mA/cm^2.",
        },
        {
            "name": "PAD_MASK_STRIP",
            "chemicals": [*solvents, "DI water"],
            "exposed_materials": ["Al", "Al2O3"],
            "temp_c": 25.0,
            "description": "Rinse electrolyte and strip the landing-pad resist.",
        },
        {
            "name": "ANODIZATION_BUS_CUT",
            "process": "bus_isolation",
            "chemicals": [],
            "exposed_materials": ["Al", "Al2O3"],
            "temp_c": 25.0,
            "description": "Laser-cut or dice off the sacrificial bus; verify gate-to-gate isolation.",
        },
        {
            "name": "N_ACT_IGZO_DEPOSITION",
            "mask": "N-ACT",
            "chemicals": [resist, developer, "IGZO sputter target", "Ar", "O2", *solvents],
            "deposits": ["IGZO"],
            "exposed_materials": ["Al", "Al2O3"],
            "exposure": "frontside",
            "temp_c": 100.0,
            "description": "RF-sputter 15-25 nm IGZO through an undercut resist; solvent liftoff.",
        },
        {
            "name": "N_ACT_IGZO_ANNEAL",
            "chemicals": ["air"],
            "exposed_materials": ["Al", "Al2O3", "IGZO"],
            "temp_c": 225.0,
            "description": "Oxidative channel activation; must precede every tellurium-bearing film.",
        },
        {
            "name": "N_SD_TI_AU",
            "mask": "N-SD",
            "chemicals": [resist, developer, "Ti evaporation source", "Au evaporation source", *solvents],
            "deposits": ["Ti", "Au"],
            "exposed_materials": ["Al2O3", "IGZO"],
            "exposure": "backside_uv",
            "temp_c": 100.0,
            "description": "Gate-self-aligned backside UV exposure plus frontside trim; Ti/Au 5/60 nm liftoff.",
        },
        {
            "name": "P_ACT_TESE_DEPOSITION",
            "mask": "P-ACT",
            "chemicals": [resist, developer, "Te sputter target", "Se sputter target", "Ar", *solvents],
            "deposits": ["Te0.8Se0.2"],
            "exposed_materials": ["Al2O3", "IGZO", "Ti", "Au"],
            "exposure": "frontside",
            "temp_c": 100.0,
            "description": "Co-sputter and lift off 8-20 nm Te0.8Se0.2.",
        },
        {
            "name": "P_ACT_TESE_STABILIZATION",
            "chemicals": ["N2"],
            "exposed_materials": ["Te0.8Se0.2", "IGZO", "Al2O3"],
            "temp_c": 150.0,
            "description": "Inert-ambient stabilization at the p-channel thermal ceiling.",
        },
        {
            "name": "P_SD_PD_AU",
            "mask": "P-SD",
            "chemicals": [resist, developer, "Pd evaporation source", "Au evaporation source", *solvents],
            "deposits": ["Pd", "Au"],
            "exposed_materials": ["Al2O3", "Te0.8Se0.2"],
            "exposure": "frontside",
            "temp_c": 100.0,
            "description": "Frontside-aligned Pd/Au 10/60 nm liftoff; the p-channel absorbs 365/405 nm.",
        },
        {
            "name": "PASSIVATION",
            "chemicals": ["parylene-C dimer"],
            "deposits": ["parylene-C"],
            "temp_c": 25.0,
            "description": "Room-temperature conformal 0.5-1 um passivation with light shielding.",
        },
        {
            "name": "VIA_OPEN",
            "mask": "VIA",
            "chemicals": [resist, developer, "O2 plasma"],
            "exposed_materials": ["parylene-C", "Al", "Au"],
            "exposure": "frontside",
            "temp_c": 100.0,
            "description": "Ash polymer over the landing pads and source/drain metal; no oxide etch.",
        },
        {
            "name": "M2_METAL",
            "mask": "M2",
            "chemicals": [resist, developer, "Ar sputter clean", "Mo sputter target", *solvents],
            "deposits": ["Mo"],
            "exposed_materials": ["parylene-C", "Al", "Au"],
            "exposure": "frontside",
            "temp_c": 100.0,
            "description": "In-vacuum Ar clean, then 150-300 nm M2 routing by liftoff.",
        },
        {
            "name": "PROBE_AND_ENCAPSULATE",
            "chemicals": ["parylene-C dimer"],
            "deposits": ["parylene-C"],
            "temp_c": 25.0,
            "description": "Electrical probe, then room-temperature light-shielded encapsulation.",
        },
    ]


def _token(pattern: str) -> re.Pattern[str]:
    """Match a standalone chemical token, ignoring declarations such as ``HF-free``.

    ``_`` counts as a separator so that step names like ``HF_DIP`` are caught.
    """
    return re.compile(rf"(?<![A-Za-z0-9])(?:{pattern})(?![A-Za-z0-9])(?![\s_-]*(?i:free)\b)")


# Case matters for HF (vs. hafnium, "Hf") and PH3 (vs. an acidity of "pH3").
_BANNED = {
    "HF/BOE": re.compile(
        r"(?<![A-Za-z0-9])(?:"
        r"(?:[BD]?HF|hf)(?=$|[^A-Za-z]|(?:\d+(?:\.\d+)?%))|"
        r"(?i:BOE)(?=$|[^A-Za-z]|\d+:\d+)|"
        r"(?i:buffered[\s_-]+(?:oxide[\s_-]+etch(?:ant)?|hydrofluoric(?:[\s_-]+acid)?)"
        r"|hydrofluoric(?:[\s_-]+acid)?|hydrogen[\s_-]+fluoride|NH4F|NH4HF2|ammonium[\s_-]+(?:bi)?fluoride)(?![A-Za-z0-9])"
        r")(?![\s_-]*(?i:free)\b)"
    ),
    "silane": _token(r"(?i:(?:di|tri)?silane|SiH4|Si2H6)"),
    "phosphine": _token(r"(?i:phosphine)|PH3|ph3"),
    "TMA": _token(r"(?i:TMAl?|trimethyl[\s_-]*alumini?um|AlMe3|Al2Me6|Al\(CH3\)3|\(CH3\)3Al|Al2\(CH3\)6)"),
}
# Includes common trade names of TMAH (metal-ion-free) and KOH developers.
_AL_ATTACKING_BASE = _token(
    r"(?i:TMAH|tetramethyl[\s_-]*ammonium[\s_-]+hydroxide|KOH|potassium[\s_-]+hydroxide"
    r"|AZ[\s_-]*400K|MIF|MF[\s_-]*3\d\d|CD[\s_-]*26)"
)
_ALUMINUM = _token(r"(?i:Al(?:2O3|Ox)?|alumini?um|alumina)")
_TESE = _token(r"(?i:tellurium|Te(?:[\d._x:-]*Se[\d._x:-]*)?|Se[\d._x:-]*Te[\d._x:O-]*)")
_SEMICONDUCTOR = _token(r"(?i:IGZO|InGaZnO\d?|IZO|ZnO|In2O3|SnO[2x]?|TeO[2x]?|CNTs?)")
_ANODIZE = re.compile(r"anodi[sz]", re.IGNORECASE)
_NOT_ANODIZE = re.compile(r"bus|mask|rinse|strip|clean|inspect|post", re.IGNORECASE)
_BUS = re.compile(r"(?<![A-Za-z])bus(?![A-Za-z])", re.IGNORECASE)
_SEVER = re.compile(r"(?<![A-Za-z])(?:cut|sever|isolat|dice|dicing|scrib|remov)", re.IGNORECASE)
_BACKSIDE = re.compile(r"back[\s_-]*side", re.IGNORECASE)
_EXPOSE = re.compile(r"(?<![A-Za-z])(?:uv|expos|litho|self[\s_-]*align|365|405)", re.IGNORECASE)


def _strings(step: Mapping[str, Any], *keys: str) -> list[str]:
    """Collect the text under ``keys``, accepting either a string or an iterable of them."""
    found: list[str] = []
    for key in keys:
        value = step.get(key)
        if value is None:
            continue
        items = value if isinstance(value, Iterable) and not isinstance(value, (str, bytes)) else [value]
        # NFKC folds subscripts, so "SiH₄" is seen as "SiH4".
        found.extend(unicodedata.normalize("NFKC", str(item)) for item in items)
    return found


def _mentions(pattern: re.Pattern[str], texts: Iterable[str]) -> bool:
    return any(pattern.search(text) for text in texts)


def _is_bus_isolation(step: Mapping[str, Any]) -> bool:
    if "process" in step:
        return step["process"] == "bus_isolation"
    name = str(step.get("name", ""))
    return bool(_BUS.search(name) and _SEVER.search(name))


def _is_anodization(step: Mapping[str, Any]) -> bool:
    if step.get("process") == "anodize" or "anodize_v" in step:
        return True
    name = str(step.get("name", ""))
    return bool(_ANODIZE.search(name) and not _NOT_ANODIZE.search(name))


def _is_backside_exposure(step: Mapping[str, Any]) -> bool:
    if step.get("backside_uv") is True or _mentions(_BACKSIDE, _strings(step, "exposure")):
        return True
    text = " ".join(_strings(step, "name", "process", "description"))
    return bool(_BACKSIDE.search(text) and _EXPOSE.search(text))


def validate_process_traveler(steps: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """Run the ordered chemistry, thermal and electrical-isolation rules on a traveler."""
    errors: list[str] = []
    warnings: list[str] = []
    al_present = tese_present = semiconductor_present = False
    bus_live = bus_cut = False

    steps = list(steps)
    if not steps:
        errors.append("traveler contains no steps")

    for index, step in enumerate(steps, start=1):
        where = f"step {index} ({step.get('name', 'unnamed')})"
        used = _strings(step, "name", "chemicals")
        added = [*used, *_strings(step, "deposits")]
        exposed = _strings(step, "exposed_materials")

        if "chemicals" not in step:
            warnings.append(f"{where}: no chemicals declared; chemistry rules are incomplete")
        for label, pattern in _BANNED.items():
            if _mentions(pattern, [*added, *exposed]):
                errors.append(f"{where}: banned chemical {label}")

        # Wafer state, including whatever this step adds.
        al_present = al_present or _mentions(_ALUMINUM, [*added, *exposed])
        tese_present = tese_present or _mentions(_TESE, [*added, *exposed])

        if _mentions(_AL_ATTACKING_BASE, used):
            # Undeclared exposure is assumed to reach any aluminum already on the wafer.
            if _mentions(_ALUMINUM, exposed) if exposed else al_present:
                errors.append(f"{where}: TMAH/KOH chemistry etches exposed Al/Al2O3")
            else:
                warnings.append(f"{where}: TMAH/KOH is hazardous; confirm no Al/Al2O3 is exposed")

        if _is_bus_isolation(step):
            bus_live, bus_cut = False, True
        elif _is_anodization(step):
            if semiconductor_present:
                errors.append(f"{where}: anodization must precede semiconductor deposition")
            if bus_cut:
                errors.append(f"{where}: anodization after the bus was cut leaves gates unbiased")
            bus_live = True

        if _mentions(_SEMICONDUCTOR, added) or _mentions(_TESE, added):
            if bus_live and not semiconductor_present:
                errors.append(f"{where}: anodization bus not isolated before semiconductor deposition")
            semiconductor_present = True

        temp_c = step.get("temp_c")
        if temp_c is None:
            warnings.append(f"{where}: no temp_c declared; thermal rules are incomplete")
        elif not isinstance(temp_c, (int, float)) or not math.isfinite(temp_c):
            errors.append(f"{where}: temp_c must be a finite number, got {temp_c!r}")
        elif tese_present and temp_c > TESE_MAX_TEMP_C:
            errors.append(f"{where}: {temp_c:g} C exceeds the {TESE_MAX_TEMP_C:g} C limit with Te/TeSe on wafer")

        if tese_present and _is_backside_exposure(step):
            warnings.append(f"{where}: TeSe absorbs 365/405 nm; qualify backside UV or align from the front")

    return {"ok": not errors, "errors": errors, "warnings": warnings}
