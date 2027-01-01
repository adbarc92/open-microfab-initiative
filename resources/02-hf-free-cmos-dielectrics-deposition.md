# Lane 2 — HF-Free Low-Temp CMOS, Anodic/Non-Pyrophoric Dielectrics, Printed Semis & DIY Sputter

*Verified 2024–2026 Literature & Open-Tool Index | Last Checked: 2027-01-01*

## 1. Anodic and non-pyrophoric gate dielectrics

### Citric-acid and borate barrier anodization (Al / Ta / Ti)

**One-Volt IGZO Thin-Film Transistors With Ultra-Thin, Solution-Processed AlxOy Gate Dielectric** | https://doi.org/10.1109/LED.2018.2798061 | Paper (Cai et al., IEEE EDL 2018) | Room-temperature 1 mM citric-acid anodization of Al at 2.3 V gives ~3 nm AlxOy, ~1000 nF/cm², and 1 V IGZO TFTs with SS down to 68 mV/dec.

**Ultra-thin anodized aluminium dielectric films: the effect of citric acid concentration and low-voltage electronic applications** | https://doi.org/10.1088/1361-6528/ab7fd1 | Paper (Sagar et al., Nanotechnology 2020) | Barrier Al2O3 grown in 0.1–1000 mM citric acid stays stoichiometric and pinhole-free; open PDF at https://research.manchester.ac.uk/files/161312336/Ultra_thin_anodized_aluminium_dielectric_films_the_effect_of_citric_acid_concentration_and_low_voltage_electronic_applications.pdf.

**Application of high-k gate dielectric multilayer Al2O3/TiO2/Al2O3 anodized film in IGZO thin-film transistors** | https://doi.org/10.1007/s10854-025-15496-2 | Paper (Xiao et al., J. Mater. Sci.: Mater. Electron. 2025) | Sputtered then anodized Al2O3/TiO2/Al2O3 (5 nm TiO2) raises IGZO on/off to 1.58×10⁹ and drops SS to 0.15 V/dec versus single-layer anodic alumina.

**Anodic Oxide Films as a Gate Dielectric for a Thin Film Transistor** | https://doi.org/10.1149/1.2054918 | Paper (Ozawa et al., J. Electrochem. Soc. 1994) | Maps barrier anodization of Al, Al–Ta, and Al–Ti in citrate, phosphate, and ammonium-tetraborate/boric-acid electrolytes for TFT gate stacks.

**One-Volt, Solution-Processed Organic Transistors with Self-Assembled Monolayer-Ta2O5 Gate Dielectrics** | https://doi.org/10.3390/ma12162563 | Open paper (Mohammadian, Majewski et al., Materials 2019) | Ta anodized in 1 mM citric acid at 3 V (~7 nm Ta2O5) plus an OTS monolayer yields 1 V OTFTs.

**Anodic tantalum: Fabrication, breakdown characteristics of capacitor and integration with a WSe2 field effect transistor** | https://doi.org/10.1016/j.sse.2022.108423 | Paper (Solid-State Electronics 2022) | Process note for anodic Ta2O5 used as a back-gate dielectric, with breakdown fields of several MV/cm before high-temperature anneal.

**The Effect of Anodization Parameters on the Aluminum Oxide Dielectric Layer of Thin-Film Transistors** | https://www.jove.com/t/60798/the-effect-anodization-parameters-on-aluminum-oxide-dielectric-layer | Open methods video/protocol (JoVE 2020) | Plackett–Burman map of anodization factors onto ZnO TFT mobility, showing more than 100× mobility swing from dielectric process alone.

### DUV sol-gel and combustion AlOx / ZrOx

**Low-Temperature Solution-Processed Gate Dielectrics for High-Performance Organic Thin Film Transistors** | https://doi.org/10.3390/ma8105352 | Open paper (Kim, Park et al., Materials 2015) | DUV photochemical activation of aqueous sol-gel AlOx at ≤150 °C, then ODPA SAM, for <5 V polymer TFTs on 3 µm polyimide.

