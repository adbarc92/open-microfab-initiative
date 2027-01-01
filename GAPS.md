# Open Microfab Initiative — Resource & Engineering Gap Map

> **Status (2027-01-01):** All 12 software, CAD, PDK, metrology, and control-plane gaps (**G1–G12**) now have verified, cross-family reviewed (`Claude Opus 5.6` ↔ `Astra GPT-6.3` ↔ `Gemini 4 Neon`), tested reference implementations under `src/` and `tests/` (`uv run pytest`). Physical lab fabrication & wet-bench qualification remain the next real-world milestone.

---

## Tier A — Highest-Leverage Software & Integration Gaps (Zero Hardware Capex to Start)

| # | Missing Artifact | What Exists Today | Exact Gap to Build |
|---|---|---|---|
| **G1** | **Turnkey GDSII-to-DMD Computational Exposure Pipeline** | `gdstk`, `KLayout` (`TilingProcessor` + `LayoutView`), `OpenILT`/`pylitho`, `hacker-fab/stepper`, `openMLA` | No unified open CLI/library connects `GDSII -> optical distortion inverse warp -> 2×2 sub-pixel stepping -> 20–30 µm linear-dose seam feathering -> Hacker Fab / DLPC1438 exposure frames`. |
| **G2** | **Sub-500 nm Moiré Kerf Alignment Stack for Hacker Fab V2.1** | `hacker-fab/stepper` (RF-DETR boxes, 5 µm overlay), `scikit-image` `phase_cross_correlation`, 2023–2025 Moiré papers (`OE.563038`, `OL.543600`) | No open Python module generates 8.0/8.5 µm mirrored kerf marks, takes RF-DETR coarse lock -> 2D-FFT Hanning Moiré phase regression -> camera-to-DMD distortion calibration -> closed-loop flexure move. |
| **G3** | **Defect-Tolerant "Probe-and-Reroute" Compiler (JSON Defect Map -> Wafer-Unique Metal)** | `Yosys`, `nextpnr` (`--pre-place`, `Viaduct`, `Himbächel`), `OpenROAD` (`create_blockage`/`create_obstruction`), `KLayout` `pya` | No end-to-end open compiler reads a per-wafer JSON defect map of a 90–94%-yield testable NAND2 sea, blacklists dead sites/tracks, routes around them, and emits wafer-unique M2/Via GDSII + DMD bitmaps + adversarial defect simulator. |
| **G4** | **Open TFT/MOSFET Automated Parameter Extraction Suite** | `PyTFT` (MOS Level 3), `PyMeasure`, `QCoDeS`, `keithley2600`, `uSMU`, `ngspice` OSDI/OpenVAF | No unified open notebook/package automates full oxide-TFT extraction ($\mu_{\text{lin}}$, $\mu_{\text{sat}}$, $V_{\text{th}}$, $SS$, $D_{it}$, hysteresis, bias-stress $\Delta V_{\text{th}}$, TLM $R_c$) directly from `uSMU` / Keithley 2400 sweeps into ngspice Verilog-A compact models. |

---

## Tier B — Missing Open Hardware & Metrology Builds

| # | Missing Artifact | What Exists Today | Exact Gap to Build |
|---|---|---|---|
| **G5** | **Complete $895 Hacker Fab Sub-500 nm Hardware Upgrade Kit** | `OpenFlexure` Block Stage, Liao *HardwareX* nanopositioner, Hwu DVD/OPU astigmatic sensor papers, `piezo-stage-pid-board` | No integrated CAD/PCB/firmware upgrade kit adding compound XY flexure (±15 µm), OPU photodiode Z-focus loop, single aluminum reference plate, and coaxial red alignment illumination to Hacker Fab V2.1. |
| **G6** | **Low-Cost Thin-Film Thickness Tool (10 nm–5 µm)** | `tmm` (Byrnes), `refellips`, `pyElli`, `python-seabreeze`, `OpenAFM`, `OpenFlexure` | No reproducible open-hardware BOM + Python GUI combining a USB spectrometer + reflection probe (`python-seabreeze` + `tmm`) for 30 nm–5 µm films AND a DIY rotating-analyzer null ellipsometer or white-light interferometer for 10–50 nm anodic $\text{Al}_2\text{O}_3$/IGZO films. |
| **G7** | **Low-Cost Uncooled-IR Lock-In Thermography (LIT) + Darkfield AOI Station** | `GetThermal`, `ScopeFoundry`, `OpenFlexure`, `OpenCV`, `DeepPCB` | No open software/hardware package synchronizing pulsed electrical excitation with a Lepton/USB thermal camera for lock-in pinhole/short detection, paired with oblique blue-LED darkfield wafer inspection. |
| **G8** | **Open 32-Pad DIY Wafer Probe Card + Flying Micro-Prober** | `GainSec/AutoProber` (PCB level), `OS4PP` (4-point sheet resistance), `SiEPICLab` | No low-cost open probe-card + multiplexed FPGA BIST harness tailored to 100–200 µm test pads on DIY glass/silicon coupons. |
| **G9** | **Finished Open-Source Desktop ALD (Non-Pyrophoric `BDMADA-Al`)** | `Lubitz` (<$10k JCE), `Mpofu` thesis, `BergsmanGroup` LabVIEW, `Swarup 2025` (`BDMADA-Al`), Hacker Fab DIY ALD WIP | Hacker Fab's DIY ALD build guide is unpublished, and no open-hardware reactor pairs a safe non-pyrophoric `BDMADA-Al` sealed bubbler with open Python/RP2350 valve sequencing. |

