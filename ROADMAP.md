# Open Microfab Initiative — Roadmap

## v0.1.0 — Verified Pre-Hardware Stack (Complete)
- [x] Master strategy, 3-tier lab blueprints, R&D dossiers, and 446-URL / 84-DOI verified resource library
- [x] `litho_warp`: Binary GDSII I/O (<2 nm round-trip), dual-frequency Moiré sub-20 nm alignment, Brown-Conrady distortion warp, partially coherent Fourier-optics OPC, stepper HAL, OPU Z-focus loop, parametric XY flexure OpenSCAD
- [x] `defect_router`: Spatially correlated `DefectSea`, multiplexed BIST, 2-layer M2/M3/double-via PathFinder router, independent geometry DRC/LVS verifier, 36-gate NAND2 4-bit adder simulator, `nextpnr`/`OpenROAD`/GDS exports
- [x] `oxide_metrology`: Oxide-TFT I–V/TLM/`ngspice` extraction, fail-closed Keithley 2400 / `uSMU` HAL, normal reflectometry + oblique ellipsometry (3–30 nm <0.5 nm), IGZO/TeSe CMOS inverter & 11-stage ring oscillator ODE solver, lock-in IR thermography, fail-closed `BDMADA-Al` ALD sequencer
- [x] `chiplet_foundry`: HF-free/TMA-free/TMAH-free traveler DRC, 8-mask Gen 1 CMOS test coupon `.gds`, SAP Cu plating & 50 Ω microstrip SI, BoW-lite padring/eye/CRC-16 ARQ, 200 W microfluidic cold plate solver + OpenSCAD, 6 cent-verified procurement CSV BOMs
- [x] Unified `open-microfab` CLI (`build-all`, `verify`, `bom`) + 40-test cross-reviewed verification suite + deterministic `artifacts/` bundle

## v0.2.0 — Ecosystem Integrations & Extended Pre-Hardware Simulation (Open for Contributors)
- [ ] KLayout `pya` DRC/LVS deck validating `artifacts/gen1_oxide_cmos_coupon.gds` and `artifacts/adder4_adaptive_routed.gds` in CI
- [ ] OpenVAF / Verilog-A oxide-TFT compact model (interface traps + stretched-exponential bias stress) verified in `ngspice`
- [ ] Multi-defocus process-window OPC (Bossung curve / depth-of-focus optimization)
- [ ] 8-bit defect-tolerant RISC/ALU core routed and simulated on a 94%-yield `DefectSea`
- [ ] KiCad reference schematics/PCBs for the OPU astigmatic focus photodiode amp, 32-pad flying probe card, and RP2350 `BDMADA-Al` ALD valve interlock board

## v0.3.0 — Tier 1 Desk Validation & Real Hardware Drivers (\$2.6k Gate)
- [ ] Live `PyVISA` / serial drivers for Keithley 2400 and Undalogic `uSMU` behind `DualSmuHal`
- [ ] Real measured I–V / TLM datasets from pre-patterned ITO TFT substrates & Tiny Tapeout SKY130 test chips
- [ ] Live `hacker-fab/stepper` hardware adapter streaming `stepper_exposure_job.json`

## v0.4.0 — Sub-500 nm Stepper & 200 W Cold Plate Hardware Qualification
- [ ] Physical CNC/MSLA build and thermal-hydraulic characterization of `microfluidic_coldplate_200w.scad`
- [ ] Physical build of `xy_flexure_mount.scad` + OPU Z-focus loop + Moiré kerf alignment on Hacker Fab V2.1 (target: 10,000-site developed overlay `<500 nm` p99.73)

## v0.5.0 — Gen 1 HF-Free Complementary Oxide CMOS Silicon/Glass Bring-Up
- [ ] Wet-bench anodic $\text{Al}_2\text{O}_3$ qualification (ellipsometry + MIM breakdown + pinhole LIT)
- [ ] First open HF-free/TMA-free <250 °C IGZO nFET + $\text{Te}_{0.8}\text{Se}_{0.2}$ pFET CMOS inverter & 11-stage ring oscillator on `gen1_oxide_cmos_coupon.gds`

## v1.0.0 — Chiplet-First Personal Foundry ("Foundry One" Co-op)
- [ ] 15–25 µm SAP copper RDL interposer integrating catalog WLCSPs + open SKY130/IHP SG13G2 bare dies over BoW-lite links
- [ ] Reproducible co-op runbook, KGD procurement pool, and community-validated open microfoundry kit