**Laser induced ultrafast combustion synthesis of solution-based AlOx for thin film transistors** | https://doi.org/10.1039/d0tc01204a | Paper (J. Mater. Chem. C 2020) | Excimer-laser-triggered combustion AlOx at ≤150 °C reaches κ ≈ 9 and 4 MV/cm, and beats hot-plate and DUV-only cures in the same study.

**Combustion-assisted low-temperature ZrO2/SnO2 films for high-performance flexible thin film transistors** | https://doi.org/10.1038/s41528-024-00362-8 | Open paper (Jang, Kwon et al., npj Flex. Electron. 2024) | Fuel/oxidizer combustion sol-gel ZrO2 dielectric plus SnO2 channel on flex: µFE 26 cm²/V·s, SS 0.125 V/dec, 3 V operation.

### Non-pyrophoric ALD and open ALD hardware

**Nonpyrophoric alternative to trimethylaluminum for the atomic layer deposition of Al2O3** | https://doi.org/10.1116/6.0004171 | Paper (Swarup, Engstrom et al., JVST A 2025); DOE record https://www.osti.gov/biblio/2506728 | BDMADA-Al (Al–N only, no Al–C) plus H2O grows near-stoichiometric Al2O3 from 120–285 °C with <1% N, matching TMA film metrics.

**Cost-Effective Systems for Atomic Layer Deposition** | https://doi.org/10.1021/ed4007698 | Open-hardware paper (Lubitz, Fahlman et al., J. Chem. Educ. 2014) | Two student-built Al2O3 ALD reactors, each under $10k, with hot-wall and QCM cold-wall designs and measured growth per cycle.

**Homebuilt Reactor Design and Atomic Layer Deposition of Metal Oxide Thin Films** | https://www.diva-portal.org/smash/get/diva2:1567530/FULLTEXT01.pdf | Thesis PDF (Mpofu, Linköping 2021) | Full build of a hot-wall tube ALD tool plus an In2O3 process (ALD window 269–384 °C; the hardware section is the useful part for a desktop reactor).

**High throughput multiplexing reactor design for rapid screening of atomic/molecular layer deposition processes** | https://doi.org/10.1116/6.0003354 | Paper (JVST A 2024) | Parallel ALD/MLD chambers on shared pump and dose lines; LabVIEW control released at https://github.com/BergsmanGroup.

**Open-source automated chemical vapor deposition system for the production of two-dimensional nanomaterials** | https://doi.org/10.1371/journal.pone.0210817 | Open hardware paper (PLOS ONE 2019) | Parts list and control design for a four-gas, variable-pressure CVD system at roughly one-third commercial cost (atmospheric or low pressure).

**Hacker Fab DIY ALD** | https://docs.hackerfab.org/home/fab-toolkit/diy-ald | Open build notes (CMU Hacker Fab) | 4-inch low-cost ALD aimed at gate oxides; design draws on Lubitz and Mpofu. Formal build guide is marked as not yet published.

## 2. Low-temperature IGZO nFET and Te / TeSe / Se:TeOx / SnOx pFET CMOS, plus backside self-alignment

### Tellurium and tellurium-oxide pFETs

**Evaporated tellurium thin films for p-type field-effect transistors and circuits** | https://doi.org/10.1038/s41565-019-0585-9 | Paper (Zhao, Javey et al., Nat. Nanotechnol. 2020); lab PDF https://nano.eecs.berkeley.edu/publications/NatureNano_2020_Te.pdf | Cryogenic (−80 °C) evaporation of 8 nm Te gives µh ≈ 35 cm²/V·s and multilayer circuits on glass and plastic.

**Selenium-alloyed tellurium oxide for amorphous p-channel transistors** | https://doi.org/10.1038/s41586-024-07360-w | Paper (Liu, Noh et al., Nature 2024); PMC https://pmc.ncbi.nlm.nih.gov/articles/PMC11111403/ | Evaporated TeO2, 225 °C air anneal, Se alloying: amorphous p-TFTs with µh ≈ 15 cm²/V·s and on/off 10⁶–10⁷, wired into CMOS with n-oxide.