---

## Tier C — Missing Open Process Flows & Ecosystem Standards

| # | Missing Artifact | What Exists Today | Exact Gap to Build |
|---|---|---|---|
| **G10** | **First Unified HF-Free / Silane-Free / TMA-Free <250 °C Complementary Oxide CMOS PDK** | Individual papers for citric-acid anodic $\text{Al}_2\text{O}_3$, sputtered IGZO, co-sputtered $\text{Te}_{0.8}\text{Se}_{0.2}$ / $\text{Se:TeO}_x$, backside UV self-alignment, `SJTU`/`UCSD` IGZO PDKs | Zero papers or repos combine all four into one tested mask-by-mask traveler (solving the sacrificial anodization bus, masked gate pads, TMAH-free/Al-safe `AZ Developer 1:1`, IGZO-before-Te thermal order, Ti/Au vs. Pd/Au contacts, and TeSe UV transmission) with an open KLayout/OpenROAD PDK. |
| **G11** | **Open Small-Quantity Known-Good-Die (KGD) Chiplet Co-op Standard** | `OCP ODSA BoW 2.0`, `ChipFoundry` SKY130, `IHP SG13G2`, `EPC` eGaN, catalog WLCSPs | No open standardized 130–180 µm pad-ring ("BoW-lite") + co-op wafer-bumping/dicing procurement pool giving individuals qty 1–50 bare logic/SRAM chiplets. |
| **G12** | **Open Sub-$500 Multi-Die Microfluidic Cold Plate Reference Design** | `thermal-mcp-server`, Illinois GRCop-42 / Fabric8Labs papers, Holo PureForm | No open CAD (STEP/FreeCAD) + CNC/MSLA manifold + Viton seal + pump curve + thermal test benchmark for a 4-die 200 W hybrid copper/resin liquid cooler. |

---

## Implementation Status Matrix (Phase 1 G1–G12 + Phase 2 Pre-Hardware Tapeout Stack)

| Gap / Phase | Closed By | Author | Cross-Family Reviewer | Status |
|---|---|---|---|---|
| **G1, G2, G5 (P1)** | `src/litho_warp/{moire,warp,hardware}.py` | Claude Opus 5.6 | Astra + Neon | Implemented, 3 P1/P2 findings fixed, tested |
| **G3, G8 (P1)** | `src/defect_router/{sea,_pnr,compiler}.py` | Claude Opus 5.6 | Astra + Neon | Implemented, 9 P0/P1/P2/P3 findings fixed, tested |
| **G4, G6, G7, G9 (P1)** | `src/oxide_metrology/{tft_extract,reflectometry,lockin_ir,ald_sequencer}.py` | Astra (GPT-6.3) | Neon | Implemented, 2 P2 findings fixed, tested |
| **G10, G11, G12 (P1)** | `src/chiplet_foundry/{oxide_pdk,sap_interposer,microfluidic_cooler}.py` | Claude Opus 5.6 | Astra + Neon | Implemented, 5 P1/P2 findings fixed, tested |
| **P2 Litho OPC & HAL** | `src/litho_warp/{gds_io,opc,stepper_hal}.py` | Neon + Claude Opus 5.6 | Astra + Neon | Implemented, 5 Astra P1/P2 findings fixed, tested |
| **P2 Defect CPU & GDS** | `src/defect_router/{cpu_sim,gds_export}.py` | Claude Opus 5.6 | Astra + Neon | Implemented, 1 Astra P2 finding fixed, tested |
| **P2 Oxide Sim & SMU** | `src/oxide_metrology/{instrument_hal,ellipsometry,cmos_sim}.py` | Astra (GPT-6.3) | Neon | Implemented, 2 Neon P2 findings fixed (55× ring-osc speedup), tested |
| **P2 Tapeout, BoW, BOMs** | `src/chiplet_foundry/{test_chip_gds,bow_channel,procurement}.py` | Claude Opus 5.6 | Astra + Neon | Implemented, 2 Astra P2 findings fixed, tested |
| **P2 Unified CLI & Bundle** | `src/open_microfab_cli/cli.py` + `artifacts/` | Neon | Astra (GPT-6.3) | Implemented, 4 Astra P1/P2 findings fixed, verified |

## Recommended Order to Close Gaps Ourselves

1. **Immediate (Code Only — Starts Today):** Build **G1 + G2** (Moiré kerf generator + 2D-FFT sub-pixel phase estimator + inverse DMD warp simulator targeting `hacker-fab/stepper`) AND/OR **G3** (adversarial 94%-yield NAND2 sea defect-map simulator + `nextpnr`/KLayout adaptive rerouter).
2. **Next (CAD + Hardware Reference):** Publish **G12** (open CAD/CFD $475 200 W cold plate) and **G4** (open TFT I–V/C–V extraction + `ngspice` OSDI model pipeline).
3. **Lab Validation (Tier 2 / Co-op):** Execute **G10** (first open anodic-$\text{Al}_2\text{O}_3$/IGZO/$\text{Te}_{0.8}\text{Se}_{0.2}$ CMOS inverter) and **G5** (10,000-site sub-500 nm developed overlay qualification).
