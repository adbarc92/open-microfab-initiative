# Open Microfab Initiative — Decentralized Chip Printing & Personal Foundry Knowledge Base

Complete architectural blueprints, verified 2024–2026 resource library (harvested across **Grok 4.7** and **Astra / GPT-6.3**), and prioritized gap map for building sovereign, low-cost, decentralized chip fabrication and chiplet integration.

---

## 1. Strategic & Engineering Blueprints (`blueprints/`)

| File | Scope |
|---|---|
| [00-master-strategy-and-3-tiers.md](blueprints/00-master-strategy-and-3-tiers.md) | Master 2026 frontier audit, 5-pathway physics scorecard, winning sub-$50k Open Heterogeneous Microfoundry architecture, and 3 consumer setup tiers. |
| [01-tier1-tier2-hardware-lab-blueprint.md](blueprints/01-tier1-tier2-hardware-lab-blueprint.md) | **#1 Buildable Lab Kit:** Verified 2025–2026 part-number BOMs (Tier 1 `$2,598`; Tier 2 `$25k` lean shared / `$35k` complete surplus), 12×16 ft 4-zone floorplan, electrical/ventilation/EHS spec, and 90-day Go/No-Go commissioning roadmap. |
| [02-open-source-breakthroughs-rd-dossier.md](blueprints/02-open-source-breakthroughs-rd-dossier.md) | **#2 Core R&D Breakthroughs:** Deep specs & red-teams for (a) $895 sub-500 nm Moiré/warp upgrade for Hacker Fab V2.1, (b) defect-tolerant probe-and-reroute adaptive final-metal compiler, and (c) unified HF-free/TMA-free <250 °C complementary oxide CMOS. |
| [03-chiplet-first-personal-foundry-blueprint.md](blueprints/03-chiplet-first-personal-foundry-blueprint.md) | **#3 Chiplet-First Personal Foundry:** WLCSP + shuttle bare-die sourcing, OCP ODSA BoW 2.0 vs. UCIe/AIB, 15–25 µm semi-additive copper (SAP) RDL traveler + 50 Ω SI/PI math, $475 200 W microfluidic cooler, and 6-month `$60k` co-op "Foundry One" build. |

---

## 2. Verified Cutting-Edge Resource Library (`resources/`)

Every URL, GitHub/Codeberg/GitLab repository, DOI, manual, and standard below was live-verified during our 6-lane cross-family harvest:

