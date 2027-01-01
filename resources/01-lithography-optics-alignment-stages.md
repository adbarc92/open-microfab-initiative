# Lane 1 — Open Maskless Lithography, Alignment, Autofocus & Precision Stages

*Verified 2024–2026 Literature & Open-Tool Index | Last Checked: 2027-01-01*

## 1. CMU Hacker Fab

The org is https://github.com/hacker-fab (53 public repos). These are the lithography, alignment, DMD, and stage repos. Docs live at https://docs.hackerfab.org/.

| Title | Verified URL or DOI | Type | Why it matters |
|---|---|---|---|
| Stepper V2/V2.1 control software | https://github.com/hacker-fab/stepper | Repo | Python GUI for pattern select, GRBL stage moves, timed UV exposure, and camera preview. |
| RF-DETR weights, tiling scripts, CAD | https://github.com/hacker-fab/stepper_attachments | Repo | Fiducial detector weights plus experimental multi-tile alignment scripts used for stitched exposures. |
| Stepper V2.1 FreeCAD | https://github.com/hacker-fab/stepper_cad | Repo | Mechanical CAD for the downward-objective V2.1 frame. |
| UV LED PCB (471TP and 4710) | https://github.com/hacker-fab/stepper-v2-led | Repo | Copper-core 410 nm LED board with pin maps for DLPDLCR471TPEVM and DLP4710EVM-LC. |
| DLP471 LED board | https://github.com/hacker-fab/ti_dlp471_led_board | Repo | Alternate LED-board hardware for the TI 471 engine. |
| Projector PCB (DLP301S + DLPC1438) | https://github.com/hacker-fab/projector-pcb | Repo | Custom engine: DLP301S, DLPC1438, DLPA2000, RP2040. The path off the scarce 471TP EVM. |
| Elegoo Mars 4 / DLPC1438 hat | https://github.com/hacker-fab/elegoo-mars-4-dlp-controller | Repo | Raspberry Pi SPI front-end for a resin-printer DLPC1438. |
| Stepper experiment branch | https://github.com/hacker-fab/step2 | Repo | Scratch repo for stepper software experiments. |
| Archived alignment vision code | https://github.com/hacker-fab/computer-vision | Repo | Earlier camera-alignment code, superseded by the stepper repo and RF-DETR. |
| PHIDL mask layout | https://github.com/hacker-fab/Layout-tool-dev | Repo | Scripted mask generation for test structures and cross-tile marks. |
| Mask DRC notes | https://github.com/hacker-fab/eda-mask-drc | Repo | Design-rule checks aimed at their DLP field and process. |
| AmScope camera control | https://github.com/hacker-fab/amscope-camera | Repo | Python driver for the inspection camera used on early tools. |
| GRBL fork | https://github.com/hacker-fab/grbl | Repo | Stage firmware the GUI talks to for absolute steps. |
| OpenFlexure delta controller fork | https://github.com/hacker-fab/delta-stage-controller | Repo | Their Arduino/Pi port of OpenFlexure stage control. |
| Piezo nanopositioner (archived firmware) | https://github.com/hacker-fab/piezoelectric-nanopositioner | Repo | Early Arduino stick-slip driver. |
| Piezo nanopositioner (ESP-IDF) | https://github.com/hacker-fab/piezo-nanopositioner | Repo | Current firmware and electronics for the stick-slip stage. |
| Sub-µm 3-axis manipulator fork | https://github.com/hacker-fab/MicroManipulatorStepper | Repo | Fork of 0x23/MicroManipulatorStepper, a sub-micrometer 3D stage. |
| Low-cost AFM | https://github.com/hacker-fab/afm | Repo | AFM hardware and firmware, the natural autofocus/nanoposition sibling of the stepper. |
| GitBook source | https://github.com/hacker-fab/gitbook | Repo | SOPs, BOMs, and build notes behind the public docs site. |
| Stepper V2.1+ build, BOM, optics | https://docs.hackerfab.org/home/fab-toolkit/lithography-stepper/lithography-stepper-v2.1+-build | Doc | $3,012 BOM, 10× objective layout, DLPDLC-GUI LED-current limit, and Thorlabs tube lengths. |
| Multi-layer tiling | https://docs.hackerfab.org/home/fab-toolkit/patterning/multi-layer-tiling | Doc | Tile overlap, YOLO/RF-DETR marks, and the plan for absolute GRBL coordinates. |
| Patterning SOP, stepper V2 | https://github.com/hacker-fab/gitbook/blob/main/standard-operating-procedures/patterning-sop-stepper-v2/README.md | Doc | Spin, bake, expose, and develop recipe tied to the tool. |
| Blu-ray lithography notes | https://docs.hackerfab.org/home/fab-toolkit/patterning/blu-ray-lithography | Doc | 405 nm sled writer aimed at about 500 nm, still early. |
| Stick-slip piezo WIP | https://docs.hackerfab.org/home/working-docs/piezoelectric-nanopositioner-wip | Doc | Mechanics (Si₃N₄ balls, PK2FMP2) and the HV amplifier redesign. |
| Open-source $3k stepper paper | https://doi.org/10.48550/arXiv.2510.15082 | Paper | arXiv:2510.15082. About 2 µm developed resolution, sub-µm steps in v2, RF-DETR fiducial alignment. |
| Build talk | https://www.youtube.com/watch?v=t922LA-_W-s | Video | Team walkthrough of projector hack, tiling, vibration, and the paper. |

