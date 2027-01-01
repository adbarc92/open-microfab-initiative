"""Offline voltage-source command plans and compliance-checked TFT sweeps."""

import csv
from dataclasses import dataclass
from io import StringIO
from math import isfinite
from numbers import Integral, Real

import numpy as np


class ComplianceError(RuntimeError):
    """A bias, limit or measured current cannot be certified safe."""


def _checked(value, limit, name):
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ComplianceError(f"{name} must be a real scalar")
    try:
        value = float(value)
    except (OverflowError, ValueError) as exc:
        raise ComplianceError(f"Invalid {name}") from exc
    if not isfinite(value) or abs(value) > limit:
        raise ComplianceError(f"{name} outside ±{limit}: {value}")
    return value


@dataclass(frozen=True, slots=True)
class DualSmuHal:
    """Two independent single-channel instruments, gate (1) and drain (2).

    The transport must route each plan to its selected instrument. Plans
    configure a disabled source and never turn on a physical output. Sweeps
    use only a mock device_fn(Vg, Vd) returning signed drain current in A.
    """

    v_limit_v: float = 10.0
    i_limit_a: float = 0.01
    driver: str = "keithley2400"

    def __post_init__(self):
        driver = self.driver.casefold()
        if driver not in ("keithley2400", "usmu"):
            raise ValueError("Unknown SMU driver")
        # Also enforce the instrument envelope if user limits are looser.
        usmu = driver == "usmu"
        v = min(
            _checked(self.v_limit_v, float("inf"), "V limit"), 5.0 if usmu else 210.0
        )
        i = min(
            _checked(self.i_limit_a, float("inf"), "A limit"), 0.05 if usmu else 1.05
        )
        if v <= 0 or i <= 0 or (not usmu and i < 1e-9):
            raise ComplianceError("Invalid voltage or current limit")
        object.__setattr__(self, "driver", driver)
        object.__setattr__(self, "v_limit_v", v)
        object.__setattr__(self, "i_limit_a", i)

    def _voltage(self, value):
        v = _checked(value, self.v_limit_v, "Voltage (V)")
        if self.driver == "keithley2400" and abs(v) > 21 and self.i_limit_a > 0.105:
            raise ComplianceError("2400 high voltage range requires ≤105 mA compliance")
        return v

    def format_voltage_command(self, channel: int, voltage_v: float) -> list[str]:
        """Return SCPI messages or LF-terminated Undalogic µSMU frames."""
        if (
            isinstance(channel, bool)
            or not isinstance(channel, Integral)
            or channel not in (1, 2)
        ):
            raise ValueError("Select instrument 1 or 2")
        v = self._voltage(voltage_v)
        if self.driver == "usmu":
            # Both serial ports address CH1. CUR is in mA, VOL is in V.
            return ["CH1:DIS\n", f"CH1:CUR {1000 * self.i_limit_a}\n", f"CH1:VOL {v}\n"]
        return [
            ":OUTP OFF",
            ":SOUR:FUNC VOLT",
            ":SOUR:VOLT:MODE FIX",
            ":SENS:FUNC 'CURR'",
            ":SENS:CURR:RANG:AUTO ON",
            f":SENS:CURR:PROT {self.i_limit_a}",
            f":SOUR:VOLT:RANG {max(0.2, abs(v))}",
            f":SOUR:VOLT:LEV {v}",
        ]

    def _sweep(self, vg_list, vd_list, device_fn, *, transfer):
        # Materialize and preflight BOTH axes before the first backend call.
        vg = np.array([self._voltage(v) for v in vg_list])
        vd = np.array([self._voltage(v) for v in vd_list])
        if not vg.size or not vd.size:
            raise ValueError("Empty sweep axis")
        outer, inner = (vd, vg) if transfer else (vg, vd)
        current = np.empty((outer.size, inner.size))
        stream = StringIO()
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            ("vg_v", "id_a", "vd_v") if transfer else ("vg_v", "vd_v", "id_a")
        )
        for row, fixed in enumerate(outer):
            for col, swept in enumerate(inner):
                g, d = (swept, fixed) if transfer else (fixed, swept)
                amps = _checked(device_fn(float(g), float(d)), self.i_limit_a, "Id (A)")
                current[row, col] = amps
                writer.writerow((g, amps, d) if transfer else (g, d, amps))
        return {"vg_v": vg, "vd_v": vd, "id_a": current, "csv": stream.getvalue()}

    def sweep_transfer(self, vg_list, vd_v, device_fn) -> dict:
        """Sweep Vg per Vd. Scalar Vd yields one vector, multiple Vd yield rows."""
        scalar = np.isscalar(vd_v)
        result = self._sweep(
            vg_list, [vd_v] if scalar else vd_v, device_fn, transfer=True
        )
        if scalar:
            result["vd_v"] = float(result["vd_v"][0])
            result["id_a"] = result["id_a"][0]
        return result

    def sweep_output(self, vd_list, vg_list, device_fn) -> dict:
        """Sweep Vd per Vg. Id rows index the gate axis, columns the drain."""
        return self._sweep(vg_list, vd_list, device_fn, transfer=False)