| File | Domain | Harvested By |
|---|---|---|
| [01-lithography-optics-alignment-stages.md](resources/01-lithography-optics-alignment-stages.md) | All CMU Hacker Fab repos, `openMLA`/`faos-MLA`, Huygens/Breaking Taps/Zeloof, DLPC1438/471TP, Moiré & sub-pixel Fourier alignment, lens warp, MLA150/Visitech/Deca, OPU autofocus, OpenFlexure & Liao *HardwareX* stages. | Grok 4.7 |
| [02-hf-free-cmos-dielectrics-deposition.md](resources/02-hf-free-cmos-dielectrics-deposition.md) | Citric-acid anodized $\text{Al}_2\text{O}_3$/$\text{Ta}_2\text{O}_5$, DUV/combustion sol-gel, `BDMADA-Al` non-pyrophoric ALD, DIY ALD builds, IGZO + Te/TeSe/Se:TeOx/SnOx/a-$\text{TeO}_3$ CMOS, backside UV self-alignment, printed CNT/Flex-RV/implosion/FEBID/AS-ALD, MicroChemicals Al-safe developer PDFs, Lesker & DIY sputter/PVD guides. | Grok 4.7 |
| [03-chiplets-rdl-packaging-cooling.md](resources/03-chiplets-rdl-packaging-cooling.md) | ChipFoundry SKY130, Tiny Tapeout, IHP SG13G2, SemiDice/Micross/DISCO dicing, EPC/TI/NXP/Renesas/ADI/ST WLCSP app notes, BoW 2.0, UCIe 3.0/`ucb-bar/ucie`, AIB 2.0, OpenHBI, Fraunhofer IZM SAP/aSAP, HD-4100GT polyimide, MacDermid acid-Cu baths, West Bond/K&S/Hybond manuals, Deca Adaptive Patterning, Wu 2025/Corintis/Fabric8Labs/GRCop-42/Holo/JetCool & `thermal-mcp-server`. | Grok 4.7 |
| [04-open-eda-tft-pdks-defect-compilers.md](resources/04-open-eda-tft-pdks-defect-compilers.md) | OpenROAD (`create_blockage`/`create_obstruction`), OpenLane 2, LibreLane, Yosys, `nextpnr` (`--pre-place`, `Viaduct`, `Himbächel`), KLayout `pya`/`TilingProcessor`, Magic, Xschem, ngspice OSDI/OpenVAF, `gdsfactory`, SJTU & UCSD IGZO PDKs, `PyTFT`, `OxideTFT-Studio`, 2025 oxide-TFT compact-model review, Teramac & fault-aware P&R literature, `gdstk`, `OpenILT`/`pylitho`, `TorchLitho`. | Astra (GPT-6.3) |
| [05-metrology-probing-smu-inspection.md](resources/05-metrology-probing-smu-inspection.md) | `uSMU`, `PyMeasure`, `QCoDeS`, `keithley2600`, `PyVISA`, `ScopeFoundry`, `OS4PP`, `SiEPICLab`, `GainSec/AutoProber`, `OpenFlexure`, `wafer_map`, `Semi-ATE/STDF`, `tmm`, `refellips`, `pyElli`, `python-seabreeze`, `OpenAFM`, `SurfaceTopography`, `TopoStats`, machine-vision darkfield lighting, `DeepPCB`, `GetThermal`. | Astra (GPT-6.3) |
| [06-curriculum-cleanroom-wikis-ehs-grants.md](resources/06-curriculum-cleanroom-wikis-ehs-grants.md) | MIT OCW (`6.152J`, `6.012`, `6.774`), Stanford EE212, CMU Hacker Fab, Purdue ECE 695Q, nanoHUB, Franssila/Plummer/Jaeger/Madou/Sze, UCSB/Stanford SNF/Cornell CNF/Purdue BNC/UC Davis/UCSD Nano3/USC cleanroom wikis, OSHA 1910.1450/Table Z-1/NIOSH/ANSI Z9.5/NFPA 45, Hacker Fab Discord, FOSSi, Tiny Tapeout, NanoKnow external cleanroom directory, NLnet & open-hardware grants. | Astra (GPT-6.3) |

---

## 3. Executable Reference Stack (`src/` + `tests/` — Phase 1 + Phase 2 Pre-Hardware Stack)

Run the full verified test & lint suite or regenerate the complete pre-hardware tapeout, EDA, CAD, SPICE, and procurement bundle:

```bash
uv run ruff check src tests
uv run pytest -v
uv run open-microfab build-all --out artifacts
uv run open-microfab verify
```

