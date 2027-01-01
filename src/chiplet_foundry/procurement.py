"""Procurement-ready CSV bills of materials transcribed from the hardware blueprints.

Sources: blueprint 01 (Tier 1 and Tier 2), 02 (Pillar 1 optics kit), 03 (cooler and co-op).

Part numbers and suppliers appear only where a blueprint names them. Budget allowances and
unselected parts carry ``TBD`` so that nobody orders against an invented part number. Each
BOM is checked to the cent against its blueprint total before anything is written.
"""

from __future__ import annotations

import csv
from decimal import Decimal
from pathlib import Path
from typing import NamedTuple

_HEADER = (
    "subsystem",
    "item",
    "part_number",
    "supplier",
    "qty",
    "unit_cost_usd",
    "ext_cost_usd",
    "notes",
)
_CENT = Decimal("0.01")
_TBD = "TBD"
_ALLOWANCE = "Blueprint engineering allowance; select part and quote before ordering"
_TARGET_COST = "Blueprint target cost; select part and quote before ordering"


class _Line(NamedTuple):
    subsystem: str
    item: str
    part_number: str
    supplier: str
    qty: int
    unit_cost_usd: str  # decimal string, so that extended costs and totals stay exact
    notes: str

    @property
    def ext_cost_usd(self) -> Decimal:
        return self.qty * Decimal(self.unit_cost_usd)


class _Bom(NamedTuple):
    blueprint_total_usd: str
    lines: tuple[_Line, ...]


_TIER1_DESK = (
    _Line("Open-toolchain FPGA", "Radiona ULX3S ECP5 LFE5U-85F board", "CS-ULX3S-03", "Mouser", 1, "253.00",
          "Alternative: ICEBREAKER-V1_1 at $80 (Tier 1 total $2,425)"),
    _Line("Oscilloscope", "Rigol 4-channel 12-bit 70 MHz oscilloscope", "DHO804", "Rigol NA / TEquipment", 1, "459.00",
          "Alternative: Siglent SDS804X HD at about EUR 409 ex VAT"),
    _Line("Logic / protocol analyzer", "1BitSquared Glasgow iCE40HX8K", "GLASGOW-C3", "Mouser", 1, "179.00",
          "Alternative: Saleae Logic 8 at $499"),
    _Line("Soldering", "PINE64 soldering iron", "Pinecil V2", "Amazon / PINE64", 1, "40.00",
          "Keep soldering outside any lithography or clean zone"),
    _Line("3D printing", "Bambu Lab desktop 3D printer", "A1 mini", "Bambu US", 1, "219.00",
          "Fixtures, ducts and holders; keep outside any lithography or clean zone"),
    _Line("130 nm CMOS silicon", "Tiny Tapeout SKY130: 1 digital tile + devkit + shipping", "SKY130 1-tile + devkit",
          "Tiny Tapeout / ChipFoundry", 1, "420.00",
          "EUR 70 tile + EUR 300 devkit + EUR 15 shipping; USD is approximate, recheck exchange rate"),
    _Line("TFT substrates", "Pre-patterned ITO OFET substrates, 50 um channel (100 pcs)", "S161-20", "Ossila", 1,
          "158.00", "Priced as one 100-substrate lot"),
    _Line("Microscopy", "Trinocular boom stereo microscope", "SM-4T class", "AmScope or equivalent", 1, "300.00",
          _ALLOWANCE),
    _Line("Rework and power", "Hot-air rework station", _TBD, _TBD, 1, "120.00", _ALLOWANCE),
    _Line("Rework and power", "Current-limited dual bench PSU", _TBD, _TBD, 1, "160.00", _ALLOWANCE),
    _Line("Bench safety", "Solder fume extractor", _TBD, _TBD, 1, "120.00", _ALLOWANCE),
    _Line("Bench accessories", "Probes and leads", _TBD, _TBD, 1, "100.00", _ALLOWANCE),
    _Line("Bench accessories", "ESD mat and consumables", _TBD, _TBD, 1, "70.00", _ALLOWANCE),
)