**Wafer-Scale Atomic Layer-Deposited TeOx/Te Heterostructure P-Type Thin-Film Transistors** | https://doi.org/10.1021/acs.nanolett.4c02969 | Paper (Tan, Ye et al., Nano Lett. 2024) | First wafer-scale ALD TeOx/Te pFET (Purdue), with TLM contact resistance 18.8 Ω·mm and a path to pair with ALD n-oxide.

**p-Type Oxide Thin-Film Transistor with Unprecedented Hole Field-Effect Mobility for an All-Oxide CMOS CFET-like Inverter Suitable for Monolithic 3D Integration** | https://doi.org/10.1021/acs.nanolett.4c03742 | Paper (Jiqing Lu, Li et al., Nano Lett. 2024) | Reactive-sputtered SnOx pFET, µh 38.7 cm²/V·s, stacked with IGZO into a CFET-like inverter (gain 57, static power down to 34 pW).

**Wafer-Scale High Mobility 2D Tellurium Thin-Film Transistor for Heterogeneous Integrated 3D-CFET Logic Circuits** | https://doi.org/10.1002/smll.202504908 | Paper (Tang, Nomura et al., Small 2025) | In-plane-oriented Te pTFT, µsat ≈ 31 cm²/V·s, max process temperature 150 °C, stacked with oxide nTFTs on a 2-inch wafer.

**BEOL-Compatible Co-Sputtered Te1−xSex p-FETs With Bandgap Engineering Enabling Monolithic 3-D CMOS Logic and Memory** | https://doi.org/10.1109/TED.2025.3612914 | Paper (Xu, Gong et al., IEEE TED 2025); IEEE record https://ieeexplore.ieee.org/document/11195175/ | Te–Se co-sputter widens Eg; Te0.8Se0.2 at L = 50 nm has µ 24 cm²/V·s, then stacks with IGZO into DRAM (>1000 s), a CFET inverter (gain 38), and a 4T-footprint SRAM.

**First Demonstration of BEOL-Compatible Co-sputter Deposited Te1−xSex p-FETs Enabling 3D Stackable Oxide Semiconductor CFET, DRAM, and First CFET-Structured SRAM** | https://par.nsf.gov/servlets/purl/10663205 | Conference paper PDF (Xu et al., VLSI 2025); record https://ir.lib.nycu.edu.tw/handle/11536/274445 | Same device family as the TED paper, with the circuit results stated at conference length.

**Oxide-Based CMOS Logic Circuits Enabled by Monolithically 3D Stacked SnOx p-FET and IGZO n-FET With Matched Threshold Voltage** | https://doi.org/10.1109/LED.2025.3635160 | Paper (Jiqing Lu, Li et al., IEEE EDL, pub. 20 Nov 2025) | Entire stack held under 250 °C; matched Vth = 0.5 V, inverter gain 100.6 V/V at 1.5 V, plus NAND, NOR, SRAM, and a 62.5 kHz ring oscillator.

**First Demonstration of Hysteresis-Free IGZO/SnO-Based Complementary Circuits and SRAM with Long-Term Reliability Using SU-8 Passivation** | https://doi.org/10.1186/s40580-025-00517-x | Open paper (Han, Shin et al., Nano Convergence 2025) | IGZO/SnO inverters with gain 146.6 V/V at 3 V, nanowatt static power, a ring oscillator, and 6T SRAM after SU-8 passivation.

**Processes to enable hysteresis-free operation of ultrathin ALD Te p-channel field-effect transistors** | https://doi.org/10.1039/d4nh00339j | Paper (Kim et al., Nanoscale Horiz. 2024) | TeOx seed plus Al2O3 cap cuts ALD-Te hysteresis below 23 mV and reaches µFE 33 cm²/V·s.

**High Performance P-Channel Transistor Based on Amorphous Tellurium Trioxide** | https://doi.org/10.1002/adma.202504948 | Paper (Bang et al., Adv. Mater. 2025) | UV-ozone conversion of 2D Te to a-TeO3 as a p-channel; reported µh up to 238.6 cm²/V·s with on/off ~10⁵.

### IGZO nFET scaling and IEDM / M3D

