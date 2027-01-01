# Lane 3 — Chiplet Foundry: Bare-Die/WLCSP, Open Interconnects, SAP Copper RDL & Microfluidic Cooling

*Verified 2024–2026 Literature & Open-Tool Index | Last Checked: 2027-01-01*

## 1. Open silicon shuttles and bare-die / WLCSP sourcing

### Shuttles and open PDKs

| Title | Verified URL or DOI | Type | Why it matters |
| --- | --- | --- | --- |
| ChipFoundry chipIgnite (SKY130) | https://chipfoundry.io/chipignite | Foundry shuttle offer | $14,950 SKY130 MPW with up to 15 mm² user area, Caravel-class SoC harness, and 100 QFN or all-bare-die. |
| chipIgnite FAQ (bare die, PDK, add-on dice) | https://chipfoundry.io/faqs | Program spec | Confirms SKY130 only today, 100 QFN or bare die in the base price, and +50 bare dice for $3,000. |
| SkyWater SKY130 open PDK | https://github.com/google/skywater-pdk | GitHub repo | Manufacturable 130 nm rules, device models, and open EDA files for the shuttle above. Docs: https://skywater-pdk.readthedocs.io |
| GF180MCU open PDK | https://github.com/google/gf180mcu-pdk | GitHub repo | 180 nm 3.3 V/6 V MCU PDK; Tiny Tapeout also runs `gfmcu180D` shuttles on this node. |
| Tiny Tapeout docs and FAQ | https://tinytapeout.com/faq/ | Docs | Tile size, SKY130/IHP/GF180 shuttles, devkit, and the pointer to the tile calculator on `app.tinytapeout.com`. |
| Tiny Tapeout analog specs | https://tinytapeout.com/specs/analog/ | Design spec | Pad R/C/current limits and tile outlines for SKY130 versus IHP analog submissions. |
| Tiny Tapeout GitHub org | https://github.com/TinyTapeout | GitHub org | Shuttle repos, Verilog/Wokwi/Chisel templates, `tt-support-tools`, and the demo PCB. |
| Tiny Tapeout shuttle index | https://github.com/TinyTapeout/tinytapeout-index | GitHub repo + API | Per-shuttle project index; JSON API at https://index.tinytapeout.com |
| IHP Open Source PDK (SG13G2) | https://github.com/IHP-GmbH/IHP-Open-PDK | GitHub repo | 130 nm SiGe BiCMOS, HBTs to 350/450 GHz fT/fmax, 1.2 V and 3.3 V MOS, open DRC/LVS. Early access, not a production sign-off. |
| IHP open-source enablement | https://www.ihp-microelectronics.com/services/research-and-prototyping-service/open-source-design-enablement | Foundry page | Official process description and how Open-Silicon MPW access is offered. |
| IHP Open MPW services and pricing | https://www.ihp-microelectronics.com/services | Foundry schedule | Lists an open-source SG13G2 CMOS slot (example row: register by 2027-03-29, €2800/mm²) and ~4–6 month cycle times. |
| IHP commercial MPW price list (SG13G2) | https://uxsrv040.ihp-ffo.de/services/research-and-prototyping-service/mpw-prototyping-service/schedule-price-list | Price sheet | SG13G2 at €7300/mm², 10 mm² minimum, and TSV/RDL module availability on May and December tape-ins. |
| IHP `TO_May2025` (testfield T588) | https://github.com/IHP-GmbH/TO_May2025 | GitHub tapeout repo | Finished May 2025 SG13G2 open run: 10 bare dice by default, or QFN / open-cavity QFN, 24–64 pins, with a bonding-plan example. |

### Bare-die portals and prototype dicing