## 2. Other open maskless litho and DIY fab builders

| Title | Verified URL or DOI | Type | Why it matters |
|---|---|---|---|
| openMLA org (active) | https://codeberg.org/openMLA | Repo | Delft open-hardware MLA program. Target: stitchable fields, inline camera, DXF/GDSII, practical limit near 300 nm. |
| openMLA GitHub mirror | https://github.com/openMLA | Repo | Frozen pointer. Active work moved to Codeberg. |
| Faos MLA | https://codeberg.org/openMLA/faos-MLA | Repo | Successor to Medjed. About 5 µm pixel, €2,000–2,500, FreeCAD/KiCad, BOM, stick-slip Z. |
| Faos wiki | https://codeberg.org/openMLA/faos-MLA/wiki | Doc | Optics and stage theory for the aligner. |
| Medjed (archived) | https://github.com/openMLA/Medjed | Repo | Earlier 5 µm design. Continues as faos-MLA. |
| Medjed CAD | https://github.com/openMLA/medjed-assembly | Repo | FreeCAD assembly, Optics workbench, git-annex binaries. |
| Medjed stage PCBs | https://github.com/openMLA/medjed-pcb | Repo | KiCad stage controller and sensor boards. |
| Photon Ultra parallel-video hat | https://github.com/openMLA/photon-ultra-controller | Repo | Pi Zero hat that drives the eViewTek DLPC1438 over parallel video at 1280×720, 8-bit. |
| Photon Ultra RP2040 variant | https://github.com/openMLA/photon-ultra-controller-rp2040 | Repo | Pico-class DLPC1438 controller. |
| Elegoo Mars 4 SPI hat | https://github.com/openMLA/elegoo-mars-4-dlp-controller | Repo | SPI path into a DLPC1438 resin-printer engine. |
| Anycubic DLP teardown | https://nemoandrea.github.io/blog/Anycubic_DLP_teardown/ | Doc | What is inside the Photon Ultra engine Faos reuses. Cited from the Faos README. |
| Huygens optics | https://www.youtube.com/watch?v=_w0Z2Y5vaAQ | Video | DMD demagnified through a microscope objective. States a 329 nm objective cutoff at the exposure wavelength. |
| Huygens mechanics | https://www.youtube.com/watch?v=MdRwiI6VLmk | Video | Stage stiffness and step requirements for sub-micron projection. |
| Huygens electronics and software | https://www.youtube.com/watch?v=ebv_9cmLNqo | Video | How the DMD frames and stage are driven. |
| Huygens Zeiss S-Planar at 405 nm | https://www.youtube.com/watch?v=Lf-ev2Fop_k | Video | Reduction lithography with a high-NA litho lens instead of a microscope objective. |
| Breaking Taps laser direct-write | https://www.youtube.com/watch?v=XJ9w7DjI_Bc | Video | 405 nm diode writer. Reported lines about 1–3 µm, with focus-exposure grids. |
| Breaking Taps hacked-SEM EBL | https://www.youtube.com/watch?v=3KXkcFcjcfY | Video | SEM used as a writer. Hackaday reports about 100 nm lines after dose and develop tuning. |
| Hackaday on that EBL setup | https://hackaday.com/2022/12/05/using-electron-beams-to-draw-tiny-shapes-onto-silicon/ | Doc | Process notes: PMMA, beam as a scanned image, cold IPA develop. |
| Breaking Taps 30-year litho sprint | https://www.youtube.com/watch?v=RuVS7MsQk4Y | Video | UV projector devkit, then mask-plus-reduction. Explicitly follows Hacker Fab. |
| Hackaday on the ~2 µm result | https://hackaday.com/2024/08/06/creating-1%c2%b5m-features-the-hacker-way/ | Doc | What that two-stage process actually printed. |
| LDgraphy | https://github.com/hzeller/ldgraphy | Repo | Open polygon-scanner laser direct imager. About 150 µm / 6 mil on PCB resist. Coarse, but a complete open LDI stack. |
| Zeloof maskless stepper writeup | https://sam.zeloof.xyz/maskless-photolithography/ | Doc | Mark II–IV: DLP and LCoS, color-wheel removal, closed-loop visual step, claims a 0.5 µm-class projection limit. |
| Zeloof home process | https://sam.zeloof.xyz/ | Doc | Mark IV used for the Z1/Z2 garage PMOS/NMOS runs. |
| Zeloof 10 µm DLP demo | https://www.youtube.com/watch?v=XVoldtNpIzI | Video | First public DLP-projector resist exposures. |
| Zeloof Mark IV stepper | https://www.youtube.com/watch?v=Nxz_ENnmgtI | Video | Automated DLP stepper, flat-field correction, 2-inch chuck. |
| Zeloof SEM EBL | https://www.youtube.com/watch?v=SB94rQtKlKI | Video | JEOL SEM converted to a writer. Same class of hack as Breaking Taps. |
| Fab2 | https://fab2.com/ | Doc | Zeloof and Keller company. Public site states mask and chip printing. No released tool repo or BOM. |
| DLPC1438 product page | https://www.ti.com/product/DLPC1438 | Doc | 3D-print controller for DLP300S/DLP301S. SPI in, programmable exposure, 8-bit gray. |
| DLPC1438 datasheet | https://www.ti.com/lit/gpn/dlpc1438 | Doc | Pin, timing, and PMIC pairing (DLPA2000/2005/3000/3005). |
| DLPDLCR471TPEVM | https://www.ti.com/tool/DLPDLCR471TPEVM | Doc | Hacker Fab optical engine: DLP471TP, DLPC6540, DLPA3005. |
| DLP4710EVM-LC | https://www.ti.com/tool/DLP4710EVM-LC | Doc | Light-control 1080p EVM (DLP4710, DLPC3479, DLPA3005) with camera triggers. The shortage substitute in stepper-v2-led. |
| DMD maskless review, Micromachines | https://doi.org/10.3390/mi16121356 | Paper | Li, Cui, Xu, 2025. Oblique scan-and-step, CD, overlay, and throughput. Open access. |
| Sub-micrometer DMD lithography, Optica | https://doi.org/10.1364/OPTICA.406304 | Paper | Kang et al., 2020. DLP4710 at 200×, grayscale and pattern tilt, toward 100 nm-class features. |
| DMD diffraction in a maskless tool | https://doi.org/10.1117/1.JMM.13.4.043016 | Paper | Xiong et al., JM3 2014. DMD as a blazed grating. Needed for focus and efficiency. |
| OS³L large-area 3D patterning | https://doi.org/10.1364/OE.482160 | Paper | Oblique scan plus step-strobe on a DLP7000. Dose shaping for 3D resist. |
| D-MSFA + oblique DMD scan | https://doi.org/10.1016/j.optlastec.2019.01.001 | Paper | Microlens/pinhole array on a DMD. 3.36 µm lines and 3D profiles. |
| OS³L parameter study | https://doi.org/10.1016/j.mee.2025.112328 | Paper | How DMD angle, step size, and lens distortion set edge quality. |
| Chromatic focus shift in microscope projection | https://doi.org/10.1063/1.1137272 is not listed here | — | Skipped. The IBM RSI note (Dec 1983, “Correction for chromatic aberration in microscope projection photolithography”) was confirmed on IBM Research pages, but the DOI string was not re-resolved in this pass. Use the IBM record: https://research.ibm.com/publications/correction-for-chromatic-aberration-in-microscope-projection-photolithography |