**IGZO/TeOx Complementary Oxide Semiconductor-Based CFET for BEOL-Compatible Memory-Immersed Logic** | https://doi.org/10.1109/IEDM50854.2024.10873488 | Conference paper (Liu, Tang, Wu et al., IEDM 2024) | First IGZO/TeOx oxide CFET used as BEOL memory-immersed logic inside an M3D stack with Si CMOS and RRAM CIM.

**First Demonstration of BEOL Wafer-Scale All-ALD Channel CFETs Using IGZO and Te for Monolithic 3D Integration** | https://doi.org/10.1109/IEDM50854.2024.10873541 | Conference paper (Niu, Ye et al., IEDM 2024) | Wafer-scale CFET with both channels grown by ALD (IGZO n, Te p).

**High-performance Vertical Gate-All-Around Oxide Semiconductor Transistors with 6 nm ALD IGZO Channel and Scaled Contact CD down to 28 nm** | https://doi.org/10.1109/IEDM50854.2024.10873430 | Conference paper (Zhao et al., IEDM 2024) | 8-inch vertical GAA IGZO, 6 nm channel, Lg 48 nm, Ion 111 µA/µm, SS 75 mV/dec; Vth shift 28 mV after 400 °C, 1 h N2 (above the 250 °C cap, included as the scaling reference).

**Atomic Layer Deposition of WO3-Doped In2O3 for Reliable and Scalable BEOL-Compatible Transistors** | https://doi.org/10.1021/acs.nanolett.4c00746 | Paper (Yoo et al., Nano Lett. 2024) | 1–4 at% W in ALD In2O3 suppresses oxygen deficiency so the FET can turn off, for BEOL nFET use beside a p-type oxide.

### Backside UV self-alignment

**Deep Sub-Micron Self-Aligned Bottom-Gate Amorphous InGaZnO Thin-Film Transistors With Low-Resistance Source/Drain** | https://doi.org/10.1109/LED.2023.3287865 | Paper (Yuhan Zhang, S. Zhang et al., IEEE EDL 2023) | Backside exposure self-aligns a bottom-gate a-IGZO TFT to L = 302 nm (Leff 208 nm); Ar plasma cuts RSD to 0.86 Ω·cm.

**Sub-100 nm self-aligned top-gate amorphous InGaZnO thin-film transistors with gate insulator of 4 nm atomic-layer-deposited AlOx** | https://doi.org/10.1109/LED.2023.3237747 | Paper (Yuqing Zhang et al., IEEE EDL 2023) | Self-aligned top-gate IGZO at Lg = 97 nm with 4 nm ALD AlOx (EOT 2.4 nm), on/off >10⁹, DIBL 77 mV/V.

**Self-Aligned InGaZnO Thin-Film Transistors and Circuits on Transparent Thin Glass and FEP Film** | https://doi.org/10.1109/JFLEX.2024.3462676 | Paper (Corsino, Münzenrieder et al., IEEE J. Flex. Electron. 2024) | Backside exposure through 100 µm glass and 50 µm FEP gives self-aligned IGZO channels of 2.2 µm and 4.5 µm and fmax up to 147 MHz on glass.

## 3. Printed and additive semiconductors

**Capillary flow printing of submicrometre carbon nanotube transistors** | https://doi.org/10.1038/s41928-025-01470-7 | Paper (Smith, Franklin et al., Nat. Electron. Oct 2025); preprint https://arxiv.org/abs/2406.03602 | Capillary-flow printing of Ag, CNT, and dielectric inks makes fully printed CNT TFTs with channels down to ~500 nm (1.12 mA/mm on SiO2; 490 µA/mm ion-gel on Kapton). Duke write-up: https://pratt.duke.edu/news/submicrometer-transistor-printing/.

**Width-Spreading Effect in Printed Carbon Nanotube Thin-Film Transistors and Its Impact on Device Performance** | https://pubs.acs.org/aanmf6/article/9/19/8781/5070549/Width-Spreading-Effect-in-Printed-Carbon-Nanotube | Paper (Malhotra, Franklin et al., ACS Appl. Nano Mater., 15 May 2026); record https://scholars.duke.edu/publication/1821911 | Toluene rinse of aerosol-jet CNT channels spreads a 300 µm print to ~3.5 mm and inflates width-normalized Ion; a bake-plus-rinse fix keeps the as-printed width.