| Title | Verified URL or DOI | Type | Why it matters |
| --- | --- | --- | --- |
| SemiDice bare-die and wafer processing | https://www.semidice.com/die-wafer-services/wafer-processing | Die house | Authorized bare-die source (ADI, onsemi, Wolfspeed and others) that saws to 12 inch, inks, and loads Gel-Pak. Now a Micross subsidiary. |
| SemiDice company portal | https://www.semidice.com/ | Distributor | Line card for active bare die, passives, and hi-rel wafer services. |
| Micross bare-die distribution | https://www.micross.com/die-distribution/onsemi | Distributor portal | Onsemi/Fairchild die, including SiC and GaN samples routed only through Micross. |
| DISCO Europe dicing–grinding service | https://www.dicing-grinding.com/ | Prototype dicing house | Contract saw, grind, and polish for prototype and production wafers on DISCO tools (Kirchheim). |
| DISCO Hi-Tec America KKM service | https://dicing-grinding.discousa.com/ | Prototype dicing house | San Jose cleanroom plus Andover and Durham labs for blade dicing, stealth dicing, and laser ablation. |
| DISCO thin-wafer dicing note | https://www.disco.co.jp/eg/solution/library/dicing/dicing_thin.html | Process note | Blade, machine, and application guidance for finished die at or below 50 µm, including a paid test-cut and dicing service. |
| QP Technologies wafer dicing datasheet | https://www.qptechnologies.com/wp-content/uploads/2021/03/QUIK_DataSheet_WaferDicing_0321-v1.5.pdf | Service datasheet | MPW “pizza” wafers, kerf to 15 µm, backgrind to 75 µm, pick into Gel-Pak or waffle pack. |
| Powatec dicing service | https://www.powatec.com/dicing-service | Service page | DISCO/Accretech saws to 300 mm, die to 100 µm, kerf to 20 µm, bumped wafers, Si/GaN/SiC/glass. |

### WLCSP, eGaN LGA, and reflow

| Title | Verified URL or DOI | Type | Why it matters |
| --- | --- | --- | --- |
| EPC AN009, Assembling eGaN FETs | https://epc-co.com/epc/design-support/application-notes/an009-assemblingeganfets | App note | Solder-mask-defined pads, stencil aperture, flux rinse, and underfill for wafer-level LGA/BGA power dice. |
| EPC How2AppNote 003, manual eGaN assembly | https://epc-co.com/epc/Portals/0/epc/documents/application-notes/How2AppNote003%20Assembly.pdf | Lab procedure | Hand-assembly paste thickness (~100 µm), SAC305 or BiSnAg, orientation dot, and a three-zone reflow sketch. Points back to AN009. |
| TI NanoStar WCSP design, SBVA016 | https://www.ti.com/lit/pdf/sbva016 | App note | NSMD pad and stencil rules for a 170 µm-bump staggered WCSP (one trace per pad, Type 3 or finer no-clean paste). |
| TI WCSP escape routing, SLAAE90 | https://www.ti.com/lit/pdf/slaae90 | App note | How a 1.8 mm DSBGA/WCSP can be routed on a standard PCB with ~0.1 mm traces and without via-in-pad. |
| TI WCSP thermal layout, SLUA802 | https://www.ti.com/lit/pdf/SLUA802 | App note | Measured PCB copper and loop-layout changes that cut WCSP temperature rise on a high-current charger. |
| NXP AN10439 Rev. 8, fan-in and fan-out WLP | https://git.flow3r.garden/card10/hardware/-/raw/9c496647b65c414ac1914e53a10d16507dc4c867/doc/hdi/AN10439.pdf | App note (retrieved copy) | PCB, mount, and rework for NXP WLCSP at 0.50 / 0.40 / 0.35 mm pitch (10 July 2018). Official `nxp.com` PDF path 404’d. |
| NXP AN3846, WLCSP assembly | https://www.nxp.com/docs/en/application-note/AN3846.pdf | App note | Live NXP file. 0.40/0.50 mm pitch, stencil apertures, and an explicit “superseded by AN10439 v.8” banner. |
| NXP AN10365, surface-mount reflow | https://www.nxp.com/documents/application_note/AN10365.pdf | App note | SAC reflow, placement tolerance versus pitch (30 µm at <0.5 mm), and the pointer to the WLP family notes. |
| Renesas WLCSP implementation, R31AN0033EU0101 | https://www.renesas.com/en/document/apn/wlcsp-implementation-guidelines | App note | 0.40 mm pitch, NSMD versus SMD, Type 4 paste, MSL1/260 °C, J-STD-020D profile (20 Jan 2023). |
| ADI AN-617, WLCSP board design | https://www.analog.com/an-617 | App note | Copper pad at ~80% of bump diameter, mask opening = pad + 100 µm, and post-assembly standoff for 150–300 µm balls. |
| Infineon/Cypress AN69061, WLCSP handling | https://www.infineon.com/dgdl/Infineon-AN69061_Design_Manufacturing_and_Handling_Guidelines_for_Infineon_Wafer_Level_Chip_Scale_Packages-ApplicationNotes-v06_00-EN.pdf?fileId=8ac78c8c7cdc391c017d0735852058dd | App note | SAC profile (peak 255±5 °C, 30–90 s above 220 °C), board Tg, and no-clean flux guidance. |
| ST TN0991, EEPROM WLCSP | https://www.mouser.com/pdfdocs/enDM00081490.pdf | Technical note | 5- and 8-bump WLCSP: NSMD pad Ø ≤300 µm (250 µm recommended), ENIG finish, 125 µm stencil, JEDEC reflow. |

