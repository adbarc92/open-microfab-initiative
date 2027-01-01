"""Long-channel complementary TFT inverter and capacitive ring simulation."""

from itertools import pairwise
from operator import index

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar
from scipy.special import expit


def _device(params, polarity):
    mu, width, length, cox, swing, threshold = (
        float(params[key])
        for key in ("mu_cm2_vs", "w_um", "l_um", "cox_f_cm2", "ss_mv_dec", "vth_v")
    )
    rc = float(params.get("rc_ohm_mm", 0))
    if not np.isfinite([mu, width, length, cox, swing, threshold, rc]).all():
        raise ValueError("Nonfinite transistor parameter")
    if min(mu, width, length, cox, swing) <= 0 or rc < 0:
        raise ValueError(
            "Invalid geometry, mobility, capacitance, swing or contact resistance"
        )
    # Each contact is specified in Ω mm, as in extract_tlm_contact_resistance.
    return (
        mu * cox * width / length,
        polarity * threshold,
        2e-3 * swing / np.log(10),
        1000 * rc / width,
    )


class _Inverter:
    """Evaluate n and mirrored p branches together, with optional stage axis."""

    def __init__(self, n_params, p_params, vdd, *, ring=False):
        if not np.isfinite(vdd) or vdd <= 0:
            raise ValueError("Supply must be positive and finite")
        self.vdd = vdd
        params = np.array([_device(n_params, 1), _device(p_params, -1)]).T
        if not np.isfinite(params).all():
            raise ValueError("Device coefficients out of range")
        self.beta, self.vt, self.scale, self.rc = params[..., None] if ring else params
        self.contacts = bool(self.rc.any())

    def evaluate(self, vin, vout, *, derivatives=False):
        # Smooth Shichman-Hodges: subtract reverse from forward square-law
        # current. Squared softplus gives exactly the specified exponential
        # swing in weak inversion and zero net current at zero Vds.
        gate = np.array([vin, self.vdd - vin]) - self.vt
        drain = np.array([vout, self.vdd - vout])
        drop = 0.0
        for _ in range(32):
            # Internal Vgs = Vgs - I*Rc, Vds = Vds - 2*I*Rc.
            x = (gate - drop) / self.scale
            y = (gate - drain + drop) / self.scale
            u = self.scale * np.logaddexp(0, x)
            w = self.scale * np.logaddexp(0, y)
            current = 0.5 * self.beta * (u - w) * (u + w)
            if not self.contacts and not derivatives:
                break
            forward = self.beta * u * expit(x)
            reverse = self.beta * w * expit(y)
            denom = 1 + self.rc * (forward + reverse)
            # Newton on the single, monotone contact-drop equation.
            correction = (self.rc * current - drop) / denom
            if np.max(np.abs(correction)) <= 1e-13:
                break
            drop = drop + correction
        else:
            raise RuntimeError("Contact voltage solve did not converge")
        if derivatives:
            # Differentiate the implicit contact equation as well.
            gm = (forward - reverse) / denom
            gd = reverse / denom
            return current, gm[0] + gm[1], gd[0] + gd[1]
        return current[1] - current[0]


def simulate_cmos_inverter_vtc(n_params, p_params, vdd=3.0, n_points=121) -> dict:
    """Solve DC KCL and extract unity-slope margins and worst rail static power.

    Thresholds use signed Vgs. VOH and VOL are evaluated at VIL and VIH,
    respectively. A curve with no two unity-gain crossings has zero margins.
    """
    model = _Inverter(n_params, p_params, vdd)
    if index(n_points) < 2:
        raise ValueError("Need at least two DC points")

    def output(v):
        return brentq(lambda out: model.evaluate(v, out), 0, vdd, xtol=1e-14)

    vin = np.linspace(0, vdd, n_points)
    vout = np.array([output(v) for v in vin])
    vm = brentq(lambda v: model.evaluate(v, v), 0, vdd)

    def gain(v, out):
        _, gm, gd = model.evaluate(v, out, derivatives=True)
        if gd <= 0:
            raise RuntimeError("Unresolved output conductance")
        return gm / gd

    # Near switching the VTC can be almost vertical. Parameterize by Vout
    # so the gain peak remains resolved independently of the sampling grid.
    def input_at(out):
        return brentq(lambda v: model.evaluate(v, out), 0, vdd, xtol=1e-14)

    peak = minimize_scalar(
        lambda out: -gain(input_at(out), out),
        bounds=(vout[-1], vout[0]),
        method="bounded",
    )
    if not peak.success:
        raise RuntimeError("Could not resolve peak gain")

    def unity(v):
        return gain(v, output(v)) - 1

    low = high = 0.0
    if -peak.fun > 1 and unity(0) < 0 and unity(vdd) < 0:
        center = input_at(peak.x)
        vil = brentq(unity, 0, center)
        vih = brentq(unity, center, vdd)
        low, high = vil - output(vih), output(vil) - vih

    # Use the off device for accuracy when the on device has tiny Vds.
    i0 = model.evaluate(0, vout[0], derivatives=True)[0][0]
    i1 = model.evaluate(vdd, vout[-1], derivatives=True)[0][1]
    return {
        "vin": vin,
        "vout": vout,
        "peak_gain": float(-peak.fun),
        "vm_v": float(vm),
        "nm_low_v": float(low),
        "nm_high_v": float(high),
        "static_power_w": float(vdd * max(i0, i1)),
        "static_power_low_w": float(vdd * i0),
        "static_power_high_w": float(vdd * i1),
    }