**A natively flexible 32-bit Arm microprocessor (PlasticARM)** | https://doi.org/10.1038/s41586-021-03625-w | Paper (Biggs, Ozer, Pragmatic, Nature 2021) | Cortex-M0-class SoC in 0.8 µm IGZO nTFT plus resistor pull-up on polyimide (<30 µm), 18,334 NAND2-equivalent gates, 3 V, max clock 29 kHz.

**Bendable non-silicon RISC-V microprocessor (Flex-RV)** | https://doi.org/10.1038/s41586-024-07976-y | Paper (Ozer, Pragmatic, Nature 2024); PMC https://pmc.ncbi.nlm.nih.gov/articles/PMC11464375/ | 0.6 µm IGZO FlexIC, programmable 32-bit RISC-V plus an ML accelerator, 60 kHz, <6 mW, bent on flex PCB with <4.3% average slowdown.

**Pragmatic FlexIC Platform Gen 3 technology brief** | https://www.pragmaticsemi.com/wp-content/uploads/2025/03/Pragmatic-FlexIC-Platform-Gen-3-Technology-Brief.pdf | Vendor brief (Mar 2025); page https://www.pragmaticsemi.com/foundry/flexic-platform-gen-3/ | Foundry spec: 600 nm IGZO nFET, µFE ~20 cm²/V·s, 4.5 fF/µm² MIM, four metals, ~37 µm total, 5 mm bend radius, 300 mm wafers. Still NMOS-only.

**Isotropic shrinkage of patterned vacancies enables three-dimensional nanoprecise metastructures for visible light applications** | https://doi.org/10.1038/s41566-026-01896-1 | Paper (Yang, Boyden et al., Nat. Photon. Jun 2026); news https://news.mit.edu/2026/powerful-shrinking-technique-could-enable-devices-compute-light-0512 | Implosion carving: photopattern vacancies in a hydrogel, then >10× isotropic shrink to ~67 nm trenches and ~20 nm axial steps, including a visible-light optical classifier.

**Improving the electrical conductivity of Pt nanowires deposited by focused electron beam induced deposition using thermal annealing** | https://doi.org/10.1088/1361-6528/ae4b45 | Paper (Rai, Miyahara et al., Nanotechnology 2026); preprint https://arxiv.org/abs/2601.13429 | Air anneal at 225 °C for 4 h raises FEBID Pt conductance by up to 10⁵ and leaves metallic wires down to 100 mK (resistivity 3.0 µΩ·m).

**Molecular Design in Area-Selective Atomic Layer Deposition: Understanding Inhibitors and Precursors** | https://doi.org/10.1021/acs.chemmater.4c02902 | Review (Chem. Mater. 2025) | How inhibitor head/tail groups and precursor ligand bulk set the selectivity window.

**Computational Ab Initio Approaches for Area-Selective Atomic Layer Deposition: Methods, Status, and Perspectives** | https://doi.org/10.1021/acs.chemmater.4c03477 | Review (Pieck, Tonner-Zech, Chem. Mater. 2025) | DFT workflow for intrinsic, activated, and inhibitor-based AS-ALD, including where selectivity is predicted to fail.

**Nanostructure fabrication by area selective deposition: a brief review** | https://doi.org/10.1039/D4MH01472C | Review (Liu, Bent, Mater. Horiz. 2025) | Short map of ASD routes and the defect, pinhole, and lateral-growth mechanisms that end selectivity.

## 4. DIY sputtering, thermal evaporation, photoresist, and wet process

### Photoresist, developer, and aluminum compatibility

**Development of Photoresist (MicroChemicals technical note)** | https://www.microchemicals.com/technical_information/development_photoresist.pdf | Vendor handbook PDF | States that TMAH, NaOH, and KOH developers (pH ~13) attack Al and Cu, and specifies AZ Developer (sodium phosphate/metasilicate), 1:1 in water for contrast, as the Al-compatible bath.

