# #1 — Tier 1 & Tier 2 Buildable Lab Blueprint (Verified BOM, Floorplan & EHS Spec)

> [!IMPORTANT]
> **Honest Reality Check:** **Tier 1** lands cleanly at **$2,425–$2,598** on an apartment or garage desk. **Tier 2** hits **$25,000** *only* on the surplus vacuum path inside an existing shared makerspace with exhaust/power, and **$35,000** for a self-contained surplus installation in a suitable light-industrial bay. Neither budget covers building a chemical lab from scratch in an ordinary residential garage.

---

## 1. Tier 1 — Bedroom / Garage Desk ASIC & Device Lab ($2,598)

Verified 2025–2026 catalog prices (core ~$1,730) + practical allowances (~$868):

| Subsystem | Verified Part / Model | Supplier | Est. Cost |
|---|---|---|---:|
| **Open-Toolchain FPGA** | Radiona `CS-ULX3S-03` (ECP5 LFE5U-85F) *(alt: `ICEBREAKER-V1_1` $80)* | Mouser | $253 |
| **Oscilloscope (4 ch, 12-bit)** | Rigol `DHO804` (70 MHz) *(alt: Siglent `SDS804X HD` ~€409 ex VAT)* | Rigol NA / TEquipment | $459 |
| **Logic / Protocol Analyzer** | 1BitSquared `GLASGOW-C3` (iCE40HX8K) *(alt: Saleae Logic 8 $499)* | Mouser | $179 |
| **Soldering Iron** | PINE64 `Pinecil V2` | Amazon / PINE64 | $40 |
| **Desktop 3D Printer** | Bambu Lab `A1 mini` (fixtures, ducts, holders) | Bambu US | $219 |
| **Real 130 nm CMOS Silicon** | **Tiny Tapeout SKY130** (1 digital tile €70 + devkit €300 + €15 ship) | Tiny Tapeout / ChipFoundry | ~$420 |
| **Pre-Patterned TFT Substrates** | Ossila `S161-20` (100× ITO OFET substrates, 50 µm channel) | Ossila | $158 |
| **Stereo Microscope** | Trinocular boom stereo microscope (e.g., AmScope SM-4T class)* | Allowance | $300 |
| **Hot-Air Rework + Bench PSU** | Hot-air station ($120*) + current-limited dual bench PSU ($160*) | Allowance | $280 |
| **Fume Extractor, Probes, ESD** | Solder fume extractor ($120*), probes/leads ($100*), ESD mat/consumables ($70*) | Allowance | $290 |
| **Tier 1 Total** | *($2,425 with `ICEBREAKER-V1_1`)* | | **$2,598** |

*Keep 3D printing and soldering strictly outside any future lithography/clean zone.*

---

## 2. Tier 2 — HF-Free Oxide-TFT & CMU Hacker Fab V2.1 Micro-Fab

### Verified Key Part Numbers & Catalog/Surplus Reality
* **Maskless Stepper (`$3,015` base BOM, CMU Hacker Fab V2/V2.1):**
  * Projector: TI `DLPDLCR471TPEVM` (**$999** TI direct / **$1,198.84** Mouser). *Warning:* Shortage alternate `DLP4710EVM-LC` is **$1,559–$1,624** and is **not pin-compatible** (requires Molex `0874381043` LED harness swap per `hacker-fab/stepper-v2-led`).
  * UV LED: 4× Lumileds `L1F3-U400200012000` (410 nm, **$10.50 ea** DigiKey).
  * Camera: Basler `acA1920-40uc` (`106910`, **$609** Basler direct / $699 Edmund).
  * Optics: Base BOM uses $159 Edmund 10× DIN + $736.52 Thorlabs optomechanics. Catalog upgrades: Thorlabs `RMS10X` (0.25 NA, **$449**), `RMS20X` (0.40 NA, **$554**), true violet-band `RMS20X-PF` (0.50 NA fluorite, **$1,568**), chrome calibration target `R1L3S3P` (**$292**).
  * Controller upgrade: Raspberry Pi `Pico 2` (`SC1631`, **$6.12** DigiKey) + `MT6835` magnetic encoder (~$5).
