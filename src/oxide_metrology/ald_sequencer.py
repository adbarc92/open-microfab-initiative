"""Timed software interlocks for a BDMADA-Al / H2O cycle.

Valve state is in memory. Temperature and pressure are supplied readings,
not continuous monitoring or confirmation of physical valve positions.
"""

from math import isfinite
from numbers import Real
from threading import TIMEOUT_MAX, Condition
from time import monotonic


class SafetyInterlockError(RuntimeError):
    """A command or process condition prevents safe sequencing."""


def _reading(value, name):
    if isinstance(value, bool) or not isinstance(value, Real) or not isfinite(value):
        raise SafetyInterlockError(f"Invalid {name}")
    return float(value)


class AldSequencer:
    """One active valve at most, with break-before-make transitions.

    Chemical pulses are restricted to prevalidated cycles. An interrupted
    exposure or purge requires a full timed purge before another cycle.
    """

    def __init__(
        self, min_purge_s=5.0, max_temp_c=285.0, min_temp_c=120.0, max_pressure_torr=5.0
    ):
        self._condition = Condition()
        self._valve = None
        self._running = False
        self._purge_required = False
        self._min_purge = _reading(min_purge_s, "minimum purge")
        self._min_temp = _reading(min_temp_c, "minimum temperature")
        self._max_temp = _reading(max_temp_c, "maximum temperature")
        self._max_pressure = _reading(max_pressure_torr, "maximum pressure")
        if (
            not 0 < self._min_purge <= TIMEOUT_MAX
            or self._min_temp >= self._max_temp
            or self._max_pressure <= 0
        ):
            raise SafetyInterlockError("Invalid interlock limits")

    def all_valves_closed(self) -> bool:
        with self._condition:
            return self._valve is None

    def _close(self):
        self._valve = None
        self._condition.notify_all()

    def set_valves(self, precursor_open=False, oxidant_open=False, purge_open=False):
        """Close immediately or manually open only the purge valve while idle.

        Manual valve commands interrupt a running cycle. Manual purge time
        is never credited toward the required timed purge.
        """
        with self._condition:
            self._close()
            flags = (precursor_open, oxidant_open, purge_open)
            if not all(isinstance(flag, bool) for flag in flags) or sum(flags) > 1:
                raise SafetyInterlockError("Valve commands must be mutually exclusive")
            if precursor_open or oxidant_open:
                raise SafetyInterlockError("Chemical valves require a validated cycle")
            if purge_open:
                if self._running:
                    raise SafetyInterlockError("Cycle interrupted by manual command")
                self._valve = "purge"

    def _step(self, valve, duration):
        if self._valve is not None or (valve != "purge" and self._purge_required):
            raise SafetyInterlockError("Valve conflict or outstanding purge")
        if valve != "purge":
            self._purge_required = True
        self._valve = valve
        try:
            deadline = monotonic() + duration
            while True:
                remaining = deadline - monotonic()
                if remaining <= 0.0:
                    break
                if self._condition.wait_for(self.all_valves_closed, timeout=remaining):
                    raise SafetyInterlockError(f"Interrupted {valve} step")
        finally:
            self._close()
        if valve == "purge":
            self._purge_required = False

    def _sequence(self, steps, readings):
        with self._condition:
            if self._running or self._valve is not None:
                self._close()
                raise SafetyInterlockError("Sequencer was not idle")
            self._running = True
            try:
                if readings is not None:
                    temp = _reading(readings[0], "temperature")
                    pressure = _reading(readings[1], "pressure")
                    if not self._min_temp <= temp <= self._max_temp:
                        raise SafetyInterlockError("Temperature outside limits")
                    if not 0 < pressure <= self._max_pressure:
                        raise SafetyInterlockError("Pressure outside limits")

                # Validate the entire recipe before admitting either chemical.
                recipe = []
                for valve, seconds in steps:
                    duration = _reading(seconds, f"{valve} duration")
                    if not 0 < duration <= TIMEOUT_MAX:
                        raise SafetyInterlockError(f"Invalid {valve} duration")
                    if valve == "purge" and duration < self._min_purge:
                        raise SafetyInterlockError("Purge shorter than minimum")
                    recipe.append((valve, duration))

                log = []
                for valve, duration in recipe:
                    self._step(valve, duration)
                    log.append({"valve": valve, "duration_s": duration})
                return log
            finally:
                self._close()
                self._running = False

    def purge(self, duration_s):
        """Run a timed recovery purge after an interrupted chemical pulse."""
        return self._sequence([("purge", duration_s)], None)

    def run_cycle(
        self, temp_c, pressure_torr, precursor_s, purge1_s, oxidant_s, purge2_s
    ):
        """Block through four timed steps and return the completed step log."""
        return self._sequence(
            [
                ("BDMADA-Al", precursor_s),
                ("purge", purge1_s),
                ("H2O", oxidant_s),
                ("purge", purge2_s),
            ],
            (temp_c, pressure_torr),
        )