**Application Areas and Compatibilities** | https://www.microchemicals.com/dokumente/Application_Areas_and_Compatibilities.pdf | Vendor handbook PDF | One-page developer matrix: AZ Developer for minimal Al attack; AZ 326/726/826 MIF called out as 2.38% TMAH.

**AZ photoresist product guidance (developer callout on Al)** | https://www.microchemicals.com/PRODUCTS/Photochemicals/Photoresist/ | Vendor catalog | Repeats the process rule in product text: TMAH (AZ 326/726 MIF) or KOH (AZ 400K, 1:4) on ordinary substrates; undiluted or 1:1 AZ Developer when the metal is aluminum.

### Kurt J. Lesker vacuum and sputter notes

**R&D magnetron sputtering sources — technical notes** | https://www.lesker.com/newweb/deposition_sources/technotes_sputtering.cfm | Vendor app note | Diode versus magnetron, 1–100 mTorr process gas, mean-free-path randomization, and which cathodes are UHV-bakeable.

**Thin-film deposition systems — technical notes** | https://www.lesker.com/newweb/vacuum_systems/deposition_systems_notes.cfm | Vendor app note | Short orientation to evaporation versus sputter as the main vacuum thin-film processes.

**Material deposition chart** | https://www.lesker.com/newweb/deposition_materials/materialdepositionchart.cfm | Vendor data table | Boat, crucible, and DC/RF/reactive-sputter ratings plus vapor-pressure temperatures for Al, Ti, Ta, oxides, and tellurium-relevant metals.

**Sputter cathode design and deposition parameters** | https://www.lesker.com/blog/the-effect-of-sputter-cathode-design-on-deposition-parameters-design-enhancements-expand-capabilities-for-the-magnetron-sputtering-of-thin-films | Vendor technical blog | How base pressure, process pressure (10⁻³–10⁻² Torr), and cathode geometry change rate and adatom energy.

### DIY deposition hardware

**Hacker Fab RF sputtering chamber** | https://docs.hackerfab.org/home/fab-toolkit/rf-sputtering | Open build guide | Drill-press-machinable 100 W, 14 MHz magnetron: <1×10⁻⁷ Torr base, plasma to ~3–5 mTorr Ar, reactive O2. Build steps: https://docs.hackerfab.org/home/fab-toolkit/rf-sputtering/build-instructions. BOM: https://docs.hackerfab.org/home/fab-toolkit/rf-sputtering/bom. SOP (Paschen strike, match to <10 W reflected): https://docs.hackerfab.org/home/standard-operating-procedures/sputtering-sop.

**Hacker Fab DC sputtering (WIP)** | https://docs.hackerfab.org/home/working-docs/dc-sputtering-wip | Open build notes | Bell-jar DC magnetron for Cu/CuOx, with a parts list in CAD and a stated ~20 W magnet thermal limit.

**Dual Source Thermal Evaporation + In Situ Plasma Cleaning** | https://sam.zeloof.xyz/thermal-evaporation-physical-vapor-deposition/ | DIY build log (Sam Zeloof) | Al from W boats and Ge from Ta boats, start at ~7×10⁻⁷ Torr, QCM at ~2.2 Å/s, ICP preclean, rewound MOT supply.

**Developing Metalization Process for Homemade Microelectronics** | https://sam.zeloof.xyz/developing-metalization-process-for-homemade-microelectronics/ | DIY build log (Sam Zeloof) | Home DC/RF Cu sputter used as the metal step before resist-masked wet etch, with stylus-profiler thickness.

**Home chip fab index** | https://sam.zeloof.xyz/ | DIY lab index | Entry point to the evaporator, sputter, oxidation, and discrete MOSFET process notes.

A stable Applied Science / Ben Krasnow video URL for a sputter or evaporator build did not come back in this pass, so none is listed. IEDM 2025 proceedings were not resolved to a DOI here. The 2025 conference piece that did verify is the Xu VLSI paper above. The Hacker Fab ALD page is a design log. Its build guide is explicitly not finished.
