import numpy as np
import pytest

from oxide_metrology.ald_sequencer import AldSequencer, SafetyInterlockError
from oxide_metrology.lockin_ir import demodulate_lockin, generate_synthetic_lit_stack
from oxide_metrology.reflectometry import (
    fit_film_thickness,
    simulate_multilayer_reflectance,
)
from oxide_metrology.tft_extract import (
    extract_tft_parameters,
    extract_tlm_contact_resistance,
    generate_ngspice_model,
)


def test_tft_parameter_extraction_and_ngspice_output() -> None:
    rng = np.random.default_rng(11)
    vg = np.linspace(-1.5, 4.0, 221)
    w_um, l_um = 100.0, 10.0
    cox = 0.386e-6  # F/cm^2 (19.5 nm Al2O3)
    mu_true = 12.5
    vth_true = 0.65
    vds_lin, vds_sat = 0.1, 3.0
    ss_true = 0.120  # 120 mV/dec

    # Smooth subthreshold + above-threshold square-law model
    i_off = 1e-12
    sub_lin = i_off + 1e-8 * np.power(10.0, np.clip((vg - vth_true) / ss_true, -12, 0))
    above_lin = mu_true * cox * (w_um / l_um) * np.maximum(vg - vth_true - 0.5 * vds_lin, 0.0) * vds_lin
    id_lin = sub_lin + above_lin + rng.normal(0, 1e-13, size=vg.size)
    id_lin = np.maximum(id_lin, 1e-13)

    sub_sat = i_off + 1e-8 * np.power(10.0, np.clip((vg - vth_true) / ss_true, -12, 0))
    above_sat = 0.5 * mu_true * cox * (w_um / l_um) * np.maximum(vg - vth_true, 0.0) ** 2
    id_sat = np.maximum(sub_sat + above_sat + rng.normal(0, 1e-13, size=vg.size), 1e-13)

    res = extract_tft_parameters(vg, id_lin, id_sat, vds_lin, vds_sat, w_um, l_um, cox)
    assert abs(res["mu_lin_cm2_vs"] - mu_true) / mu_true < 0.12
    assert abs(res["mu_sat_cm2_vs"] - mu_true) / mu_true < 0.12
    assert abs(res["vth_v"] - vth_true) < 0.15
    assert 90.0 <= res["ss_mv_dec"] <= 165.0
    assert res["on_off_ratio"] > 1e6
    assert res["dit_cm2_ev"] > 0.0

    # TLM test: Rc = 15 ohm*mm -> 2*Rc = 300 ohm for W=100um; Rsh = 5000 ohm/sq
    lengths = np.array([5.0, 10.0, 20.0, 40.0, 80.0])
    r_tot = 300.0 + 5000.0 * (lengths / 100.0)
    tlm = extract_tlm_contact_resistance(lengths, r_tot, width_um=100.0)
    assert abs(tlm["rc_ohm_mm"] - 15.0) < 0.2
    assert abs(tlm["rsh_ohm_sq"] - 5000.0) < 5.0
    assert tlm["r2"] > 0.999

    spice = generate_ngspice_model({**res, **tlm}, model_name="IGZO_GEN1", polarity="n")
    assert ".subckt" in spice.lower() and ".model" in spice.lower() and "igzo_gen1" in spice.lower()


def test_transfer_matrix_reflectometry_sub1p5nm_fit() -> None:
    wl = np.linspace(400.0, 850.0, 181)
    true_layers = [(1.98, 22.0), (1.65, 142.5)]  # 22 nm IGZO on 142.5 nm Al2O3 on Si
    r_clean = simulate_multilayer_reflectance(wl, true_layers, n_ambient=1.0, n_substrate=3.85)
    assert np.all((r_clean >= 0.0) & (r_clean <= 1.0))

    rng = np.random.default_rng(77)
    r_noisy = np.clip(r_clean + rng.normal(0.0, 0.004, size=wl.size), 0.0, 1.0)
    template = [(1.98, 22.0), (1.65, 80.0)]
    fit = fit_film_thickness(wl, r_noisy, template, fit_layer_idx=1, bounds_nm=(10.0, 300.0))
    assert abs(fit["thickness_nm"] - 142.5) < 1.5
    assert fit["rmse"] < 0.01


def test_lockin_thermography_sub_noise_pinhole_localization() -> None:
    rng = np.random.default_rng(5)
    frames = generate_synthetic_lit_stack(
        shape=(32, 32),
        n_frames=400,
        fps=20.0,
        f_mod_hz=2.0,
        hotspot_xy=(19, 11),
        signal_mk=12.0,
        noise_mk=45.0,
        phase_rad=0.45,
        rng=rng,
    )
    out = demodulate_lockin(frames, fps=20.0, f_mod_hz=2.0)
    assert out["peak_xy"] == (19, 11)
    assert out["snr"] > 8.0


def test_ald_sequencer_fail_closed_interlocks() -> None:
    seq = AldSequencer(min_purge_s=5.0, max_temp_c=285.0, min_temp_c=120.0, max_pressure_torr=5.0)
    # Valid BDMADA-Al + H2O cycle
    log = seq.run_cycle(temp_c=200.0, pressure_torr=0.8, precursor_s=0.5, purge1_s=6.0, oxidant_s=0.3, purge2_s=6.0)
    assert len(log) == 4
    assert seq.all_valves_closed() is True

    # Fail-closed: simultaneous precursor + oxidant
    with pytest.raises(SafetyInterlockError):
        seq.set_valves(precursor_open=True, oxidant_open=True, purge_open=False)
    assert seq.all_valves_closed() is True

    # Fail-closed: insufficient purge
    with pytest.raises(SafetyInterlockError):
        seq.run_cycle(temp_c=200.0, pressure_torr=0.8, precursor_s=0.5, purge1_s=2.0, oxidant_s=0.3, purge2_s=6.0)
    assert seq.all_valves_closed() is True

    # Fail-closed: temperature out of BDMADA-Al safe window
    with pytest.raises(SafetyInterlockError):
        seq.run_cycle(temp_c=320.0, pressure_torr=0.8, precursor_s=0.5, purge1_s=6.0, oxidant_s=0.3, purge2_s=6.0)
    assert seq.all_valves_closed() is True