## 3. Sub-500 nm alignment, distortion, and digital warp

| Title | Verified URL or DOI | Type | Why it matters |
|---|---|---|---|
| Dual-frequency moiré, no phase unwrap | https://doi.org/10.1364/OL.503345 | Paper | Optics Letters 48, 5499 (2023). Heterodyne of four fringe sets. Long range without unwrapping. |
| Sub-2 nm moiré over 120 µm | https://doi.org/10.1364/OE.563038 | Paper | Optics Express 33, 23960 (2025). Capture range 2.6 µm to 120 µm at about 0.15 s. |
| Moiré alignment review | https://doi.org/10.3390/photonics10040351 | Paper | Jiang et al., Photonics 2023. Mark design, tilt, gap, and phase extraction. |
| Small-mark moiré via SFFN | https://doi.org/10.1364/OL.543600 | Paper | Optics Letters 2025. Mark area cut by about 2/3. Mean error under 1 nm on their test set. |
| Sub-pixel Fourier registration | https://doi.org/10.1364/OL.33.000156 | Paper | Guizar-Sicairos, Thurman, Fienup, Opt. Lett. 33, 156 (2008). The algorithm behind almost every repo below. |
| scikit-image phase correlation | https://scikit-image.org/docs/0.19.x/auto_examples/registration/plot_register_translation.html | Doc | `phase_cross_correlation` with an upsampled DFT. Reference implementation. |
| scikit-image source (Guizar port) | https://github.com/scikit-image/scikit-image/blob/v0.12.2/skimage/feature/register_translation.py | Repo | Direct port of Guizar’s File Exchange code. |
| SubpixelAlignment | https://github.com/vldkhramtsov/SubpixelAlignment | Repo | Phase correlation with an upsample factor for sub-pixel shifts. |
| SubpixelRegistration.jl | https://github.com/JuliaHCI/SubpixelRegistration.jl | Repo | Same Guizar upsampled-DFT method, for stacks. |
| imreg_dft | https://github.com/matejak/imreg_dft | Repo | Translation plus rotation and scale from the Fourier magnitude. |
| Ultra-pixel projection-distortion correction | https://doi.org/10.1364/OE.534439 | Paper | Optics Express 32, 39208 (2024). Per-pixel radial and tangential fit, then overlapping sub-masks. Position error 30.7 µm to about 1 µm in their test. |
| UCSB MLA150 wiki | https://wiki.nanofab.ucsb.edu/w/index.php?title=Maskless_Aligner_(Heidelberg_MLA150)&oldid=162540 | Doc | Field specs: about 0.4–0.5 µm features, local alignment ≤250 nm, pneumatic plus optical autofocus, 375/405 nm. |
| UCSB direct-write recipes | https://wiki.nanofab.ucsb.edu/w/index.php?title=Direct-Write_Lithography_Recipes&oldid=162583 | Doc | Dose, defocus, and CD-bias tables for AZ and SPR on the MLA150. |
| UBC-hosted MLA150 user guide | https://nanofab.ubc.ca/wp-content/uploads/MLA150-User-Guide.pdf | Doc | Heidelberg guide: distortion compensation, pneumatic autofocus nozzle, camera fields (190×140 µm high-res). |
| Heidelberg MLA 150 product page | https://heidelberg-instruments.com/product/mla150/ | Doc | Vendor page cited by the Hacker Fab paper. |
| Visitech LLS1000 | https://visitech.com/products/lls1000/ | Doc | 1 µm DLP photohead. Real-time scale, rotation, warp, and autofocus. GDSII/OASIS/Gerber over 10 GbE. |
| LURIA on the LLS photoheads | https://visitech.com/lithography/photoheads/ | Doc | Die-shift compensation, per-pixel dose, sub-pixel edge placement, open- and closed-loop autofocus. |
| Deca adaptive patterning (ECTC 2016) | https://doi.org/10.1109/ECTC.2016.299 | Paper | Bishop et al. Measure every die, then shift/rotate or auto-route a unique maskless pattern. |
| Deca IWLPC 2012 PDF | https://thinkdeca.com/wp-content/uploads/2013/11/Adaptive-Patterning-For-Panelized-Packaging-IWLPC-2012.pdf | Doc | Earlier panel version of the same measure-then-rewrite loop. |
| Deca design-method summary | https://thinkdeca.com/adaptive-patterning-design-methodologies/ | Doc | Adaptive alignment versus adaptive routing, including two-die worst-case shifts. |

