import numpy as np
import pytest

from oxide_metrology.cmos_sim import (
    simulate_cmos_inverter_vtc,
    simulate_ring_oscillator,
)
from oxide_metrology.ellipsometry import (
    fit_ellipsometry_thickness,
    simulate_ellipsometry,
)
from oxide_metrology.instrument_hal import ComplianceError, DualSmuHal


def test_dual_smu_hal_compliance_interlock_and_sweeps() -> None:
    hal = DualSmuHal(v_limit_v=5.0, i_limit_a=0.005, driver="keithley2400")
    cmds = hal.format_voltage_command(channel=1, voltage_v=2.5)
    assert any("SOUR" in c and "2.5" in c for c in cmds)

    # Hard compliance interlock: refuse > v_limit_v
    with pytest.raises(ComplianceError):
        hal.format_voltage_command(channel=1, voltage_v=8.0)

    # Mock IGZO transistor transfer sweep
    def mock_igzo(vg: float, vd: float) -> float:
        return 1e-12 + 0.5 * 12.0 * 0.386e-6 * 10.0 * max(vg - 0.6, 0.0) ** 2 * np.tanh(vd / 0.5)

    vg_grid = np.linspace(-0.5, 3.0, 36)
    sweep = hal.sweep_transfer(vg_grid, vd_v=3.0, device_fn=mock_igzo)
    assert len(sweep["vg_v"]) == 36
    assert sweep["id_a"][-1] > 1e-5
    assert "vg_v,id_a" in sweep["csv"]


def test_oblique_ellipsometry_recovers_ultrathin_19p5nm_al2o3() -> None:
    wl = np.linspace(400.0, 800.0, 81)
    true_layers = [(1.65, 19.5)]  # 19.5 nm anodic Al2O3 on Si
    psi, delta = simulate_ellipsometry(wl, true_layers, angle_deg=70.0, n_ambient=1.0, n_substrate=3.85)
    assert np.all((psi >= 0.0) & (psi <= 90.0))

    rng = np.random.default_rng(19)
    psi_noisy = psi + rng.normal(0.0, 0.04, size=wl.size)
    delta_noisy = delta + rng.normal(0.0, 0.08, size=wl.size)

    fit = fit_ellipsometry_thickness(
        wl, psi_noisy, delta_noisy, [(1.65, 5.0)], fit_layer_idx=0, angle_deg=70.0, bounds_nm=(1.0, 60.0)
    )
    assert abs(fit["thickness_nm"] - 19.5) < 0.5


def test_igzo_tese_cmos_inverter_and_11stage_ring_oscillator() -> None:
    # Realistic Gen 1 anodic-Al2O3 (19.5 nm, Cox=0.386 uF/cm^2) IGZO nFET + Te0.8Se0.2 pFET
    n_params = {"mu_cm2_vs": 10.0, "vth_v": 0.65, "w_um": 80.0, "l_um": 8.0, "cox_f_cm2": 0.386e-6, "ss_mv_dec": 150.0, "rc_ohm_mm": 10.0}
    p_params = {"mu_cm2_vs": 12.0, "vth_v": -0.65, "w_um": 80.0, "l_um": 8.0, "cox_f_cm2": 0.386e-6, "ss_mv_dec": 200.0, "rc_ohm_mm": 15.0}

    vtc = simulate_cmos_inverter_vtc(n_params, p_params, vdd=3.0)
    assert vtc["peak_gain"] >= 10.0
    assert vtc["nm_low_v"] >= 0.6 and vtc["nm_high_v"] >= 0.6
    assert 1.1 <= vtc["vm_v"] <= 1.9
    assert vtc["static_power_w"] < 1e-6  # sub-uW complementary static power

    ro = simulate_ring_oscillator(n_params, p_params, n_stages=11, vdd=3.0, c_load_f=2e-12, t_stop_s=400e-6)
    assert ro["oscillating"] is True
    assert 5_000.0 <= ro["freq_hz"] <= 5_000_000.0  # kHz-to-MHz realistic oxide CMOS band
    assert ro["stage_delay_s"] > 0.0
