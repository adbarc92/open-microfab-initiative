<!-- Verified 2024–2026 Literature & Open-Tool Index | Last Checked: 2027-01-01 -->

# Lane 4 — Open-Source EDA, TFT/Oxide PDKs, Defect-Tolerant P&R and Maskless Lithography

**44 verified resources**, grouped by technical function. Prioritized upstream repositories, official documentation, downloadable design kits and published research.

**Verification scope:** All 12 search queries were used. Resources were checked against accessible source pages, documentation, code or bibliographic records. Software was not locally built or tested.

## 1. Core open ASIC & FPGA place-and-route with custom and defect-aware hooks

### 1.1 ASIC implementation and synthesis

| Title | Verified URL or DOI | Type | Why it matters |
|---|---|---|---|
| OpenROAD | [GitHub](https://github.com/The-OpenROAD-Project/OpenROAD) | Open-source EDA | Programmable physical-design engine covering floorplanning, placement, routing and timing optimization. |
| OpenROAD-flow-scripts | [GitHub](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts) | Implementation flow | Reproducible RTL-to-GDS pipeline with platform configurations and customizable implementation stages. |
| **OpenROAD OpenDB blockage API** | [Official documentation](https://openroad.readthedocs.io/en/latest/main/openroad/odb/README.html) | Tcl API | Converts measured defect rectangles into placement exclusions and layer-specific routing obstructions. |
| OpenLane 2 | [GitHub](https://github.com/efabless/openlane2) | Python EDA framework | Modular flow architecture supports inserting custom defect-processing and verification steps. |
| LibreLane | [GitHub](https://github.com/librelane/librelane) | ASIC flow framework | OpenLane successor providing extensible implementation flows for custom platforms. |
| Yosys | [GitHub](https://github.com/YosysHQ/yosys) | Synthesis framework | Enables technology mapping, custom logic transformations and synthesis against unconventional cell libraries. |

**Important API correction:** Current OpenROAD documentation specifies `create_blockage` and `create_obstruction`. I could not verify the requested names `create_placement_blockage` or `create_routing_blockage` as current OpenDB commands.

### 1.2 FPGA and custom programmable fabrics

| Title | Verified URL or DOI | Type | Why it matters |
|---|---|---|---|
| **nextpnr** | [GitHub](https://github.com/YosysHQ/nextpnr) | FPGA P&R engine | Architecture-independent placement and routing infrastructure suitable for experimental programmable fabrics. |
| nextpnr Python script hooks | [Command implementation](https://raw.githubusercontent.com/YosysHQ/nextpnr/main/common/kernel/command.cc) | Source/API | Verifies the `--pre-place` Python callback executed before placement. |
| nextpnr Generic Architecture | [Documentation](https://raw.githubusercontent.com/YosysHQ/nextpnr/main/docs/generic.md) | Developer guide | Describes programmatic construction of custom FPGA resources and routing graphs. |
| nextpnr Generic Example | [Example script](https://github.com/YosysHQ/nextpnr/blob/main/generic/examples/simple.sh) | Worked example | Provides a starting point for running a custom architecture through nextpnr. |
| **Viaduct** | [Architecture documentation](https://github.com/YosysHQ/nextpnr/blob/main/docs/viaduct.md) | C++ extension API | Supports custom microarchitectures, programmable routing graphs and placement-legality checks. |
| Viaduct Example Architecture | [C++ source](https://raw.githubusercontent.com/YosysHQ/nextpnr/main/generic/viaduct/example/example.cc) | Reference implementation | Demonstrates explicit construction of wires, logic resources and tile connectivity. |
| **Himbächel** | [Architecture documentation](https://raw.githubusercontent.com/YosysHQ/nextpnr/main/docs/himbaechel.md) | Architecture framework | Provides a scalable architecture database approach for larger custom FPGA fabrics. |
| Himbächel Example Generator | [Python source](https://raw.githubusercontent.com/YosysHQ/nextpnr/main/himbaechel/uarch/example/example_arch_gen.py) | Reference implementation | Shows how to generate device architecture data programmatically. |
| F4PGA | [GitHub](https://github.com/chipsalliance/f4pga) | FPGA toolchain | Additional open infrastructure for integrating synthesis, device descriptions and FPGA implementation. |

### 1.3 Layout, verification and circuit simulation

| Title | Verified URL or DOI | Type | Why it matters |
|---|---|---|---|
| **KLayout Python API** | [Python documentation](https://www.klayout.de/doc/programming/python.html) | Scripting API | Enables automated GDS manipulation, hierarchical geometry processing and defect-map overlays through `pya`. |
| KLayout DRC | [Official tutorial](https://www.klayout.de/doc/manual/drc_basic.html) | Tutorial / verification | Supports custom geometric checks for TFT linewidths, spacing, enclosure and layer interactions. |
| Magic VLSI | [GitHub](https://github.com/RTimothyEdwards/magic) | Layout editor | Offers technology-file-driven layout, DRC and extraction infrastructure. |
| Xschem | [GitHub](https://github.com/StefanSchippers/xschem) | Schematic editor | Provides custom device symbols and SPICE netlisting for experimental transistor circuits. |
| ngspice | [Official project](https://ngspice.sourceforge.io/) | Circuit simulator | Open SPICE simulation environment for device characterization and circuit verification. |
| ngspice OSDI / OpenVAF | [Integration documentation](https://ngspice.sourceforge.io/osdi.html) | Compact-model integration | Enables compatible Verilog-A device models to be compiled and loaded into ngspice. |
| gdsfactory | [GitHub](https://github.com/gdsfactory/gdsfactory) | Python layout framework | Supports parameterized devices, reusable layout components, routing and programmable PDK definitions. |

---

## 2. Open-source TFT, IGZO and printed-electronics PDKs and compact models

### 2.1 Actual TFT design kits and device tools

| Title | Verified URL or DOI | Type | Why it matters |
|---|---|---|---|
| **SJTU IGZO-TFT-PDK** | [GitHub](https://github.com/SJTU-YONGFU-RESEARCH-GRP/IGZO-TFT-PDK) | Public PDK repository | Includes IGZO technology LEF, standard-cell layouts, GDS, implementation scripts and physical-verification files. |
| IGZO-TFT-PDK — Thin-Film Flexible Electronics Design Kit, Standard Cell and Design Methodology | [10.1109/OJCAS.2021.3123396](https://doi.org/10.1109/OJCAS.2021.3123396) | IEEE OJCAS, 2021 | Documents the associated TFT cell library, physical-design methodology and technology abstraction. |
| **UCSD IGZO TFT PDK Beta_1** | [UCSD release and download](https://nanofab.ucsd.edu/new-version-of-the-ucsd-igzo-tft-pdk-released/) | Downloadable academic PDK | Independent fabrication-oriented IGZO design kit released through UCSD Nanofabrication. |
| PyTFT | [GitHub](https://github.com/ArpanBiswas99/PyTFT) | Python parameter extraction | Automates fitting measured TFT characteristics to SPICE MOS Level 3 parameters. |
| OxideTFT-Studio | [GitHub](https://github.com/jayjay111452/oxide-tft-simulation) | Device simulator | Explores single-gate, double-gate, source-gated and stacked-buffer oxide TFT structures. |
| Pragmatic FlexIC Platform Gen 3 | [Official design resources](https://www.pragmaticsemi.com/foundry/flexic-platform-gen-3/) | Commercial PDK resources | Provides an industrial reference for flexible mixed-signal ASIC libraries, process rules and device models. |

**Access distinction:** SJTU provides public design files, although its documented flow references commercial EDA tools. UCSD announces a downloadable beta. Pragmatic describes a foundry PDK whose unrestricted public availability was not established.

### 2.2 Compact models and parameter extraction

| Title | Verified URL or DOI | Type | Why it matters |
|---|---|---|---|
| **Model representation in amorphous metal oxide thin-film transistors: a critical review** | [10.1038/s41528-025-00515-3](https://www.nature.com/articles/s41528-025-00515-3) | Review paper, 2025 | Comprehensive comparison of oxide TFT compact-model families, implementation techniques and validation methods. |
| Physical Parameter-Based SPICE Models for InGaZnO Thin-Film Transistors Applicable to Process Optimization and Robust Circuit Design | [10.1109/LED.2011.2172184](https://doi.org/10.1109/LED.2011.2172184) · [PDF](https://silk.kookmin.ac.kr/img_up/shop_pds/kmusilk/contents/myboard/124EDL-Physical_Parameter_Based_SPICE_Mod.pdf) | IEEE Electron Device Letters | Demonstrates physics-based IGZO equations implemented in SPICE through Verilog-A. |
| A Transistor Model for a-IGZO TFT Circuit Design Built upon the RPI-aTFT Model | [10.1109/NEWCAS.2017.8010122](https://doi.org/10.1109/NEWCAS.2017.8010122) | IEEE NEWCAS, 2017 | Adapts the established RPI amorphous TFT model for IGZO circuit simulation. |
| Adaptation and Comparative Analysis of HSPICE Level-61 and Level-62 Model for a-IGZO Thin Film Transistors | [10.1002/jnm.3210](https://doi.org/10.1002/jnm.3210) | Compact-model paper | Evaluates adapting existing SPICE TFT model families to amorphous IGZO devices. |
| VA-Models | [GitHub](https://github.com/dwarning/VA-Models) | Verilog-A model collection | Provides reusable examples of open compact-model packaging, compilation and simulator integration. |

### 2.3 Open silicon PDKs as implementation references

| Title | Verified URL or DOI | Type | Why it matters |
|---|---|---|---|
| SkyWater SKY130 PDK | [GitHub](https://github.com/google/skywater-pdk) | Open silicon PDK | Reference structure for process documentation, cells, device models and physical-design collateral. |
| IHP Open PDK — SG13G2 | [GitHub](https://github.com/IHP-GmbH/IHP-Open-PDK) | Open BiCMOS PDK | Particularly valuable reference for mixed-signal design, model integration and open verification flows. |
| GlobalFoundries GF180MCU PDK | [GitHub](https://github.com/google/gf180mcu-pdk) | Open silicon PDK | Mature-node example for reusable technology definitions, rule organization and standard-cell integration. |

---

## 3. Defect-tolerant chip architectures and adaptive routing literature

### 3.1 Architecture, mapping and defect-aware compilation

| Title | Verified URL or DOI | Type | Why it matters |
|---|---|---|---|
| **A Defect-Tolerant Computer Architecture: Opportunities for Nanotechnology — Heath, Kuekes, Snider and Williams** | [10.1126/science.280.5370.1716](https://doi.org/10.1126/science.280.5370.1716) · [PDF](https://www.dna.caltech.edu/cbsss/pdf/HeathJ/Teramac.pdf) | Science, 1998 | Foundational HP Teramac demonstration of computing reliably on extensively defective programmable hardware. |
| **A Fault-Aware Toolchain Approach for FPGA Fault Tolerance** | [10.1145/2699838](https://doi.org/10.1145/2699838) | ACM TODAES, 2015 | Direct precedent for incorporating manufacturing defects into FPGA implementation tools. |
| CMOS-like Logic in Defective, Nanoscale Crossbars | [10.1088/0957-4484/15/8/003](https://doi.org/10.1088/0957-4484/15/8/003) | Nanotechnology, 2004 | Demonstrates programmable logic and routing assembled from defective crossbar resources. |
| HAFT: A Hybrid FPGA with Amorphous and Fault-Tolerant Architecture | [Stanford PDF](https://www-isl.stanford.edu/groups/elgamal/people/mlin/papers/haft_Lin.pdf) | Architecture paper | Explores amorphous interconnect and fault-tolerant routing in hybrid nanoscale FPGA architectures. |
| Defect-Tolerant Logic Implementation onto Nanocrossbars by Exploiting Mapping and Morphing Simultaneously | [10.1109/ICCAD.2011.6105368](https://doi.org/10.1109/ICCAD.2011.6105368) | IEEE ICCAD, 2011 | Combines physical resource mapping with equivalent logic transformations to improve defect tolerance. |
| Application-Independent Defect-Tolerant Crossbar Nano-Architectures | [10.1145/1233501.1233652](https://doi.org/10.1145/1233501.1233652) | Research paper | Investigates reusable crossbar architectures tolerant of manufacturing defects across applications. |
| **Variation-Aware Global Placement for Improving Timing-Yield of Carbon-Nanotube Field Effect Transistor Circuit** | [10.1145/3175500](https://doi.org/10.1145/3175500) · [University record](https://digitalcommons.mtu.edu/michigantech-p/12574/) | ACM TODAES, 2018 | Incorporates spatially correlated CNT density variation into statistical timing-driven placement. |
| Testing and Fault Tolerance Techniques for Carbon Nanotube-Based FPGAs | [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0167926025001014) | Research paper | Addresses correlated faulty logic blocks, interconnect delay testing and redundant segment repair. |

### 3.2 Open fault-tolerance implementations

| Title | Verified URL or DOI | Type | Why it matters |
|---|---|---|---|
| SpyDrNet-TMR | [GitHub](https://github.com/byuccl/spydrnet-tmr) | FPGA netlist transformation | Automates triple-modular redundancy transformations for programmable designs. |
| Ibex SecureIbex | [GitHub](https://github.com/lowRISC/ibex) · [Architecture documentation](https://ibex-core.readthedocs.io/en/latest/03_reference/security.html) | Open RISC-V RTL | Reference implementation of dual-core lockstep, register-file checking and memory ECC. |

These implementations address redundancy and fault detection. The Teramac and fault-aware toolchain papers are more directly relevant to compiling around permanent fabrication defects.

---

## 4. GDSII-to-DMD exposure and computational lithography open software

### 4.1 Layout parsing, rasterization and field slicing

| Title | Verified URL or DOI | Type | Why it matters |
|---|---|---|---|
| **gdstk** | [GitHub](https://github.com/heitzmann/gdstk) | C++ / Python geometry library | High-performance GDSII and OASIS parsing, polygon operations and exposure-field clipping. |
| gdspy | [GitHub](https://github.com/heitzmann/gdspy) | Python GDSII library | Established layout manipulation library useful for existing mask-generation scripts and prototypes. |
| **KLayout LayoutView raster export** | [API documentation](https://www.klayout.de/doc/code/class_LayoutView.html) | Rendering API | `save_image_with_options` supports explicit output dimensions, target regions and monochrome rendering. |
| KLayout TilingProcessor | [API documentation](https://www.klayout.de/doc/code/class_TilingProcessor.html) | Geometry-processing API | Splits large layouts into independently processed spatial tiles with configurable borders. |

### 4.2 Computational lithography, OPC and inverse lithography

| Title | Verified URL or DOI | Type | Why it matters |
|---|---|---|---|
| **OpenILT** | [GitHub](https://github.com/OpenOPC/OpenILT) | Inverse-lithography framework | Provides open optimization algorithms, lithography simulation and mask-quality evaluation. |
| OpenILT `pylitho` | [Exact simulator source](https://raw.githubusercontent.com/OpenOPC/OpenILT/main/pylitho/exact.py) | PyTorch optical simulator | Implements differentiable lithography simulation suitable for evaluating candidate exposure patterns. |
| OpenILT GLP Rasterizer | [Python source](https://raw.githubusercontent.com/OpenOPC/OpenILT/main/pycommon/glp.py) | Rasterization code | Demonstrates polygon-to-binary-image conversion using OpenCV `fillPoly` with configurable dimensions and offsets. |
| TorchLitho | [GitHub](https://github.com/TorchOPC/TorchLitho) | Computational lithography | Differentiable optical modeling framework for experimenting with lithographic imaging and optimization. |

### 4.3 Actual maskless lithography hardware and control software

| Title | Verified URL or DOI | Type | Why it matters |
|---|---|---|---|
| **Hacker Fab Stepper V2** | [GitHub](https://github.com/hacker-fab/stepper) | Photolithography control software | Existing open implementation for controlling a practical maskless photolithography stepper. |
| Hacker Fab Stepper User Manual | [Operating tutorial](https://github.com/hacker-fab/gitbook/blob/main/standard-operating-procedures/patterning-sop-stepper-v2/stepper-user-manual.md) | Fabrication tutorial | Documents image loading, focusing, exposure positioning and alignment workflows. |
| **openMLA** | [Project and repositories](https://github.com/openMLA) | Open-hardware initiative | Explicitly targets GDSII/DXF pattern conversion, XY-stage stitching and marker-based alignment. |
| openMLA Elegoo Mars 4 DLP Controller | [GitHub](https://github.com/openMLA/elegoo-mars-4-dlp-controller) | Hardware / controller software | Raspberry Pi interface implementing SPI data transfer for the DLPC1438 UV projection controller. |

---

## Recommended starting stack

| Engineering objective | Highest-value existing resource |
|---|---|
| Obtain real TFT physical-design collateral | SJTU IGZO-TFT-PDK + UCSD IGZO PDK |
| Characterize experimental TFTs | PyTFT + ngspice + OpenVAF |
| Compile ASIC layouts around measured defects | OpenROAD + OpenDB blockages |
| Build a programmable defect-tolerant fabric | nextpnr Viaduct → Himbächel |
| Establish the fault-aware compilation methodology | Teramac + Gupte et al. + ICCAD mapping/morphing |
| Generate and verify physical layouts | gdsfactory + KLayout |
| Generate exposure-field bitmaps | gdstk + KLayout TilingProcessor and LayoutView |
| Investigate optical proximity compensation | OpenILT + TorchLitho |
| Integrate physical exposure hardware | Hacker Fab Stepper + openMLA |

## Verification gaps

The following were deliberately excluded as standalone verified implementations:

- **Penn State / AIM-Spice oxide TFT models:** No independently verified, openly downloadable IGZO model source established.
- **TFT-specific defect-aware sea-of-gates P&R:** No exact matching open compiler or confirmed Stanford/MIT/Duke/UCSB publication established within the query budget.
- **openMLA production slicer:** GDS conversion and stitching are documented project objectives. A complete released slicer was not verified.
- **Turnkey GDS-to-DMD pipeline:** The verified components cover geometry processing, rendering, optical simulation and hardware control separately. End-to-end interoperability remains unverified.

**Bottom line:** The strongest reuse opportunity is combining an existing TFT PDK, OpenROAD or nextpnr, KLayout-based exposure-field generation and Hacker Fab hardware control. The principal missing component is the integration layer connecting measured fabrication defects to compilation constraints and calibrated exposure output.