## 2. Open chiplet interconnects and RTL

| Title | Verified URL or DOI | Type | Why it matters |
| --- | --- | --- | --- |
| BoW PHY Specification 2.0 (1 Mar 2023) | https://www.opencompute.org/documents/bow-specification-v2-0d-final-pdf | OCP spec PDF | Open parallel die-to-die PHY: 0.75 V, BoW-32 through BoW-512, target <0.25–1 pJ/bit and <2–4 ns without FEC. |
| BoW spec repo | https://github.com/opencomputeproject/ODSA-BoW | GitHub repo | Working drafts and issues. The published HTML (https://opencomputeproject.github.io/ODSA-BoW/bow_specification.html) is still labeled draft 1.9d (2 Jan 2023); use the 2.0 PDF as the release. |
| BoW transaction and link layer, Rev A | https://www.opencompute.org/documents/transaction-and-link-layer-specification-for-bunch-of-wires-bow-interfaces-pdf-pdf | OCP spec PDF | Maps SoC protocols onto BoW slices: transaction layer, link layer, and the link–PHY interface (18 Apr 2023). Landing page: https://www.opencompute.org/chiplets/25/transaction-and-link-layer-specification-for-bunch-of-wires-bow-interfaces |
| BoW Memory Addendum v1.0 | https://www.opencompute.org/documents/bow-memory-addendum-final-pdf/ | OCP spec PDF | Optional memory-traffic additions on top of PHY 2.0 (18 Aug 2025). |
| BoW PHY 2.0 OCP listing | https://www.opencompute.org/marketplace/it-infrastructure/bunch-of-wires-bow-phy-specification-2-0/ | Catalog page | Scope of what 2.0 actually specifies: modes, wire order, electricals, bumps, and conformance. |
| UCIe specifications (1.1 / 2.0 / 3.0) | https://www.uciexpress.org/specifications | Consortium page | 2.0 adds manageability and UCIe-3D (hybrid bond, ~1–25 µm bump pitch). 3.0 adds 48 and 64 GT/s. Full text is request-only. |
| UCIe 3.0 spec request | https://www.uciexpress.org/3-0-spec-download | Request form | The download path linked from the Berkeley RTL README. |
| UCIe 3.0 overview slides | https://www.uciexpress.org/_files/ugd/0c1418_b4744fe368c94e3e9c7eaa13ead632bf.pdf | Consortium slides | Public numbers: 4–64 GT/s, shoreline bandwidth, bump pitch, and pJ/bit targets by packaging class. |
| `ucb-bar/ucie` | https://github.com/ucb-bar/ucie | GitHub RTL | Open Chisel UCIe 3.0 stack: protocol, die-to-die adapter, logical PHY, TileLink register block, and AMS eye models. BSD-3. |
| AIB Specification rev 2.0.3 | https://github.com/chipsalliance/AIB-specification | GitHub spec | CHIPS Alliance AIB. PDF: https://raw.githubusercontent.com/chipsalliance/AIB-specification/master/AIB_Specification%202_0.pdf — Gen2 to 6.4 Gbps, 0.4 V data swing, plus an AIB–UCIe interoperability guide in the same repo. |
| `chipsalliance/aib-phy-hardware` | https://github.com/chipsalliance/aib-phy-hardware | GitHub RTL | AIB 2.0 behavioral RTL (`v2.0/rev1`) and extracted Agilex RTL (`v2.0/rev1.1`), including the MAIB FPGA model. |
| OpenHBI Specification v1.0 | https://www.opencompute.org/documents/odsa-openhbi-v1-0-spec-rc-final-1-pdf | OCP spec PDF | HBM-like DWORD chiplet PHY: 0.2–8 Gbps/pin, ≤0.4 pJ/bit, <4 ns, up to ~2.3 Tbps/mm, 29 Sep 2021. Listing: https://www.opencompute.org/marketplace/it-infrastructure/openhbi-specification/ |

## 3. 10–25 µm SAP RDL and DIY assembly

### SAP / aSAP RDL and photo-polyimide