_STEPPER_BASE = (
    _Line("Maskless stepper", "TI DLP471TP projector EVM", "DLPDLCR471TPEVM", "Texas Instruments", 1, "999.00",
          "Mouser $1,198.84; DLP4710EVM-LC is not pin-compatible without the Molex 0874381043 LED harness swap"),
    _Line("Maskless stepper", "Lumileds 410 nm UV LED", "L1F3-U400200012000", "DigiKey", 4, "10.50",
          "Four LEDs per stepper"),
    _Line("Maskless stepper", "Basler acA1920-40uc camera", "106910", "Basler", 1, "609.00", "Edmund Optics $699"),
    _Line("Maskless stepper", "10x DIN objective", _TBD, "Edmund Optics", 1, "159.00",
          "Blueprint gives price but no catalog number; take it from the Hacker Fab V2.1 BOM"),
    _Line("Maskless stepper", "Optomechanics set", _TBD, "Thorlabs", 1, "736.52",
          "Multi-part lot; itemize from the Hacker Fab V2.1 BOM before ordering"),
    _Line("Maskless stepper", "Balance of Hacker Fab V2.1 base stepper BOM", _TBD, "Multiple", 1, "469.48",
          "Derived: $3,015 blueprint base BOM less the itemized stepper lines; itemize before ordering"),
)

_OPTICS_UPGRADE = (
    _Line("Stepper calibration and optics", "Chrome calibration target", "R1L3S3P", "Thorlabs", 1, "292.00",
          "Distortion and scale calibration"),
    _Line("Stepper calibration and optics", "20x 0.40 NA objective", "RMS20X", "Thorlabs", 1, "554.00",
          "Defer RMS20X-PF fluorite ($1,568) until 2 um lines resolve routinely"),
    _Line("Stepper controller", "Raspberry Pi Pico 2", "SC1631", "DigiKey", 1, "6.12", "RP2350 controller upgrade"),
    _Line("Stepper controller", "Magnetic encoder", "MT6835", _TBD, 1, "4.88",
          "Blueprint lists about $5; set to $4.88 to match the $857 upgrade subtotal"),
)

_VACUUM_CORE = (
    _Line("Vacuum", "Pfeiffer HiCube 80 turbo pumping station, tested used", "HiCube 80", "eBay (surplus)", 1,
          "3800.00", "Surplus price varies; new HiCube 80 Neo is $9,500 from AJVS"),
    _Line("Vacuum", "Chamber, KF/CF fittings, gate valve, viewport and feedthroughs", _TBD, _TBD, 1, "2500.00",
          _ALLOWANCE),
    _Line("Vacuum", "Full-range vacuum gauge and controller", _TBD, _TBD, 1, "850.00", _ALLOWANCE),
    _Line("Cooling", "Closed-loop water chiller for magnetron and turbo", _TBD, _TBD, 1, "950.00", _ALLOWANCE),
    _Line("Sputtering", "2 in RF magnetron gun and used 13.56 MHz 300 W RF generator with matcher", _TBD,
          "TBD (surplus)", 1, "4100.00", _ALLOWANCE),
    _Line("Process gas", "Alicat BASIS argon mass flow controller", "BC-002L", "Alicat", 1, "405.00",
          "Alternative: used MC-1SLPM-D at $525"),
    _Line("Process gas", "Argon cylinder, regulator and gas lines", _TBD, _TBD, 1, "450.00",
          "Derived: $855 gas subtotal less the $405 MFC; " + _ALLOWANCE),
    _Line("Sputter targets", "IGZO target, 2 in x 1/8 in, Cu-bonded", "TA2406", "MSE Supplies (MSE PRO)", 1, "799.00",
          "Verify 1:1:1 molar ratio on the quote"),
)

_TEST_WAFER = _Line(
    "Substrates", "Conductive Si wafer, 100 mm, 300 nm thermal oxide, 0.001-0.005 ohm cm",
    "Fm300SOonSIBa100D05C1R0001", "MTI", 1, "109.95", "Blueprint gives no wafer count; set quantity before ordering",
)

_TIER2_LEAN = (
    *_STEPPER_BASE,
    *_VACUUM_CORE,
    _TEST_WAFER,
    _Line("Substrates and sources", "Al source, shadow masks, chamber liners and further wafers", _TBD, _TBD, 1,
          "900.05", "Derived: $1,010 subtotal less one test wafer; " + _ALLOWANCE),
    _Line("Electrical test", "Hacker Fab DIY SMU", "DIY SMU", "Self-built (Hacker Fab design)", 1, "800.00",
          "Lean substitute for a used Keithley 2400"),
    _Line("Electrical test", "Probe station, manipulators and shielded cabling", _TBD, _TBD, 1, "450.00", _ALLOWANCE),
    _Line("Clean zone", "HEPA FFU clean hood, amber >500 nm lighting and vibration isolation", _TBD, _TBD, 1, "650.00",
          _ALLOWANCE),
    _Line("Facility", "Shared ducted fume hood and exhaust provision", _TBD, "Host makerspace", 1, "400.00",
          "Requires an existing shared hood; " + _ALLOWANCE),
    _Line("Facility", "Shared electrical circuits, interlocks, wet bench, DI, hotplates and oven", _TBD,
          "Host makerspace / TBD", 1, "1350.00", "Requires existing shared services; " + _ALLOWANCE),
    _Line("EHS", "Initial hazardous-waste pickup contract", _TBD, _TBD, 1, "600.00", _ALLOWANCE),
    _Line("Logistics", "Freight, tax, seals, spares and contingency", _TBD, "Multiple", 1, "2871.00", _ALLOWANCE),
)