* **Vacuum & Sputtering (Surplus Path vs. New Path):**
  * Turbo station: **Tested used Pfeiffer HiCube 80 (~$3,800 eBay)** vs. new `HiCube 80 Neo` (**$9,500** AJVS).
  * Argon MFC: Alicat `BASIS BC-002L` (**$405**) or used `MC-1SLPM-D` (**$525**) vs. new Lesker `KJLMCH4BAA1` ($1,480).
  * Sputter targets (2" × 1/8", Cu-bonded): IGZO `MSE PRO TA2406` (**$799** — verify 1:1:1 molar ratio on quote!), Tellurium `QSAM` (**$715** bonded / $635 unbonded; TeSe is quote-only).
  * Substrates & chemistry: `UniversityWafer 1432` (100 mm, 300 nm thermal oxide, **$34.90**), conductive `MTI Fm300SOonSIBa100D05C1R0001` (0.001–0.005 Ω·cm, 300 nm oxide, **$109.95**), `AZ 1518` (`1A001518`) + TMAH-free Al-safe `AZ Developer 1:1` (`1000115`, login/quote).
  * Electrical test: Used **Keithley 2400** (**$3,000–$3,900** tested US) or Hacker Fab DIY SMU (**$800**). *(Note: A single K2400 only sweeps 1 terminal—add a secondary programmable bias channel/DAC for $V_G$ sweeps!)*

### Honest Total-Cost Reconciliation (Including ALL Hidden Ancillaries)
*Asterisks (`*`) denote engineering allowances for quote-only / surplus-variable hardware.*

| Subsystem | Lean Shared ($25k) | Complete Surplus ($35k) |
|---|---:|---:|
| Hacker Fab V2.1 base stepper | $3,015 | $3,015 |
| Chrome target (`R1L3S3P`), `RMS20X` (0.40 NA), Pico 2 + MT6835 | Shared / Deferred | $857 |
| Tested used Pfeiffer HiCube 80 pumping station | $3,800 | $3,800 |
| Chamber, KF/CF fittings, gate valve, viewport, feedthroughs* | $2,500 | $2,500 |
| Full-range vacuum gauge + controller* | $850 | $850 |
| Closed-loop water chiller (magnetron + turbo)* | $950 | $950 |
| 2" RF magnetron gun* + used 13.56 MHz 300 W RF gen & matcher* | $4,100 | $4,100 |
| Alicat `BASIS BC-002L` + Ar cylinder, regulator, lines* | $855 | $855 |
| Bonded 2" IGZO target (`TA2406`) + bonded 2" Te target (`QSAM`) | $799 *(Te deferred)* | $1,514 |
| Pre-oxidized conductive Si wafers + Al source, shadow masks, liners* | $1,010 | $1,210 |
| DIY SMU ($800) / Used Keithley 2400 + secondary bias ($3,300) | $800 | $3,300 |
| Probe station, manipulators, shielded cabling* | $450 | $950 |
| HEPA FFU clean-hood, amber >500 nm lighting, vibration isolation* | $650 | $950 |
| Ducted 4-ft fume hood + exhaust provision* | $400 *(shared)* | $3,000 |
| Electrical circuits, safety interlocks, wet bench, DI, hotplates/oven* | $1,350 *(shared)* | $3,150 |
| Initial hazardous-waste pickup contract* | $600 | $850 |
| Freight, tax, seals, spares* + contingency | $2,871 | $3,149 |
| **Tier 2 Total** | **$25,000** | **$35,000** |
| **Combined Tier 1 + Tier 2** | **$27,598** | **$37,598** |

*Budget **$2,000–$5,000/yr** recurring opex for Ar gas, resist/developer, wafers, pump oil/seals, and haz-waste pickup.*

> [!WARNING]
> **Top 3 Budget Traps:**
> 1. **Vacuum integration multiplier:** A $3,800 used turbo becomes a **$13,055** deposition system once you add the chamber, KF/CF plumbing, gate valve, gauge, chiller, gun, RF generator/matcher, and gas line.
> 2. **Building HVAC & electrical:** Ducting a 4-ft hood + makeup air + dedicated 240 V circuits can easily consume $10k if the bay doesn't already have them.
> 3. **Premature optics upgrades:** Defer the $1,568 fluorite objective and $895 Pillar-1 sub-500 nm kit until you routinely resolve 2 µm resist lines and measure real TFT transfer curves.

---

## 3. Physical Floorplan (12 × 16 ft / 192 sq ft Makerspace Bay)

Designed for one active operator with continuous 36-inch egress and physical partitioning between dust/vibration sources and lithography:

```text
                      NORTH — 12 ft
        ┌───────────────────┬───────────────────┐
        │ Z1: CLEAN LITHO   │ Z2: VACUUM/SPUTTER│
        │ 6 × 8 ft          │ 6 × 8 ft          │
        │                   │                   │
        │ HEPA FFU + Amber  │ Sputter Chamber   │
        │ Hacker Fab V2.1   │ RF Gen + Matcher  │
        │ Isolated Table    │ Chiller + Ar Tank │
        ├──── partition ────┼───────────────────┤
 16 ft  │ Z4: METROLOGY     │ Z3: WET & ANODIZE │
        │ 6 × 8 ft          │ 6 × 8 ft          │
        │                   │                   │
        │ Dark Probe Box    │ 4-ft Ducted Hood  │
        │ SMUs + Rigol Scope│ 1 mM Citric Bath  │
        │ ESD Bench         │ DI + Flame Cabinet│
        └────── EXIT ───────┴───────────────────┘
                      SOUTH
```