## 4. Low-cost autofocus and nanopositioning stages

| Title | Verified URL or DOI | Type | Why it matters |
|---|---|---|---|
| DVD pickup senses AFM cantilever | https://doi.org/10.1143/JJAP.45.2368 | Paper | Hwu et al., 2006. Astigmatic focus-error signal resolves graphite steps. |
| DVD head as a 2-axis tilt sensor | https://doi.org/10.1088/0957-4484/19/11/115501 | Paper | Hwu et al., 2008. Linear plus tip/tilt. Noise under 0.04 nm in their AFM images. |
| Hybrid DVD-head SPM module | https://doi.org/10.1088/0957-0233/20/8/084005 | Paper | Meas. Sci. Technol. 2009. 10 pm rms, 0.2 nm/min drift in the stand-alone build. |
| Astigmatic AFM in liquid | https://doi.org/10.1063/1.4826494 | Paper | Rev. Sci. Instrum. 84, 103709 (2013). Same OPU scheme in liquid, sub-µm spot, >80 MHz bandwidth. |
| OPU biosensing review | https://doi.org/10.1021/acssensors.8b00340 | Paper | ACS Sensors 2018. Focus-error signal, voice-coil actuator, and the AFM use case in one place. |
| DIY AFM workshop | https://www.instructables.com/A-DIY-AFM-Whokshop/ | Doc | Hwu build notes. DVD tracks (740 nm pitch) as the calibration grating. |
| Hwu OPU talk | https://www.youtube.com/watch?v=5bqujaldaCQ | Video | How the astigmatic sensor, voice coil, and AFM loop fit together. |
| MIDAS / Hwu lab | https://www.edwinhacks4science.org/ | Doc | DTU Health Tech group that continues the OPU-AFM line. |
| OpenFlexure one-piece flexure | https://doi.org/10.1063/1.4941068 | Paper | Sharkey, Bowman et al., Rev. Sci. Instrum. 87, 025104 (2016). The printed flexure stage. |
| OpenFlexure block stage | https://gitlab.com/openflexure/openflexure-block-stage | Repo | Short-travel XYZ. Sub-micron screw motion, CERN-OHL. |
| Block-stage build | https://openflexure.gitlab.io/openflexure-block-stage/ | Doc | Print, actuator, and BOM instructions. |
| OpenFlexure Delta Stage | https://gitlab.com/openflexure/openflexure-delta-stage | Repo | Longer-travel 3-axis stage with fixed optics. Better when the objective is heavy. |
| Delta-stage paper | https://doi.org/10.1364/OE.450211 | Paper | McDermott et al., Opt. Express 30, 26377 (2022). |
| Delta-stage project page | https://openflexure.org/projects/deltastage/ | Doc | Geometry note: set stage type to SangaStage (Delta) or XY scaling is wrong. |
| Liao open XYZ nanopositioner | https://doi.org/10.1016/j.ohx.2022.e00317 | Paper | HardwareX 11, e00317 (2022). Magnet stick-slip, sub-nm steps, 12 kg horizontal load, €721. |
| Liao design files | https://doi.org/10.17605/osf.io/7fk3u | Doc | OSF deposit linked from that HardwareX paper. |
| Hacker Fab piezo firmware | https://github.com/hacker-fab/piezo-nanopositioner | Repo | ESP-IDF stick-slip controller used with their stage writeup. |
| Hacker Fab piezo mechanics | https://docs.hackerfab.org/home/working-docs/piezoelectric-nanopositioner-wip/piezo-nanopositioner-stick-slip | Doc | 120 V, 1.4 kHz sawtooth on a PDu150. States why the slower BD150 failed. |
| Builder notes for that stage | https://rafafox.com/nanopositioner | Doc | Same hardware, with slew-rate numbers (BD150 12 V/µs, PDu150 38 V/µs). |
| Piezo-flexure PID board | https://github.com/antonysigma/piezo-stage-pid-board | Repo | Closed-loop Z driver: encoder, analog out to a class-A piezo amp, about 50 ms settle on a 250 µm flexure. |

## What this set is actually good for

Hacker Fab plus Faos are the only stacks with CAD, BOM, software, and a DMD controller hack in one place. Hacker Fab is ahead on overlay software (RF-DETR, tiling) and has a measured ~2 µm process. Faos is ahead on a clean DLPC1438 video/SPI interface and a designed-in stick-slip Z. Sub-500 nm overlay is not in either build yet. The moiré papers and Guizar registration code are the measurement layer. Heidelberg’s public numbers (local align ≤250 nm, pneumatic autofocus) and Visitech/Deca (real-time warp and per-die reroute) are the industrial targets those algorithms are chasing.