| Package | Closes | Key Modules |
|---|---|---|
| `src/litho_warp/` | G1, G2, G5 | `gds_io.py` (IEEE/Calma binary GDSII reader/writer, <2 nm round-trip), `moire.py` (dual-frequency heterodyne sub-20 nm alignment), `warp.py` (Brown-Conrady distortion fit/inversion, 2×2 sub-pixel passes, linear seam feather), `opc.py` (partially coherent Abbe Fourier-optics simulator & grayscale inverse lithography), `stepper_hal.py` (Hacker Fab closed-loop flexure/UV-interlock HAL & multi-tile warped job builder), `hardware.py` (OPU Z-focus PID, 10k-site Monte Carlo budget, $895 BOM, flexure OpenSCAD) |
| `src/defect_router/` | G3, G8 | `sea.py` (spatially correlated `DefectSea`, switch-level multiplexed BIST, exact binomial + final-metal yield model), `_pnr.py` & `compiler.py` (PathFinder rip-up 2-layer M2/M3/double-via router, independent geometry DRC/LVS verifier, `nextpnr`/`OpenROAD`/SVG exporters), `cpu_sim.py` (36-gate pure-NAND2 4-bit ripple-carry adder, geometry-extracted logic simulator, Monte Carlo routed yield), `gds_export.py` (wafer-unique binary GDSII export with wafer-map compatibility checks) |
| `src/oxide_metrology/` | G4, G6, G7, G9 | `tft_extract.py` (oxide-TFT mobility/$V_{\text{th}}$/SS/$D_{it}$/TLM + `ngspice` generator), `instrument_hal.py` (fail-closed Keithley 2400 SCPI / `uSMU` compliance HAL & transfer/output sweeps), `reflectometry.py` (normal-incidence 2×2 Abeles transfer-matrix fitter), `ellipsometry.py` (oblique-incidence Fresnel transfer-matrix fitter recovering 3–30 nm films to <0.5 nm), `cmos_sim.py` (smooth Shichman-Hodges IGZO/TeSe CMOS inverter VTC + 11-stage BDF ring oscillator), `lockin_ir.py` (quadrature I/Q lock-in thermography), `ald_sequencer.py` (fail-closed `BDMADA-Al` + $\text{H}_2\text{O}$ valve interlocks) |
| `src/chiplet_foundry/` | G10, G11, G12 | `oxide_pdk.py` (1.3 nm/V anodic $\text{Al}_2\text{O}_3$ + HF/TMA/TMAH/post-TeSe thermal DRC + 8-mask Gen 1 traveler), `test_chip_gds.py` (8-mask Gen 1 HF-free CMOS test coupon `.gds` with perimeter anodization bus, 4 mirrored Moiré stations, MIMs, TLM ladders, n/pFETs, INV, NAND2, 11-stage ring osc), `sap_interposer.py` (Faraday Cu plating, Hammerstad 50 Ω microstrip SI, 38-IO BoW-lite padring), `bow_channel.py` (causal RLGC/skin-effect/bond-inductance eye simulator + CRC-16/CCITT ARQ link), `microfluidic_cooler.py` (Shah-London 200 W laminar solver + parametric Cu/MSLA OpenSCAD), `procurement.py` (6 cent-verified procurement CSV BOMs) |
| `src/open_microfab_cli/` | Unified CLI | `cli.py` (`open-microfab build-all`, `verify`, `bom`) — builds and round-trip-verifies the entire pre-hardware artifact bundle under `artifacts/` |

---

## 4. Generated Pre-Hardware Tapeout, CAD, SPICE & Procurement Bundle (`artifacts/`)

Generated deterministically by `uv run open-microfab build-all --out artifacts`:

- **Binary GDSII Tapeout Files:** `artifacts/gen1_oxide_cmos_coupon.gds` (8-mask Gen 1 CMOS coupon + layer 99 Moiré marks), `artifacts/adder4_adaptive_routed.gds` (+ `adder4_adaptive_routed.svg`)
- **Stepper & EDA Outputs:** `artifacts/stepper_exposure_job.json` (0.54 µm/px pre-distorted, seam-feathered tiles), `artifacts/nextpnr_blackout.py`, `artifacts/openroad_blockages.tcl`
- **SPICE Compact Models & Parametric OpenSCAD:** `artifacts/igzo_gen1.cir`, `artifacts/tese_gen1.cir`, `artifacts/xy_flexure_mount.scad`, `artifacts/microfluidic_coldplate_200w.scad`
- **Verified Procurement BOMs (`artifacts/boms/`):** `tier1_desk_bom.csv` (\$2,598), `tier2_lean_shared_bom.csv` (\$25,000), `tier2_complete_surplus_bom.csv` (\$35,000), `pillar1_sub500nm_upgrade_bom.csv` (\$895), `cooler_200w_bom.csv` (\$475), `coop_foundry_one_bom.csv` (\$60,000)
- **Sign-Off Report:** `artifacts/pre_hardware_readiness_report.json`

See [SPECS.md](SPECS.md), [SPECS_P2.md](SPECS_P2.md), and [GAPS.md](GAPS.md) for full contracts and cross-model review audit trail.