_TIER2_SURPLUS = (
    *_STEPPER_BASE,
    *_OPTICS_UPGRADE,
    *_VACUUM_CORE,
    _Line("Sputter targets", "Tellurium target, 2 in x 1/8 in, Cu-bonded", _TBD, "QSAM", 1, "715.00",
          "Unbonded $635; TeSe is quote-only"),
    _TEST_WAFER,
    _Line("Substrates and sources", "Al source, shadow masks, chamber liners and further wafers", _TBD, _TBD, 1,
          "1100.05", "Derived: $1,210 subtotal less one test wafer; " + _ALLOWANCE),
    _Line("Electrical test", "Keithley 2400 SourceMeter, tested used", "2400", "TBD (US surplus)", 1, "3000.00",
          "Low end of the $3,000-$3,900 tested US range"),
    _Line("Electrical test", "Secondary programmable bias channel for gate sweeps", _TBD, _TBD, 1, "300.00",
          "Derived: $3,300 subtotal less the Keithley 2400; one 2400 sweeps only one terminal"),
    _Line("Electrical test", "Probe station, manipulators and shielded cabling", _TBD, _TBD, 1, "950.00", _ALLOWANCE),
    _Line("Clean zone", "HEPA FFU clean hood, amber >500 nm lighting and vibration isolation", _TBD, _TBD, 1, "950.00",
          _ALLOWANCE),
    _Line("Facility", "Ducted 4 ft fume hood and exhaust provision", _TBD, _TBD, 1, "3000.00", _ALLOWANCE),
    _Line("Facility", "Electrical circuits, interlocks, wet bench, DI, hotplates and oven", _TBD, _TBD, 1, "3150.00",
          _ALLOWANCE),
    _Line("EHS", "Initial hazardous-waste pickup contract", _TBD, _TBD, 1, "850.00", _ALLOWANCE),
    _Line("Logistics", "Freight, tax, seals, spares and contingency", _TBD, "Multiple", 1, "3149.00", _ALLOWANCE),
)

_PILLAR1_UPGRADE = (
    _Line("XY fine stage", "Monolithic compound flexure with 2 preloaded fine actuators, +/-15 um travel", _TBD,
          "Self-built (OpenFlexure-class)", 1, "175.00", _TARGET_COST),
    _Line("Z focus loop", "Flexure objective mount with recovered DVD/BD-ROM astigmatic OPU sensor", _TBD,
          "Self-built / salvage", 1, "65.00", "Close the Z loop optically; " + _TARGET_COST),
    _Line("Rigid reference", "Aluminum optical reference plate, steel supports and elastomer isolation feet", _TBD,
          _TBD, 1, "120.00", "Replaces the PLA column; " + _TARGET_COST),
    _Line("Coaxial alignment", "Non-exposing red LED, dichroic, filters and polarization control", _TBD, _TBD, 1,
          "85.00", _TARGET_COST),
    _Line("Calibration artifact", "Chrome-on-glass coordinate grid and reference gratings", _TBD, _TBD, 1, "150.00",
          _TARGET_COST),
    _Line("Higher-NA objective", "Used 0.45 NA objective transmitting 405-410 nm", _TBD, "TBD (surplus)", 1, "180.00",
          "Qualify overlay at 0.25 NA first; " + _TARGET_COST),
    _Line("Electronics and enclosure", "Temperature sensors, draft shield, low-noise drivers, photodiode amp and ADC",
          _TBD, _TBD, 1, "120.00", _TARGET_COST),
)

_COOLER_200W = (
    _Line("Cold plate", "Machined or skived pure copper microchannel cold plate", _TBD, "TBD (machine shop)", 1,
          "150.00", "4 zones x 24 channels, 200 um wide x 1.0 mm deep, 0.5 mm base; " + _TARGET_COST),
    _Line("Manifold", "MSLA resin jet/plenum manifold and Viton O-rings", _TBD, "Self-printed / TBD", 1, "40.00",
          "No resin in the heat-conduction path; " + _TARGET_COST),
    _Line("Pump", "PWM centrifugal pump", _TBD, _TBD, 1, "80.00",
          "Needs 1,200 mL/min at 15-30 kPa loop drop; " + _TARGET_COST),
    _Line("Heat rejection", "Radiator and fans", _TBD, _TBD, 1, "85.00",
          "No aluminum anywhere in the copper loop; " + _TARGET_COST),
    _Line("Coolant loop", "Tubing, 50 um inline filter and reservoir", _TBD, _TBD, 1, "55.00",
          "Use corrosion-inhibited coolant; " + _TARGET_COST),
    _Line("Thermal interface and sensing", "TIM, sensors and compliant mounts", _TBD, _TBD, 1, "65.00",
          "30 um TIM at 5 W/m-K; include flow/temperature cutoff; " + _TARGET_COST),
)