| Title | Verified URL or DOI | Type | Why it matters |
| --- | --- | --- | --- |
| Fraunhofer IZM, high-density adaptive RDL (SMTA 2024) | https://www.circuitinsight.com/uploads/2/development_high_density_adaptive_redistribution_technology_smta.pdf | Conference paper | DMD maskless lithography (405 nm, 2560×800 mirrors) plus SAP, demonstrated to 3.5 µm L/S on embedded high-I/O modules. Böttcher, Kahle, Landstorfer, Manessis, Ostmann. |
| Fraunhofer IZM, mSAP / SAP / aSAP (IMAPS 2025 slides) | https://imapsource.org/article/151708.pdf | Slides | Process split: mSAP ~15–50 µm, SAP ~8–25 µm on electroless Cu, aSAP 5–10 µm and below on PVD Ti/Cu. Reports 5 µm L/S on embedded 26×18 mm² dice (9152 I/O, 2–6 µm align). |
| Fraunhofer IZM, high-density organic substrates (IMAPS 2024) | https://imapsource.org/article/128332-high-density-organic-substrates-for-chiplet-technologies.pdf | Slides | aSAP flow with laser, photo, or plasma vias; spray resist still yields at 3.5 µm where dry film collapses below 5 µm; seed etch undercut sets the floor. |
| Fraunhofer IZM, semi-additive processing (DE) | https://www.izm.fraunhofer.de/de/arbeitsgruppen-izm/est/hochdichte-verarbeitung-mit-dem-semi-additivverfahren.html | Lab page | aSAP target of 2 µm L/S on panels up to 610×510 mm², with laser and plasma microvias. |
| Fraunhofer IZM, high-density organic substrates (EN) | https://www.izm.fraunhofer.de/en/news_events/trainings-and-workshops/advanced-substrates-beyond-pcb/high-density-organic-substrates.html | Workshop note | Panel aSAP on ABF-class dielectric, PVD seed, electrolytic Cu, aimed at 5 µm then 2 µm L/S. |
| imec, fine-pitch SAP RDL (ECTC 2025) | https://doi.org/10.1109/ECTC51687.2025.00140 | Paper | Working polymer SAP at 1.0 µm L/S and a 1.6 µm via on 1.6 µm RDL. The node below the 10–25 µm band. Record: https://imec-publications.be/entities/publication/ea61221e-927f-4191-9644-6b306ddd9fab |
| HD-4100 series process guide (rev. Sep 2009) | https://web.mit.edu/scholvin/www/nt245/Documents/resists.HD-4100_ProcessGuide.pdf | Process bulletin | Negative solvent-develop PID: spin, softbake, i-line dose, PA-400D/PA-401D develop, cure 375 °C / 60 min. The standard stress-buffer and flip-chip polyimide. |
| HD4100GT developmental bulletin (May 2025) | https://www.hdmicrosystems.com/hubfs/images23/pdf/Product/Experimental_HD4100GT_v1.3_2025_simplified.pdf | Product bulletin | Copy-exact HD-4100 with a less hazardous solvent. Example: 5 µm cured film, 10 µm via, 350 mJ/cm² i-line, 375 °C / 1 h in N₂. Dk 3.2, Df 0.011 at 10 GHz. |
| HD MicroSystems polyimide catalog | https://www.hdmicrosystems.com/products | Product page | HD4100, NMP-free HD7204 (cure 200–300 °C), and low-temp HD7110 for multilayer RDL and wafer warpage. |

### Acid-copper electroplating

| Title | Verified URL or DOI | Type | Why it matters |
| --- | --- | --- | --- |
| MacDermid Alpha acid copper for IC substrates | https://www.macdermidalpha.com/products/circuitry-solutions/ic-substrates/acid-copper-technologies | Process catalog | Systek family for RDL pattern plate, blind-via fill, and through-hole fill, including panel-level packaging. |
| Systek UVF series | https://www.macdermidalpha.com/products/circuitry-solutions/ic-substrates/acid-copper-technologies/systek-uvf-series | Process page | One bath for fine lines plus via fill. UVF 300 claims R < 2 µm and 10–15% trace profile in high-speed plating tools. |
| Systek UVF 200 RDL plating (IMPACT 2022) | https://nexx.semi.asmpt.com/ASM-NEXX/wp-content/uploads/2023/03/IMPACT-2022-US-0016-Feng-Full-Paper.pdf | Paper | Published bath window: 200–240 g/L CuSO₄, 40–120 g/L H₂SO₄, 50 ppm Cl⁻, 1–6 ASD; <2 µm line-to-pad delta down to 9 µm lines. |
| MacDermid through-hole copper fill | https://www.ipc.org/system/files/technical_resource/E38&S09-01%20-%20Jim%20Watkowski.pdf | IPC paper | Two-step acid copper (pulse-reverse bridge, then DC fill). A reported optimum is 240 g/L CuSO₄ and 110 g/L H₂SO₄, with CuSO₄+acid held under 350 g/L. |
| MacDermid any-layer via fill, thin surface Cu | https://www.ipc.org/system/files/technical_resource/E41&S01_02%20-%20Saminda%20Dharmarathna.pdf | IPC paper | DC via fill at ~2.2 ASD, 230–250 g/L CuSO₄, surface copper held to ~12–15 µm so the next SAP layer can start thin. |