def _frequency(t, nodes, vdd):
    """Require repeated, stable 10–90% swings through the end of the trace."""
    wave = nodes[0]
    mid = vdd / 2
    idx = np.flatnonzero((wave[:-1] < mid) & (wave[1:] >= mid))
    if idx.size < 4:
        return 0.0
    idx = idx[-4:]
    crossings = t[idx] + (mid - wave[idx]) * np.diff(t)[idx] / np.diff(wave)[idx]
    periods = np.diff(crossings)
    period = periods.mean()
    if np.ptp(periods) > 0.05 * period or t[-1] - crossings[-1] > 1.05 * period:
        return 0.0
    for start, end in pairwise(idx):
        cycle = nodes[:, start : end + 1]
        if np.any(cycle.min(axis=1) > 0.1 * vdd) or np.any(
            cycle.max(axis=1) < 0.9 * vdd
        ):
            return 0.0
    return float(1 / period)


def simulate_ring_oscillator(
    n_params,
    p_params,
    n_stages=11,
    vdd=3.0,
    c_load_f=2e-12,
    t_stop_s=500e-6,
    *,
    early_stop: bool = True,
) -> dict:
    """Integrate a closed odd-stage ring from alternating rails. v_nodes is stage × time.

    Frequency and stage delay are zero when sustained oscillation is unconfirmed.
    When ``early_stop`` is True, integration stops cleanly once steady-state rail-to-rail
    oscillation is confirmed (after >= 8 full periods), avoiding hundreds of redundant cycles.
    """
    n = index(n_stages)
    if (
        n < 3
        or n % 2 == 0
        or not np.isfinite([c_load_f, t_stop_s]).all()
        or min(c_load_f, t_stop_s) <= 0
    ):
        raise ValueError(
            "Need an odd number of stages >= 3 and positive finite capacitance and duration"
        )
    model = _Inverter(n_params, p_params, vdd, ring=True)
    stages = np.arange(n)
    previous = stages - 1
    mid = 0.5 * vdd

    def rhs(t, nodes):
        return model.evaluate(nodes[previous], nodes) / c_load_f

    def jac(t, nodes):
        _, gm, gd = model.evaluate(nodes[previous], nodes, derivatives=True)
        matrix = np.diag(-gd / c_load_f)
        matrix[stages, previous] = -gm / c_load_f
        return matrix

    events = None
    if early_stop:
        rising_times: list[float] = []
        stop_ready = [False]

        def on_falling_done(t, nodes):
            if not stop_ready[0]:
                return 1.0
            return nodes[0] - mid

        on_falling_done.direction = -1
        on_falling_done.terminal = True

        # Monotonic crossing tracker: stop after 8 rising crossings with stable period
        state = {"last_sign": 1 if (vdd * (stages[0] % 2)) >= mid else -1, "t_prev": 0.0}

        def rhs_tracked(t, nodes):
            sign = 1 if nodes[0] >= mid else -1
            if (
                sign > state["last_sign"]
                and t > state["t_prev"]
                and (not rising_times or t - rising_times[-1] > 1e-12)
            ):
                rising_times.append(t)
                if len(rising_times) >= 8:
                    periods = np.diff(rising_times[-5:])
                    if np.ptp(periods) <= 0.01 * np.mean(periods):
                        stop_ready[0] = True
            state["last_sign"] = sign
            state["t_prev"] = t
            return rhs(t, nodes)

        rhs_fn = rhs_tracked
        events = on_falling_done
    else:
        rhs_fn = rhs

    sol = solve_ivp(
        rhs_fn,
        (0, t_stop_s),
        vdd * (stages % 2),
        method="BDF",
        jac=jac,
        events=events,
        rtol=1e-5,
        atol=vdd * 1e-7,
    )
    if not sol.success or not np.isfinite(sol.y).all():
        raise RuntimeError(f"Ring integration failed: {sol.message}")
    freq = _frequency(sol.t, sol.y, vdd)
    return {
        "oscillating": freq > 0,
        "freq_hz": freq,
        "stage_delay_s": 1 / (2 * n * freq) if freq else 0.0,
        "t_s": sol.t,
        "v_nodes": sol.y,
    }
