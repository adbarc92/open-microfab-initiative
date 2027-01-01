# Open Microfab Initiative — Engineering Gap Map & Closure Matrix

> **Status (v0.1.0):** All 12 pre-hardware software, CAD, PDK, metrology, and control-plane gaps (**G1–G12**) have verified, cross-reviewed reference implementations under `src/`, `tests/`, and `artifacts/` (`uv run pytest -v` and `uv run open-microfab verify`). Physical lab fabrication and wet-bench qualification are tracked in [ROADMAP.md](ROADMAP.md).

---

## Tier A — Core Software & EDA Gaps (Closed in v0.1.0)

| # | Capability | Baseline Ecosystem | Closed Implementation |
|---|---|---|---|
| **G1** | **Turnkey GDSII-to-DMD Computational Exposure Pipeline** | `gdstk`, `KLayout`, `OpenILT`, `hacker-fab/stepper`, `openMLA` | `src/litho_warp/{gds_io,warp,opc,stepper_hal}.py` — pure-Python binary GDSII I/O (<2 nm round-trip), inverse distortion warp, 2×2 sub-pixel stepping, linear seam feathering, partially coherent Abbe OPC, and `0.54 µm/px` exposure job manifest |
| **G2** | **Sub-500 nm Moiré Kerf Alignment Stack for Hacker Fab V2.1** | `hacker-fab/stepper`, `scikit-image`, 2023–2025 Moiré papers | `src/litho_warp/{moire,stepper_hal}.py` — mirrored 8.0/8.5 µm kerf mark generator/validator, 2D-FFT Hanning heterodyne phase regression (<20 nm error), closed-loop flexure convergence |
| **G3** | **Defect-Tolerant "Probe-and-Reroute" Compiler** | `Yosys`, `nextpnr`, `OpenROAD`, `KLayout` | `src/defect_router/{sea,_pnr,compiler,cpu_sim,gds_export}.py` — 94%-yield `DefectSea`, BIST, PathFinder 2-layer M2/M3/double-via router, independent geometry DRC/LVS verifier, 36-gate NAND2 4-bit adder simulator, `nextpnr`/`OpenROAD`/GDSII exporters |
| **G4** | **Open Oxide-TFT Parameter Extraction & SMU HAL** | `PyTFT`, `PyMeasure`, `QCoDeS`, `uSMU`, `ngspice` | `src/oxide_metrology/{tft_extract,instrument_hal,cmos_sim}.py` — automated $\mu_{\text{lin}}$, $\mu_{\text{sat}}$, $V_{\text{th}}$, $SS$, $D_{it}$, TLM $R_c$ extraction, `ngspice` export, fail-closed Keithley 2400/`uSMU` compliance HAL, IGZO/TeSe inverter & 11-stage ring oscillator ODE solver |

---

## Tier B — Open Hardware & Metrology Reference Designs (Pre-Hardware Ready; Lab Bring-Up Open)

| # | Capability | Baseline Ecosystem | Closed Reference Implementation & Next Physical Step |
|---|---|---|---|
| **G5** | **\$895 Hacker Fab Sub-500 nm Hardware Upgrade Kit** | `OpenFlexure`, Liao *HardwareX*, Hwu DVD/OPU papers | `src/litho_warp/hardware.py` + `artifacts/xy_flexure_mount.scad` + `artifacts/boms/pillar1_sub500nm_upgrade_bom.csv` — OPU astigmatic focus PID, 10k-site overlay Monte Carlo (`450.6 nm` p99.73), parametric 7075-T6 flexure CAD. *Next: CNC machining & 10k-site physical qualification.* |
| **G6** | **Low-Cost Thin-Film Thickness Metrology (3 nm–5 µm)** | `tmm`, `pyElli`, `python-seabreeze` | `src/oxide_metrology/{reflectometry,ellipsometry}.py` — normal-incidence 2×2 Abeles transfer-matrix fitter + oblique-incidence Fresnel ellipsometry recovering `19.5 nm` anodic $\text{Al}_2\text{O}_3$ to `<0.5 nm`. *Next: USB spectrometer & rotating-analyzer bench capture.* |
| **G7** | **Uncooled-IR Lock-In Thermography (LIT)** | `GetThermal`, `ScopeFoundry`, `OpenCV` | `src/oxide_metrology/lockin_ir.py` — quadrature I/Q lock-in demodulation locating sub-noise pinholes/shorts. *Next: Lepton/USB thermal camera sync harness.* |
| **G8** | **32-Pad Multiplexed Wafer BIST Harness** | `GainSec/AutoProber`, `OS4PP`, `SiEPICLab` | `src/defect_router/sea.py` — switch-level 32-pad multiplexed BIST protocol & yield model. *Next: KiCad 32-pad flying probe card PCB.* |
| **G9** | **Non-Pyrophoric `BDMADA-Al` Desktop ALD Controller** | `Lubitz`, `Mpofu`, `Swarup 2025` (`BDMADA-Al`) | `src/oxide_metrology/ald_sequencer.py` — fail-closed valve state machine enforcing purge separation and thermal/pressure envelopes. *Next: RP2350 hardware relay interlock PCB.* |