* **Z1 (Litho):** 24–30" deep vibration-isolated bench, enclosed HEPA laminar FFU, verified >500 nm amber lighting; mechanically decoupled from vacuum pumps.
* **Z2 (Vacuum):** Floor-mounted sputter frame, restrained upright Ar cylinder, externally vented backing-pump exhaust, hardwired RF interlock on cooling/vacuum fault.
* **Z3 (Wet/Anodize):** 4-ft ducted fume hood on exterior wall (480–600 CFM for 80–100 fpm at 18" sash + engineered makeup air). Segregated solvent, alkaline developer, and 1 mM citric-acid anodization trays.
* **Z4 (Metrology):** Grounded ESD bench, dark shielded probe enclosure, short low-noise triaxial/coax leads.

---

## 4. Electrical, Ventilation & EHS Safety Spec

* **Preliminary Circuit Schedule** *(validate against exact equipment nameplates before wiring)*:
  * **4× 120 V / 20 A dedicated:** (A) Stepper/camera/FFU; (B) Probe/SMUs/scope; (C) Wet bench/small hotplates; (D) Vacuum pumps/controls.
  * **3× 240 V / 20 A dedicated:** (E) 13.56 MHz RF generator/matcher; (F) Water chiller; (G) Dedicated 250 °C process oven.
  * **Dedicated exhaust circuit (H):** Stays ON during emergency power-off (EPO) of process tools.
* **Chemical & Contamination Rules:**
  * **Flammables:** UL flammable cabinet; cap total solvent inventory ≤5 gal (confirm local fire code). Remember: a recirculating HEPA FFU does **not** remove solvent vapor—all resist spinning/stripping goes inside the ducted hood.
  * **Developer:** Verify TMAH-free SDS (`AZ Developer 1:1`); alkaline splash PPE + eyewash/shower still mandatory.
  * **Te/Se Chamber Maintenance:** Never dry-brush, use compressed air, or run a household vacuum inside a Te-coated chamber. Vent under local exhaust, wipe wet or use hazardous-dust HEPA vac under written SOP, and bag liners/wipes.
* **Segregated Waste Streams (6 closed, secondary-contained drums — zero drain disposal):**
  *(A)* Non-chlorinated solvents/resist; *(B)* Chlorinated solvents (avoid if possible); *(C)* Aqueous alkaline developer; *(D)* Metal-bearing aqueous rinses/citric bath; *(E)* Te/Se-contaminated solids/wipes; *(F)* IGZO debris/filters/wipes.

---

## 5. 90-Day Commissioning & First-Transistor Roadmap

*Starts once procurement and facility safety sign-offs are complete:*

| Days | Milestone | Hard Go / No-Go Gate |
|---|---|---|
| **1–7** | Tier 1 bring-up + FPGA testbench | Verified digital loopback & calibrated SMU/scope readings |
| **8–15** | Assemble Hacker Fab V2.1 + align | Repeatable focus & ≤2 µm positioning error across test field |
| **16–23** | `AZ 1518` dose/focus matrix on glass | Clean 2 µm L/S resolved at 5 field locations |
| **24–30** | Metal liftoff test patterns | ≥90% intact lines, zero systematic bridging |
| **31–40** | Sputter pumpdown, leak test & interlocks | Base pressure **≤5 × 10⁻⁶ Torr**, stable isolation, RF fault-shutoff verified |
| **41–48** | Ar plasma + witness film uniformity | 30-min stable run, low reflected RF power, ≤10% thickness variation |
| **49–60** | 15 V citric-acid Al anodization MIM caps | ≥80% functional caps, leakage **≤1 µA/cm²** at operating field |
| **61–70** | Sputtered IGZO on conductive Si/300 nm $\text{SiO}_2$ | Repeatable thickness + measurable gate-modulated channel conduction |
| **71–80** | **Gen A TFTs** (20–50 µm channels, S/D liftoff) | ≥5 working TFTs, **$I_{\text{on}}/I_{\text{off}} \ge 10^4$**, $I_G < 1\%\,I_D$ |
| **81–90** | Reproducibility + start **Gen B glass** | Two consecutive reproducible IGZO lots + addressable bottom-gate glass test structures |

*(Treat **Gen C TeSe complementary inverters** as Campaign 2 after dedicated Te containment/controls are signed off, and defer Pillar-1 sub-500 nm upgrades until Gen B yield is repeatable.)*
