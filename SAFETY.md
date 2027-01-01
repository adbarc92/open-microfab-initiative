# Laboratory, Chemical, Optical, & Electrical Safety Policy (`SAFETY.md`)

> [!CAUTION]
> **Read this before ordering hardware, mixing chemicals, or energizing any microfabrication equipment.**
> All designs, process travelers, scripts, and hardware controllers in this repository are provided **AS IS** for educational and research use by qualified individuals operating in properly equipped facilities with local EHS compliance.

---

## 1. Hard Chemical Exclusion Boundary (Enforced in Code)

This initiative is explicitly architected to eliminate the highest-lethality semiconductor chemicals from small labs. The process traveler DRC engine (`chiplet_foundry.oxide_pdk.validate_process_traveler`) **hard-blocks** the following reagents:

- **Hydrofluoric Acid (`HF`, `BOE` / buffered oxide etch):** Never permitted in this flow. Causes fatal systemic hypocalcemia and delayed deep-tissue burns.
- **Pyrophoric Organometallics (`TMA` / trimethylaluminum, `(CH3)3Al`, `DEZ`):** Never permitted. Ignites spontaneously in air and explodes on water contact. Use anodic $\text{Al}_2\text{O}_3$ or non-pyrophoric `BDMADA-Al` only.
- **Pyrophoric / Acutely Toxic Hydride Gases (`SiH4` silane, `PH3` phosphine, `AsH3` arsine, `B2H6` diborane):** Never permitted.
- **TMAH Developers (`TMAH` / tetramethylammonium hydroxide):** Blocked both for acute dermal neurotoxicity and because it strips unanodized aluminum gates. Use metal-ion-free / aluminum-safe buffered developers (e.g., diluted `AZ Developer 1:1`) per SDS.

**Do not bypass or weaken `validate_process_traveler` or `AldSequencer` safety interlocks.**

---

## 2. Specific Physical & Chemical Hazards Still Present in Tier 2 / Co-op Builds

Even without HF, silane, or TMA, a real microfabrication lab involves real hazards:

1. **Tellurium & Selenium Targets (`Te`, `TeSe`, `Se:TeOx`):**
   - Tellurium compounds carry an **OSHA PEL of 0.1 mg/m³** (8-hr TWA) and cause severe systemic toxicity if inhaled or ingested.
   - Sputter only inside a closed vacuum chamber with proper exhaust filtration. Wear nitrile gloves, P100/HEPA particulate protection during target handling or chamber shield cleaning, and dispose of wipes/liners/targets through a licensed hazardous-waste contractor — **never** regular trash or sink drains.
2. **405–410 nm UV Lithography Light & Laser Interlocks:**
   - High-intensity 405–410 nm UV LEDs and laser diodes cause irreversible retinal injury.
   - Operate maskless steppers strictly inside a **light-tight interlocked enclosure** (`MockStepperHardware.enclosure_closed` models the required hardware microswitch that cuts UV power independently of software). Wear certified OD4+ 405 nm eyewear during optical alignment.
3. **High-Voltage Power Supplies, RF Magnetrons & Electroplating:**
   - RF sputtering (13.56 MHz, 300 W) requires shielded coaxial cabling, proper chassis earth grounding, and RF-interlocked darkspace shields.
   - Source-Measure Units (`DualSmuHal`, e.g., Keithley 2400 up to 210 V) and anodization supplies must use hard current/voltage compliance limits and shrouded banana/triax cabling.
   - Acid copper electroplating (SAP RDL) and photoresist strippers/solvents (acetone, IPA, PGMEA, NMP-free alternatives) require a **ducted chemical fume hood** (ANSI/AIHA Z9.5 face velocity 80–100 fpm), flammable-liquid storage cabinet (NFPA 45), eyewash/safety shower, and Class B/C fire extinguisher.
4. **Vacuum Chambers & Cryo/Turbo Pumps:**
   - Inspect viewports for scratches/chips before pump-down (implosion hazard). Never vent a spinning turbomolecular pump abruptly or expose hot filaments to atmosphere.
5. **Thermal / Microfluidic Loops:**
   - Use corrosion-inhibited coolant in all-copper loops (never mix aluminum radiators with copper cold plates — galvanic corrosion clogs 200 µm channels). Always include a hardware flow/over-temperature cutoff before powering a 200 W load.

---

## 3. Software Safety Interlocks Are Not a Substitute for Hardware Interlocks

The Python control modules (`AldSequencer`, `DualSmuHal`, `MockStepperHardware`) implement fail-closed software envelopes and software interlocks, **but software can crash, hang, or lose communication**. Every physical build MUST include independent hardware safety circuits:
- Hardwired enclosure door switches cutting UV LED / laser power directly.
- Normally-closed (`NC`) pneumatic/solenoid precursor valves that fail shut on power loss.
- Hardware E-stop, GFCI/AFCI branch breakers, thermal cutouts, and mechanical pressure relief valves.

---

## 4. Regulatory & Legal Compliance

Before acquiring chemicals, sputter targets, vacuum equipment, or operating a lab:
- Verify local zoning, fire-code (NFPA 45), air-exhaust, and hazardous-waste generator regulations (OSHA 29 CFR 1910.1450 in the US, or your local equivalent).
- Review export-control and dual-use regulations applicable to your jurisdiction before shipping physical hardware or proprietary PDKs internationally.