### Wire bond, flip-chip, and adaptive patterning

| Title | Verified URL or DOI | Type | Why it matters |
| --- | --- | --- | --- |
| West·Bond 7476E specifications | https://westbond.com/wp-content/uploads/2023/09/7476E-Specifications.pdf | Manufacturer spec | Manual ultrasonic/thermosonic wedge bonder, Al or Au wire 0.7–2.0 mil, 63 kHz K-Sine transducer, convertible clamps. |
| West·Bond 7476E instruction manual (24 Oct 2008) | https://mnil.kaist.ac.kr/wp-content/uploads/2020/03/7476E-Manual.pdf | Manual | Full setup, force, and clamp procedures for the 7476E series. |
| Stanford SNSF 7476E operating note | https://snsf.stanford.edu/facilities/fab/wirebonder | Lab note | How a shared 7476E is actually run: 1 mil Al default, Au on a second head, 30 mm sample holders, heated stage for Au. |
| K&S 4500-series operations manual index | https://device.report/m/8121a9b15f7c5d9c732b86c18435d20835f5342bb01147b5c89042d59f9ea86b.pdf | Manual index | Contents of P/N 94500-000D-000-01 for 4524D/4524AD ball bonders: EFO, capillary, clamp, loop, and maintenance. |
| K&S 4524 rebuilt-bonder brief | https://sunsemi.com/site/ks-4524-wire-bonder/ | Equipment page | Manual/semi-auto Au ball bonder used for hybrids, microwave, and opto; negative EFO and missing-ball detect. Brochure linked from the page. |
| Hybond Model 626 | https://hybond.com/626-multipurpose-digital-thermosonic-bonder/ | Product page | One head for ball, wedge, bump, and peg. 62.5 kHz, 12–250 g, Au ball 0.7–3.0 mil, wedge down to 0.5 mil, stage to 250 °C. |
| Hybond 626 datasheet | https://hybond.com/wp-content/uploads/2023/09/626.pdf | Datasheet | Programmable schedules, electronic ball size to 4× wire diameter, 6.5 in reach. |
| Hybond bonder family | https://hybond.com/wire-bonding/ | Catalog | 626 multipurpose and 676 deep-access wedge, the usual manual pair for a small assembly bench. |
| Deca, Adaptive Patterning design methodologies | https://doi.org/10.1109/ECTC.2016.299 | Paper | Per-die measured shift, then a unique via/RDL: adaptive alignment versus adaptive routing. ECTC 2016. Summary: https://thinkdeca.com/adaptive-patterning-design-methodologies/ |
| Deca, Adaptive Patterning for panelized packaging | https://thinkdeca.com/wp-content/uploads/2013/11/Adaptive-Patterning-For-Panelized-Packaging-IWLPC-2012.pdf | Paper | IWLPC 2012 method and a functional 92-ball, 0.4 mm FOWLP example (die 2.9×4.47 mm). |
| Deca, Adaptive Patterning for the chiplet era | https://thinkdeca.com/ap-chiplet-era/ | Technical article | Progressive adaptive alignment across a multi-RDL stack, plus adaptive metal fill for multi-die fan-out. Bishop, Bartling, Wang. |

## 4. 3D-printed microfluidic cold plates and embedded cooling (2023–2026)

