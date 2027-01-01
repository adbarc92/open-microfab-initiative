# Open Microfab Initiative

[![CI](https://github.com/adbarc92/open-microfab-initiative/actions/workflows/ci.yml/badge.svg)](https://github.com/adbarc92/open-microfab-initiative/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://github.com/adbarc92/open-microfab-initiative/blob/main/pyproject.toml)
[![Code License: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-green.svg)](https://github.com/adbarc92/open-microfab-initiative/blob/main/LICENSES/Apache-2.0.txt)
[![Hardware License: CERN-OHL-P-2.0](https://img.shields.io/badge/hardware-CERN--OHL--P--2.0-orange.svg)](https://github.com/adbarc92/open-microfab-initiative/blob/main/LICENSES/CERN-OHL-P-2.0.txt)
[![Docs License: CC-BY-4.0](https://img.shields.io/badge/docs-CC--BY--4.0-lightgrey.svg)](https://github.com/adbarc92/open-microfab-initiative/blob/main/LICENSES/CC-BY-4.0.txt)

An open-source **computational lithography, defect-tolerant EDA, thin-film metrology, HF-free oxide-CMOS PDK, and chiplet-first personal foundry** stack for decentralized, low-cost chip fabrication.

> [!CAUTION]
> **Read [SAFETY.md](https://github.com/adbarc92/open-microfab-initiative/blob/main/SAFETY.md) before ordering hardware or running wet-bench processes.**
> This process architecture eliminates hydrofluoric acid (HF), pyrophoric TMA, silane, and TMAH by design — enforced in code — but physical builds still involve Class 3B/4 UV light, vacuum/RF sputtering, high-voltage SMUs, and Tellurium/Selenium targets (`0.1 mg/m³` OSHA PEL).

---

## Why This Exists

Conventional monolithic silicon fabrication requires multi-million-dollar cleanrooms and lethal chemistries (HF, silane, pyrophoric TMA). At the same time, purely additive "3D-printed silicon" faces hard physics walls in carrier mobility, dielectric breakdown, and registration.

The **Open Microfab Initiative** bridges that gap with four concrete engineering pillars:

1. **Sub-500 nm Computational Lithography (`litho_warp`)** — Dual-frequency heterodyne Moiré alignment, Brown-Conrady distortion inversion, partially coherent Abbe Fourier-optics OPC, and an \$895 flexure + OPU autofocus upgrade for open DMD steppers (e.g., CMU Hacker Fab V2.1).
2. **Defect-Tolerant "Probe-and-Reroute" EDA (`defect_router`)** — Turns a 90–94%-yield DIY transistor sea into working logic by running multiplexed BIST and emitting wafer-unique final-metal (`M2`/`M3`/double-via) GDSII + `nextpnr`/`OpenROAD` blackouts around every dead site and blocked track.
3. **Unified HF-Free / TMA-Free <250 °C Complementary Oxide CMOS (`oxide_metrology` + `chiplet_foundry`)** — Citric-acid anodic $\text{Al}_2\text{O}_3$ (`19.5 nm` at `15 V`), sputtered IGZO nFET + $\text{Te}_{0.8}\text{Se}_{0.2}$ pFET, automated SMU/ellipsometry/LIT metrology, and a complete 8-mask binary GDSII Gen 1 test coupon.
4. **Chiplet-First Personal Foundry (`chiplet_foundry`)** — Integrates catalog WLCSPs and open-shuttle bare dies (SKY130, IHP SG13G2) on 15–25 µm semi-additive copper (SAP) interposers over BoW-lite channels, cooled by a \$475 200 W hybrid copper/MSLA microfluidic cold plate.

```mermaid
flowchart LR
    GDS["Gen 1 8-Mask GDSII &<br/>4-Bit NAND2 ALU"] --> LITHO["litho_warp<br/>Moiré + Warp + OPC + Stepper HAL"]
    WAFER["94%-Yield Wafer + BIST"] --> EDA["defect_router<br/>Adaptive M2/M3 Reroute & LVS"]
    EDA --> GDS
    FAB["HF-Free Anodic Al2O3 /<br/>IGZO + TeSe CMOS"] --> METRO["oxide_metrology<br/>SMU HAL + Ellipsometry + LIT + ALD"]
    METRO --> SPICE["ngspice Models &<br/>11-Stage Ring Osc"]
    CHIPLETS["WLCSP + SKY130/IHP<br/>Bare Dies"] --> PKG["chiplet_foundry<br/>SAP RDL + BoW-Lite + 200 W Cooler"]
```

---

## Visual Showcase (Generated Live from Code & Binary GDSII)

All figures below are deterministically rendered directly from our Python physics solvers and exported binary `.gds` files via `uv run python scripts/render_showcase.py`:

| Gen 1 8-Mask HF-Free Oxide-CMOS Coupon (`1,293` GDSII Polygons) | 4-Bit NAND2 Adder Routed Around 81 Simulated Wafer Defects |
|---|---|
| ![Gen 1 CMOS Coupon GDSII](https://raw.githubusercontent.com/adbarc92/open-microfab-initiative/main/docs/images/gen1_cmos_coupon_map.svg) | ![Adaptive 4-Bit NAND2 Adder](https://raw.githubusercontent.com/adbarc92/open-microfab-initiative/main/docs/images/adder4_adaptive_routed.svg) |

![Abbe Fourier-Optics Grayscale OPC Before and After](https://raw.githubusercontent.com/adbarc92/open-microfab-initiative/main/docs/images/opc_before_after.svg)

![IGZO/TeSe CMOS Inverter VTC and 11-Stage Ring Oscillator](https://raw.githubusercontent.com/adbarc92/open-microfab-initiative/main/docs/images/cmos_ring_osc_vtc.svg)

---

## Honest Scope: Verified in Code/CI Today vs. Not Yet Lab-Proven

| Subsystem | Verified in Deterministic Code & Cross-OS CI Today (v0.1.0) | Not Yet Physically Fabricated / Seeking Lab Replication |
|---|---|---|
| **Computational Lithography** | Binary GDSII I/O (<2 nm), Moiré sub-20 nm phase recovery, Brown-Conrady inverse warp, Abbe grayscale OPC (`-88.5%` MSE), 10k-site overlay Monte Carlo (`450.6 nm` p99.73), parametric flexure CAD | CNC machining of `xy_flexure_mount.scad`, physical OPU Z-focus loop, and 10,000-site developed-resist overlay qualification on Hacker Fab V2.1 |
| **Defect-Tolerant EDA** | 94%-yield spatially correlated `DefectSea`, BIST, PathFinder M2/M3/double-via router, independent geometry DRC/LVS, extracted 4-bit adder arithmetic, binary GDSII + `nextpnr`/`OpenROAD` export | Live KLayout DRC deck CI, physical 32-pad flying probe card PCB, and real wafer-unique final-metal exposure |
| **HF-Free Oxide CMOS & Metrology** | Chemical/thermal DRC (blocks HF, BOE, TMA, silane, TMAH, >150 °C post-TeSe), oblique ellipsometry (`0.002 nm` fit err on `19.5 nm`), IGZO/TeSe VTC (`NM > 1.0 V`) & `909 kHz` 11-stage RO ODEs, fail-closed SMU & ALD HALs | Physical wet-bench citric-acid anodic $\text{Al}_2\text{O}_3$ breakdown + IGZO/TeSe co-sputtered inverter/ring-oscillator bring-up on `gen1_oxide_cmos_coupon.gds` |
| **Chiplet Packaging & Cooling** | Faraday SAP Cu plating, 50 Ω microstrip SI, causal RLGC BoW-lite eye (`743.9 mV` @ 2 Gbps), CRC-16 ARQ, Shah-London 200 W cooler (`Re=345.9`, `R_sys=0.081 K/W` ideal), cent-verified BOMs | CNC copper cold plate + MSLA manifold $\Delta P / R_\theta$ bench test, SAP Cu test coupon, and Tier 1/2/Co-op hardware procurement |

---

## 60-Second Quickstart (No Hardware Required)

Requires Python `>=3.11` and [`uv`](https://docs.astral.sh/uv/) (pure Python + NumPy + SciPy + NetworkX — zero proprietary EDA tools):

```bash
git clone https://github.com/adbarc92/open-microfab-initiative.git
cd open-microfab-initiative
uv sync --dev

# Run linter, 40-test physics/DRC/LVS suite, and end-to-end sign-off
uv run ruff check src tests examples
uv run pytest -v
uv run open-microfab verify

# Run the 50-line programmatic quickstart
uv run python examples/quickstart_workflow.py

# Regenerate all binary GDSII, SVG, SPICE, OpenSCAD, EDA, and BOM CSV artifacts
uv run open-microfab build-all --out artifacts
```

---

## 1. Hardware Build Tiers & Blueprints (`blueprints/`)

| Tier | Target Capex | Scope | Blueprint & Verified BOM |
|---|---|---|---|
| **Tier 0 — Software / EDA** | **\$0** | Full computational litho, OPC, defect-tolerant ALU routing, CMOS ODE sim, ellipsometry, BoW-lite SI, CAD generation | This repo (`uv run open-microfab build-all`) |
| **Tier 1 — Desk Validation** | **\$2,598** | Tiny Tapeout SKY130 silicon + ULX3S FPGA + Rigol DHO804 + Glasgow + Ossila ITO TFT substrates | [Lab Blueprint](https://github.com/adbarc92/open-microfab-initiative/blob/main/blueprints/01-tier1-tier2-hardware-lab-blueprint.md) · [tier1_desk_bom.csv](https://github.com/adbarc92/open-microfab-initiative/blob/main/artifacts/boms/tier1_desk_bom.csv) |
| **Tier 2 — Personal Microfab** | **\$25k lean / \$35k complete** | Hacker Fab V2.1 + \$895 sub-500 nm upgrade + surplus turbo/RF magnetron + IGZO/TeSe + Keithley 2400 + fume hood | [Lab Blueprint](https://github.com/adbarc92/open-microfab-initiative/blob/main/blueprints/01-tier1-tier2-hardware-lab-blueprint.md) · [tier2_complete_surplus_bom.csv](https://github.com/adbarc92/open-microfab-initiative/blob/main/artifacts/boms/tier2_complete_surplus_bom.csv) |
| **Tier 3 — Co-op "Foundry One"** | **\$60,000** | Shared SAP Cu RDL plating + used K&S 4524AD wire bonder + polyimide/reflow + 200 W microfluidic testbench | [Chiplet Blueprint](https://github.com/adbarc92/open-microfab-initiative/blob/main/blueprints/03-chiplet-first-personal-foundry-blueprint.md) · [coop_foundry_one_bom.csv](https://github.com/adbarc92/open-microfab-initiative/blob/main/artifacts/boms/coop_foundry_one_bom.csv) |

All four strategy and engineering dossiers live in [`blueprints/`](https://github.com/adbarc92/open-microfab-initiative/tree/main/blueprints):
- [00-master-strategy-and-3-tiers.md](https://github.com/adbarc92/open-microfab-initiative/blob/main/blueprints/00-master-strategy-and-3-tiers.md) — 5-pathway physics scorecard & sub-\$50k heterogeneous microfoundry strategy.
- [01-tier1-tier2-hardware-lab-blueprint.md](https://github.com/adbarc92/open-microfab-initiative/blob/main/blueprints/01-tier1-tier2-hardware-lab-blueprint.md) — Part-number BOMs, 12×16 ft 4-zone floorplan, electrical/EHS spec, 90-day commissioning gates.
- [02-open-source-breakthroughs-rd-dossier.md](https://github.com/adbarc92/open-microfab-initiative/blob/main/blueprints/02-open-source-breakthroughs-rd-dossier.md) — \$895 sub-500 nm stepper upgrade, probe-and-reroute yield proofs, unified HF-free oxide CMOS traveler.
- [03-chiplet-first-personal-foundry-blueprint.md](https://github.com/adbarc92/open-microfab-initiative/blob/main/blueprints/03-chiplet-first-personal-foundry-blueprint.md) — Bare-die sourcing, BoW 2.0 vs. UCIe/AIB, SAP Cu RDL 50 Ω SI/PI math, \$475 200 W cooler, co-op build plan.

---

## 2. Verified Literature & Open-Tool Resource Library (`resources/`)

446 unique verified URLs and 84 DOIs organized across six technical domains:

| File | Coverage |
|---|---|
| [01-lithography-optics-alignment-stages.md](https://github.com/adbarc92/open-microfab-initiative/blob/main/resources/01-lithography-optics-alignment-stages.md) | CMU Hacker Fab, `openMLA`, DLP471TP/DLPC1438, Moiré & Fourier alignment, lens warp, OPU autofocus, OpenFlexure stages |
| [02-hf-free-cmos-dielectrics-deposition.md](https://github.com/adbarc92/open-microfab-initiative/blob/main/resources/02-hf-free-cmos-dielectrics-deposition.md) | Citric-acid anodized $\text{Al}_2\text{O}_3$/$\text{Ta}_2\text{O}_5$, `BDMADA-Al` non-pyrophoric ALD, IGZO + Te/TeSe CMOS, Al-safe developers, DIY PVD/sputter |
| [03-chiplets-rdl-packaging-cooling.md](https://github.com/adbarc92/open-microfab-initiative/blob/main/resources/03-chiplets-rdl-packaging-cooling.md) | SKY130, Tiny Tapeout, IHP SG13G2, WLCSP app notes, BoW 2.0 / UCIe / AIB, SAP Cu RDL, wire bonders, microfluidic cooling |
| [04-open-eda-tft-pdks-defect-compilers.md](https://github.com/adbarc92/open-microfab-initiative/blob/main/resources/04-open-eda-tft-pdks-defect-compilers.md) | OpenROAD, OpenLane 2, Yosys, `nextpnr`, KLayout `pya`, `ngspice`/OpenVAF, IGZO PDKs, `PyTFT`, fault-aware P&R, `OpenILT` |
| [05-metrology-probing-smu-inspection.md](https://github.com/adbarc92/open-microfab-initiative/blob/main/resources/05-metrology-probing-smu-inspection.md) | `uSMU`, `PyMeasure`, `QCoDeS`, `OS4PP`, `AutoProber`, `tmm`, `pyElli`, `OpenAFM`, lock-in thermography, darkfield AOI |
| [06-curriculum-cleanroom-wikis-ehs-grants.md](https://github.com/adbarc92/open-microfab-initiative/blob/main/resources/06-curriculum-cleanroom-wikis-ehs-grants.md) | MIT OCW, Stanford EE212, UCSB/SNF/Cornell/Purdue cleanroom wikis, OSHA/NIOSH/NFPA 45 EHS, open-hardware grants |

---

## 3. Executable Python Packages (`src/` + `tests/`)

| Package | Key Capabilities |
|---|---|
| [`src/litho_warp/`](https://github.com/adbarc92/open-microfab-initiative/tree/main/src/litho_warp) | IEEE/Calma binary GDSII I/O (<2 nm round-trip), dual-frequency Moiré sub-20 nm alignment, Brown-Conrady distortion calibration & inverse warp, Abbe Fourier-optics OPC, closed-loop stepper HAL with UV interlocks, OPU Z-focus PID, 10k-site overlay Monte Carlo, 7075-T6 XY flexure OpenSCAD |
| [`src/defect_router/`](https://github.com/adbarc92/open-microfab-initiative/tree/main/src/defect_router) | Spatially correlated `DefectSea`, multiplexed BIST, exact binomial + final-metal yield model, 2-layer M2/M3/double-via PathFinder router, independent geometry DRC/LVS verifier, 36-gate NAND2 4-bit adder + geometry logic simulator, `nextpnr`/`OpenROAD`/binary GDSII exporters |
| [`src/oxide_metrology/`](https://github.com/adbarc92/open-microfab-initiative/tree/main/src/oxide_metrology) | Oxide-TFT I–V/TLM parameter extraction & `ngspice` export, fail-closed Keithley 2400 SCPI / `uSMU` HAL, normal reflectometry + oblique Fresnel ellipsometry (3–30 nm <0.5 nm), IGZO/TeSe CMOS inverter VTC & 11-stage BDF ring oscillator, quadrature lock-in IR thermography, fail-closed `BDMADA-Al` ALD sequencer |
| [`src/chiplet_foundry/`](https://github.com/adbarc92/open-microfab-initiative/tree/main/src/chiplet_foundry) | Anodic-$\text{Al}_2\text{O}_3$ & HF/TMA/TMAH/post-TeSe thermal DRC, 8-mask Gen 1 CMOS GDSII test coupon, SAP Cu plating & 50 Ω microstrip SI, 38-IO BoW-lite padring, causal RLGC eye + CRC-16/CCITT ARQ link, 200 W laminar microfluidic cooler solver + Cu/MSLA OpenSCAD, 6 cent-verified procurement CSV BOMs |
| [`src/open_microfab_cli/`](https://github.com/adbarc92/open-microfab-initiative/tree/main/src/open_microfab_cli) | Unified `open-microfab` CLI (`build-all`, `verify`, `bom`) with shared pre-hardware sign-off gates |

---

## 4. Pre-Generated Tapeout, CAD, SPICE & Procurement Bundle (`artifacts/`)

Every file in [`artifacts/`](https://github.com/adbarc92/open-microfab-initiative/tree/main/artifacts) is deterministically generated and verified by `uv run open-microfab build-all --out artifacts`:

- **Binary GDSII Layouts:** [`gen1_oxide_cmos_coupon.gds`](https://github.com/adbarc92/open-microfab-initiative/blob/main/artifacts/gen1_oxide_cmos_coupon.gds) (1,293 polygons across 8 masks + layer 99 Moiré kerf), [`adder4_adaptive_routed.gds`](https://github.com/adbarc92/open-microfab-initiative/blob/main/artifacts/adder4_adaptive_routed.gds) (+ [`adder4_adaptive_routed.svg`](https://github.com/adbarc92/open-microfab-initiative/blob/main/artifacts/adder4_adaptive_routed.svg))
- **Stepper & EDA Outputs:** [`stepper_exposure_job.json`](https://github.com/adbarc92/open-microfab-initiative/blob/main/artifacts/stepper_exposure_job.json) (`0.54 µm/px` pre-distorted tiles), [`nextpnr_blackout.py`](https://github.com/adbarc92/open-microfab-initiative/blob/main/artifacts/nextpnr_blackout.py), [`openroad_blockages.tcl`](https://github.com/adbarc92/open-microfab-initiative/blob/main/artifacts/openroad_blockages.tcl)
- **SPICE & Parametric OpenSCAD:** [`igzo_gen1.cir`](https://github.com/adbarc92/open-microfab-initiative/blob/main/artifacts/igzo_gen1.cir), [`tese_gen1.cir`](https://github.com/adbarc92/open-microfab-initiative/blob/main/artifacts/tese_gen1.cir), [`xy_flexure_mount.scad`](https://github.com/adbarc92/open-microfab-initiative/blob/main/artifacts/xy_flexure_mount.scad), [`microfluidic_coldplate_200w.scad`](https://github.com/adbarc92/open-microfab-initiative/blob/main/artifacts/microfluidic_coldplate_200w.scad)
- **Procurement CSV BOMs:** [`artifacts/boms/`](https://github.com/adbarc92/open-microfab-initiative/tree/main/artifacts/boms) (6 verified BOMs from \$475 to \$60,000)
- **Sign-Off Report:** [`pre_hardware_readiness_report.json`](https://github.com/adbarc92/open-microfab-initiative/blob/main/artifacts/pre_hardware_readiness_report.json)

---

## 5. Contributing, Roadmap & Governance

This project welcomes software, EDA, compact-modeling, KiCad, and wet-bench contributors while physical hardware financing is staged:

- Start with **[CONTRIBUTING.md](https://github.com/adbarc92/open-microfab-initiative/blob/main/CONTRIBUTING.md)** and **[ROADMAP.md](https://github.com/adbarc92/open-microfab-initiative/blob/main/ROADMAP.md)** for open software & hardware replication tracks.
- Review **[SPECS.md](https://github.com/adbarc92/open-microfab-initiative/blob/main/SPECS.md)**, **[SPECS_P2.md](https://github.com/adbarc92/open-microfab-initiative/blob/main/SPECS_P2.md)**, and **[GAPS.md](https://github.com/adbarc92/open-microfab-initiative/blob/main/GAPS.md)** for module contracts and numerical tolerances.
- Follow **[SAFETY.md](https://github.com/adbarc92/open-microfab-initiative/blob/main/SAFETY.md)**, **[SECURITY.md](https://github.com/adbarc92/open-microfab-initiative/blob/main/SECURITY.md)**, and **[CODE_OF_CONDUCT.md](https://github.com/adbarc92/open-microfab-initiative/blob/main/CODE_OF_CONDUCT.md)**.
- Academic or lab citations: see **[CITATION.cff](https://github.com/adbarc92/open-microfab-initiative/blob/main/CITATION.cff)**.

## License

Multi-licensed for maximum compatibility across code, hardware, and documentation (see [LICENSE](https://github.com/adbarc92/open-microfab-initiative/blob/main/LICENSE)):
- **Software, EDA, PDK, CLI, Tests, & Generated Scripts/Netlists:** [Apache-2.0](https://github.com/adbarc92/open-microfab-initiative/blob/main/LICENSES/Apache-2.0.txt)
- **Open Hardware CAD, GDSII Layouts, Exposure Manifests, & BOMs:** [CERN-OHL-P-2.0](https://github.com/adbarc92/open-microfab-initiative/blob/main/LICENSES/CERN-OHL-P-2.0.txt)
- **Blueprints, Specs, & Documentation:** [CC-BY-4.0](https://github.com/adbarc92/open-microfab-initiative/blob/main/LICENSES/CC-BY-4.0.txt)
