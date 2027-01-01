<!-- Verified 2024–2026 Literature & Open-Tool Index | Last Checked: 2027-01-01 -->

# Lane 5 — Low-Cost Semiconductor Metrology

**Verification note:** Six search queries used. Search snippets were unavailable for extraction, so the links below were verified through batched direct URL checks. Unverified projects are listed separately. Hardware performance and measurement accuracy have not been independently validated.

## 1. Open-source SMUs and electrical characterization

| Title | Verified URL or DOI | Type | Why it matters |
|---|---|---|---|
| **µSMU — joeltroughton** | [GitHub](https://github.com/joeltroughton/uSMU) | Hardware + firmware | USB-powered, four-quadrant SMU design for inexpensive device characterization. |
| Hacker Fab | [GitHub](https://github.com/HackerFab) | Project organization | Entry point for open semiconductor fabrication hardware and supporting projects. |
| **PyMeasure** | [GitHub](https://github.com/pymeasure/pymeasure) | Python framework | Instrument drivers, automated experiments, measurement procedures and live plotting. |
| **QCoDeS** | [GitHub](https://github.com/microsoft/Qcodes) | Python framework | Modular measurement automation with structured datasets and parameter sweeps. |
| **Keithley2600** | [GitHub](https://github.com/OE-FET/keithley2600) | Python driver | Automates Keithley 2600-series SMUs for transistor characterization and voltage sweeps. |
| PyVISA | [GitHub](https://github.com/pyvisa/pyvisa) | Instrument communication | Provides common Python interfaces for USB, GPIB and serial laboratory instruments. |
| ScopeFoundry | [GitHub](https://github.com/ScopeFoundry/ScopeFoundry) | Laboratory automation | Integrates custom instruments, acquisition routines and interactive visualization. |
| NI Modular Instruments Python | [GitHub](https://github.com/ni/nimi-python) | Instrument drivers | Supports automated characterization using existing NI modular measurement hardware. |
| PyQtGraph | [GitHub](https://github.com/pyqtgraph/pyqtgraph) | Visualization library | Enables responsive live I–V curves, transfer characteristics and measurement dashboards. |

## 2. Automated probing, positioning and wafer mapping

| Title | Verified URL or DOI | Type | Why it matters |
|---|---|---|---|
| **Open-Source Automated Mapping Four-Point Probe (OS4PP)** | [10.3390/ma10020110](https://www.mdpi.com/1996-1944/10/2/110) | Open-access paper + hardware | Directly relevant reference for automated sheet-resistance mapping with inexpensive positioning hardware. |
| **SiEPIC / SiEPIClab** | [GitHub](https://github.com/SiEPIC/SiEPICLab) | Python automation | Automated silicon-photonics probe-station software with transferable positioning and measurement workflows. |
| GainSec / AutoProber | [GitHub](https://github.com/GainSec/AutoProber) | Flying-probe platform | Board-level microscope mapping and motion-control reference applicable to positioning research. |
| **OpenFlexure Block Stage** | [Project](https://openflexure.org/projects/blockstage/) | Printable precision stage | Compact flexure mechanism for inexpensive fine positioning and experimental probe fixtures. |
| OpenFlexure Microscope | [Project](https://openflexure.org/projects/microscope/) | Open microscopy hardware | Reproducible motorized microscopy platform for pad alignment and optical inspection. |
| How to Make a Pogo Pin Test Jig | [Adafruit](https://learn.adafruit.com/how-to-make-a-pogo-pin-test-jig) | Construction guide | Practical introduction to spring-contact fixtures and repeatable PCB electrical testing. |
| **wafer_map** | [GitHub](https://github.com/dougthor42/wafer_map) | Python visualization | Generates semiconductor wafer maps for spatial measurements and die-level results. |
| **Semi-ATE / STDF** | [GitHub](https://github.com/Semi-ATE/STDF) | Semiconductor test-data library | Enables integration with the Standard Test Data Format used in semiconductor testing. |
| KLayout | [GitHub](https://github.com/KLayout/klayout) | Layout software | Provides layout geometry and scripting capabilities for deriving design-based probe coordinates. |

## 3. Thin-film thickness and surface metrology

### 3.1 Spectral reflectometry and ellipsometry

| Title | Verified URL or DOI | Type | Why it matters |
|---|---|---|---|
| **tmm — Steven Byrnes** | [GitHub](https://github.com/sbyrnes321/tmm) | Python optical modeling | Calculates multilayer reflection and transmission for fitting measured thin-film spectra. |
| **refellips** | [GitHub](https://github.com/refnx/refellips) | Python ellipsometry | Provides spectroscopic ellipsometry analysis and optical-model fitting. |
| **pyElli** | [GitHub](https://github.com/PyEllips/pyElli) | Python ellipsometry | Supports reproducible optical models for multilayer film characterization. |
| **python-seabreeze** | [GitHub](https://github.com/ap--/python-seabreeze) | USB spectrometer driver | Connects Ocean Optics spectrometers to a Python-based reflectometry instrument. |
| Thorlabs Light Analysis Examples | [GitHub](https://github.com/Thorlabs/Light_Analysis_Examples) | Instrument examples | Provides acquisition examples for compact spectrometers and optical power meters. |

### 3.2 Profilometry, AFM and surface topography

| Title | Verified URL or DOI | Type | Why it matters |
|---|---|---|---|
| **OpenAFM** | [GitHub](https://github.com/OpenAFM/OpenAFM) | Open hardware + software | Central documentation for DIY AFM mechanics, electronics, firmware and acquisition software. |
| **SurfaceTopography** | [GitHub](https://github.com/ContactEngineering/SurfaceTopography) | Python surface analysis | Reads and analyzes measured surface-height data for roughness and topography characterization. |
| TopoStats | [GitHub](https://github.com/AFM-SPM/TopoStats) | AFM analysis | Automates AFM image processing and statistical characterization across sample batches. |
| pycroscopy | [GitHub](https://github.com/pycroscopy/pycroscopy) | Scientific image analysis | Supports computational analysis of nanoscale microscopy measurements. |
| OpenFlexure Block Stage | [Project](https://openflexure.org/projects/blockstage/) | Optomechanical hardware | Candidate positioning platform for experimental focus scanning and profilometer development. |

**Thickness-range guidance:** The requested 10 nm–5 µm span requires method-specific validation. Ellipsometry is a strong candidate for ultrathin films, spectral reflectometry for transparent films with sufficient optical contrast, and AFM or interferometric step-height measurements for patterned films. No linked DIY instrument is established here as covering the entire range.

## 4. Non-contact optical and thermal defect inspection

### 4.1 Darkfield illumination and automated optical inspection

| Title | Verified URL or DOI | Type | Why it matters |
|---|---|---|---|
| **A Practical Guide to Machine Vision Lighting** | [Advanced Illumination](https://advancedillumination.com/a-practical-guide-to-machine-vision-lighting/) | Engineering guide | Explains lighting geometry and contrast selection for scratches, particles and reflective surfaces. |
| **DeepPCB** | [GitHub](https://github.com/tangsanli5201/DeepPCB) | Dataset + defect detection research | Paired PCB images provide a benchmark for reference-based manufacturing defect inspection. |
| Surface Defect Detection | [GitHub](https://github.com/Charmve/Surface-Defect-Detection) | Curated research collection | Collects industrial defect datasets and computer-vision literature for inspection development. |
| OpenCV | [GitHub](https://github.com/opencv/opencv) | Computer vision library | Supports registration, image subtraction, segmentation and defect localization. |
| OpenFlexure Microscope | [Project](https://openflexure.org/projects/microscope/) | Imaging hardware | Adaptable motorized imaging platform for tiled inspection and repeatable sample scanning. |

### 4.2 Thermal imaging

| Title | Verified URL or DOI | Type | Why it matters |
|---|---|---|---|
| **GetThermal — GroupGets** | [GitHub](https://github.com/groupgets/GetThermal) | Thermal camera software | Cross-platform USB thermal-camera viewer useful for developing inexpensive IR acquisition systems. |
| ScopeFoundry | [GitHub](https://github.com/ScopeFoundry/ScopeFoundry) | Acquisition framework | Candidate framework for coordinating excitation timing, camera acquisition and thermal analysis. |

Neither thermal entry establishes a complete lock-in thermography implementation.

## 5. Recommended starting stack

| Measurement | Recommended resources | Intended output |
|---|---|---|
| DIY electrical characterization | µSMU + PyMeasure | I–V sweeps and transfer curves |
| Commercial SMU automation | Keithley2600 + PyVISA | Automated transistor measurements |
| Sheet-resistance mapping | OS4PP + wafer_map | Spatial resistance maps |
| Automated probing | SiEPIClab + OpenFlexure | Coordinate-driven measurements |
| Thin-film reflectometry | python-seabreeze + tmm | Model-fitted film thickness |
| Ellipsometric analysis | refellips + pyElli | Thickness and optical constants |
| Surface metrology | OpenAFM + SurfaceTopography | Step height and roughness |
| Optical inspection | OpenFlexure + OpenCV + DeepPCB | Registered defect maps |
| Thermal inspection development | GetThermal + ScopeFoundry | Synchronized thermal imaging experiments |

## 6. Outstanding verification gaps

The following requested resources remain **unverified** and are deliberately excluded from the linked catalog.

- Hacker Fab's specific DIY SMU design and OpenSMU.
- TFT/MOSFET extraction notebooks covering mobility, Vth, subthreshold swing, Dit and TLM.
- SentioProberControl and dedicated *HardwareX* micromanipulators.
- Wafer-specific DIY probe cards and optical wafer-defect classifiers.
- Complete DIY ellipsometer and white-light interferometry microscope builds.
- DVD/Blu-ray optical-pickup profilometers.
- Demonstrated low-cost uncooled-IR lock-in thermography implementations.

**Highest-priority harvest:** OS4PP, µSMU, SiEPIClab, tmm, python-seabreeze, OpenAFM and wafer_map provide the strongest directly relevant starting points among the verified resources.