| Title | Verified URL or DOI | Type | Why it matters |
| --- | --- | --- | --- |
| Wu et al., jet-enhanced manifold microchannels | https://doi.org/10.1038/s41928-025-01449-4 | Paper, *Nature Electronics* 8, 810–817 (2025) | Backside-etched three-tier cooler (tapered manifold, microjets, sawtooth channels): 3000 W/cm² at 0.9 W/cm² pump power, single-phase water. Article: https://www.nature.com/articles/s41928-025-01449-4 |
| Microsoft in-chip microfluidics with Corintis | https://news.microsoft.com/source/features/innovation/microfluidics-liquid-cooling-ai-chips/ | Primary disclosure (23 Sep 2025) | Hair-scale channels etched in the silicon backside. Lab result: up to 3× the heat removal of a cold plate and 65% lower GPU silicon temperature rise. AI-routed, leaf-vein layouts from Corintis. |
| Corintis Glacierware | https://arxiv.org/abs/2408.15024 | Preprint | Topology-optimized microfluidic plate versus straight channels: 13% lower temperature rise or 55% lower pressure at fixed flow. DOI 10.48550/arXiv.2408.15024. |
| EPFL POWERlab microfluidic cooling | https://powerlab.epfl.ch/powerlab-cooling.html | Lab page | Origin of Corintis. Points at the monolithic manifold result below. |
| van Erp et al., co-designed manifold microchannels | https://doi.org/10.1038/s41586-020-2666-1 | Paper, *Nature* 585, 211–216 (2020) | Monolithic manifold microchannels in the device wafer: >1.7 kW/cm² at 0.57 W/cm² pumping, COP >10⁴. The baseline the 2025 jet and 3D-printed plates are measured against. |
| EPFL THERMINIC 2025, jet-enhanced manifold microchannels | https://doi.org/10.1109/THERMINIC65879.2025.11216871 | Conference paper | 3D-printed plus microfabricated JMMC, no double-side etch or bond. Optimized layout: −18% junction-to-fluid resistance and −44% temperature gradient versus pin fins. IEEE record: https://ieeexplore.ieee.org/document/11216871 |
| Illinois, topology-optimized pure-Cu cold plate | https://doi.org/10.1016/j.xcrp.2026.103272 | Paper, *Cell Reports Physical Science* 7, 103272 (2026) | Topology optimization printed in pure copper by electrochemical AM (Fabric8Labs, ~30–50 µm). Up to 32% lower thermal resistance and 68% lower pressure drop than rectangular fins. |
| Illinois, GRCop-42 sinusoidal cold plate | https://doi.org/10.1016/bs.aiht.2026.09.001 | Chapter, *Advances in Heat Transfer* (accepted/in press, 2026) | LPBF GRCop-42 monolithic plate, bi-periodic sinusoidal microchannels. Record: https://experts.illinois.edu/en/publications/metal-additive-manufacturing-enables-monolithic-copper-cold-plate/. Rth 0.113–0.137 K/W at 100–600 W; CT within 5%; RTX A4000 junction-to-coolant 0.150 K/W. |
| NASA GRCop-42 thermophysical properties | https://doi.org/10.1016/j.mtcomm.2023.106665 | Paper | Cu–4Cr–2Nb AM alloy data. Thermal conductivity about 15% above GRCop-84, which is why it shows up in printed cold plates. |
| Holo PureForm technology | https://holoam.com/technology | Process brief | DLP slurry print plus MIM sinter. Copper stated at 99.9% purity, features to 50 µm, walls to 100 µm, powder-free internal channels. |
| Holo pure-copper performance note | https://holoam.com/blog/high-purity-drives-high-performance-3d-printed-copper | Technical blog | Published PureForm Cu numbers: ~95% density, ~92% IACS, ~92% of bulk thermal conductivity, features cited to 100 µm. |
| JetCool microconvective cooling | https://jetcool.com/post/jetcool-smartlid-exploring-leading-edge-cooling-for-multi-die-high-tdp-processors/ | Vendor technical post | Direct-to-die microjets, claimed h up to 414 kW/m²K at 2–5 psi, SmartLid thermal resistance to 0.01 K/W by deleting the TIM. White paper gate: https://info.jetcool.com/sustainable-liquid-cooling |
| `thermal-mcp-server` cold-plate calculator | https://github.com/riccardovietri/thermal-mcp-server | Open-source calculator | 1D liquid cold-plate screen: Shah & London rectangular-duct Nu and friction, Dittus–Boelter above transition, fin efficiency, pump power. Reference case is an H100-class plate. |

**Limits.** UCIe 2.0/3.0 full specification text is not public. The BoW HTML on GitHub lags the March 2023 2.0 PDF. The GRCop-42 cold-plate chapter is accepted, not yet an issue page. Wu 2025 and the Microsoft/Corintis demo are etched silicon, not printed copper. JetCool numbers are the vendor’s.