---

## Tier C — Open Process Flows & Chiplet Ecosystem (Pre-Hardware Ready; Lab Bring-Up Open)

| # | Capability | Baseline Ecosystem | Closed Reference Implementation & Next Physical Step |
|---|---|---|---|
| **G10** | **Unified HF-Free / TMA-Free <250 °C Oxide CMOS PDK** | Individual papers for anodic $\text{Al}_2\text{O}_3$, IGZO, $\text{Te}_{0.8}\text{Se}_{0.2}$ | `src/chiplet_foundry/{oxide_pdk,test_chip_gds}.py` + `artifacts/gen1_oxide_cmos_coupon.gds` — chemical/thermal DRC + 8-mask binary GDSII coupon (anodization bus, 4 Moiré stations, MIMs, TLM, n/pFETs, INV, NAND2, 11-stage ring osc). *Next: first physical exposure & wet-bench bring-up.* |
| **G11** | **Small-Quantity KGD Chiplet & BoW-Lite Interposer** | OCP ODSA BoW 2.0, SKY130, IHP SG13G2, WLCSPs | `src/chiplet_foundry/{sap_interposer,bow_channel,procurement}.py` — Faraday SAP Cu plating, Hammerstad 50 Ω SI, 38-IO BoW-lite padring, causal RLGC eye & CRC-16 ARQ simulator, co-op BOM. *Next: KGD co-op pooling & SAP test coupon.* |
| **G12** | **Sub-\$500 200 W Multi-Die Microfluidic Cold Plate** | `thermal-mcp-server`, copper/MSLA literature | `src/chiplet_foundry/microfluidic_cooler.py` + `artifacts/microfluidic_coldplate_200w.scad` + `artifacts/boms/cooler_200w_bom.csv` — Shah-London laminar solver (`Re = 345.9`, `ΔP = 3.58 kPa`, `R_sys = 0.0806 K/W` ideal) + parametric OpenSCAD. *Next: CNC copper base + MSLA manifold thermal benchmark.* |

---

## Verification & Implementation Matrix

| Subsystem | Modules | Verification |
|---|---|---|
| **Computational Lithography & OPC** | `src/litho_warp/{gds_io,moire,warp,opc,stepper_hal,hardware}.py` | `tests/test_litho_warp.py`, `tests/test_p2_litho_opc.py`, `tests/test_p2_review_regressions.py` |
| **Defect-Tolerant EDA & 4-Bit ALU** | `src/defect_router/{sea,_pnr,compiler,cpu_sim,gds_export}.py` | `tests/test_defect_router.py`, `tests/test_p2_defect_cpu.py`, `tests/test_cross_integration.py` |
| **Oxide Metrology, SMU & CMOS Sim** | `src/oxide_metrology/{tft_extract,instrument_hal,reflectometry,ellipsometry,cmos_sim,lockin_ir,ald_sequencer}.py` | `tests/test_oxide_metrology.py`, `tests/test_p2_oxide_sim.py`, `tests/test_p2_review_regressions.py` |
| **Chiplet PDK, Coupon, BoW & BOMs** | `src/chiplet_foundry/{oxide_pdk,test_chip_gds,sap_interposer,bow_channel,microfluidic_cooler,procurement}.py` | `tests/test_chiplet_foundry.py`, `tests/test_p2_chiplet_tapeout.py`, `tests/test_cross_integration.py` |
| **Unified Pre-Hardware CLI & Bundle** | `src/open_microfab_cli/cli.py` + `artifacts/` | `tests/test_p2_cli_bundle.py`, `uv run open-microfab verify` |