_COOP_FOUNDRY_ONE = (
    _Line("Lithography and sputter", "Hacker Fab stepper and sputter RDL upgrades", _TBD, "Multiple", 1, "6000.00",
          "Assumes existing Tier 2 stepper and sputter access; " + _ALLOWANCE),
    _Line("Wire bonding", "Kulicke & Soffa ball bonder, used", "4524AD", "TBD (surplus)", 1, "10000.00",
          "Used range $5,600-$15,000; alternative West Bond 7476E at $13,000-$17,500"),
    _Line("Copper plating", "SAP acid-Cu tank, rectifiers, wet bench, ventilation and waste handling", _TBD, _TBD, 1,
          "9000.00", _ALLOWANCE),
    _Line("Lamination and cure", "Dry-film laminator, plasma cleaner, polyimide cure oven and reflow", _TBD, _TBD, 1,
          "6000.00", _ALLOWANCE),
    _Line("Assembly and inspection", "Optical die placement and inspection microscope", _TBD, _TBD, 1, "6000.00",
          "Defer the EUR 20k flip-chip bonder until Gen 2; " + _ALLOWANCE),
    _Line("Metrology", "Profilometer and cross-section preparation", _TBD, _TBD, 1, "4000.00", _ALLOWANCE),
    _Line("Electrical test", "Used high-bandwidth scope / TDR access and test fixtures", _TBD, "TBD (surplus)", 1,
          "8000.00", _ALLOWANCE),
    _Line("Cooling", "Cooling fabrication and instrumentation", _TBD, _TBD, 1, "3000.00", _ALLOWANCE),
    _Line("Consumables", "Consumables and contingency", _TBD, "Multiple", 1, "8000.00", _ALLOWANCE),
)

_BOMS: dict[str, _Bom] = {
    "tier1_desk_bom.csv": _Bom("2598.00", _TIER1_DESK),
    "tier2_lean_shared_bom.csv": _Bom("25000.00", _TIER2_LEAN),
    "tier2_complete_surplus_bom.csv": _Bom("35000.00", _TIER2_SURPLUS),
    "pillar1_sub500nm_upgrade_bom.csv": _Bom("895.00", _PILLAR1_UPGRADE),
    "cooler_200w_bom.csv": _Bom("475.00", _COOLER_200W),
    "coop_foundry_one_bom.csv": _Bom("60000.00", _COOP_FOUNDRY_ONE),
}


def _verify_bom(name: str, bom: _Bom) -> None:
    for line in bom.lines:
        unit_cost = Decimal(line.unit_cost_usd)
        if line.qty <= 0 or not unit_cost.is_finite() or unit_cost <= 0:
            raise ValueError(f"{name}: {line.item!r} needs a positive quantity and finite positive unit cost")
        if unit_cost != unit_cost.quantize(_CENT):
            raise ValueError(f"{name}: {line.item!r} unit cost must be in whole cents")
    total = sum((line.ext_cost_usd for line in bom.lines), Decimal(0))
    if total != Decimal(bom.blueprint_total_usd):
        raise ValueError(f"{name}: lines total ${total}, blueprint total is ${bom.blueprint_total_usd}")


def export_all_boms_csv(output_dir: str | Path) -> list[str]:
    """Write all six blueprint BOMs as UTF-8 CSV files and return their sorted paths.

    Creates ``output_dir`` if needed and overwrites BOM files of the same name. Raises
    ``ValueError`` before writing anything if a BOM does not match its blueprint total.
    """
    for name, bom in _BOMS.items():
        _verify_bom(name, bom)

    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for name, bom in _BOMS.items():
        path = out / name
        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh, lineterminator="\n")
            writer.writerow(_HEADER)
            for line in bom.lines:
                writer.writerow(
                    (
                        line.subsystem,
                        line.item,
                        line.part_number,
                        line.supplier,
                        line.qty,
                        f"{Decimal(line.unit_cost_usd):.2f}",
                        f"{line.ext_cost_usd:.2f}",
                        line.notes,
                    )
                )
        written.append(str(path))
    return sorted(written)
