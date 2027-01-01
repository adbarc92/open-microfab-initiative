# Changelog

All notable changes to the Open Microfab Initiative are documented in this file.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

## [0.1.0] - 2027-01-01

### Added
- **Engineering Blueprints & Resource Library:** Four full hardware/process/chiplet engineering blueprints (`blueprints/`) and a six-domain verified 2024–2026 resource library (`resources/`, 446 unique URLs, 84 DOIs).
- **`litho_warp`:** Pure-Python IEEE/Calma binary GDSII I/O (`gds_io.py`), dual-frequency heterodyne Moiré sub-20 nm alignment (`moire.py`), Brown-Conrady distortion calibration & inverse warp (`warp.py`), partially coherent Abbe Fourier-optics simulator & grayscale OPC (`opc.py`), closed-loop stepper HAL with UV interlocks & multi-tile exposure job builder (`stepper_hal.py`), OPU Z-focus PID, 10k-site overlay Monte Carlo, and 7075-T6 XY flexure OpenSCAD (`hardware.py`).
- **`defect_router`:** Spatially correlated `DefectSea`, switch-level multiplexed BIST, exact binomial + final-metal yield model (`sea.py`), 2-layer M2/M3/double-via PathFinder router & independent geometry DRC/LVS verifier (`_pnr.py`, `compiler.py`), 36-gate NAND2 4-bit ripple-carry adder + extracted geometry logic simulator (`cpu_sim.py`), and wafer-unique binary GDSII export (`gds_export.py`).
- **`oxide_metrology`:** Oxide-TFT I–V/TLM parameter extraction & `ngspice` export (`tft_extract.py`), fail-closed Keithley 2400 SCPI / `uSMU` compliance HAL (`instrument_hal.py`), normal-incidence Abeles transfer-matrix reflectometry (`reflectometry.py`), oblique-incidence Fresnel ellipsometry (`ellipsometry.py`), IGZO/TeSe CMOS inverter VTC & 11-stage BDF ring oscillator (`cmos_sim.py`), quadrature lock-in IR thermography (`lockin_ir.py`), and fail-closed `BDMADA-Al` ALD valve sequencer (`ald_sequencer.py`).
- **`chiplet_foundry`:** Anodic-$\text{Al}_2\text{O}_3$ calculator & HF/TMA/TMAH/post-TeSe thermal DRC (`oxide_pdk.py`), 8-mask Gen 1 CMOS test coupon `.gds` generator (`test_chip_gds.py`), SAP copper plating & 50 Ω microstrip SI + 38-IO BoW-lite padring (`sap_interposer.py`), causal RLGC BoW-lite eye simulator & CRC-16/CCITT ARQ link (`bow_channel.py`), Shah-London 200 W laminar microfluidic cooler solver & Cu/MSLA OpenSCAD (`microfluidic_cooler.py`), and 6 verified procurement CSV BOMs (`procurement.py`).
- **`open-microfab` CLI & Verified Artifact Bundle:** `open-microfab build-all`, `verify`, and `bom` commands generating deterministic GDSII, SVG, EDA, SPICE, OpenSCAD, stepper job, and CSV BOM artifacts (`artifacts/`).
- **Open-Source Release Infrastructure:** Multi-license structure (`Apache-2.0` + `CERN-OHL-P-2.0` + `CC-BY-4.0`), `SAFETY.md`, `SECURITY.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `ROADMAP.md`, `CITATION.cff`, GitHub Actions cross-OS CI matrix, and issue/PR templates.
