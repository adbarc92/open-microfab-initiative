# #3 — Decentralized Chiplet-First Personal Foundry Blueprint

> [!IMPORTANT]
> **Strategic Verdict — Build This First for Useful Compute:** A 5–10 person co-op can stand up an operational local advanced-packaging foundry for **~$60,000 incremental capex** ($6k–$12k/member, assuming access to Tier 2 Hacker Fab lithography + sputter). Separating *transistor fab* (outsourced/purchased silicon) from *system integration* (locally fabricated **15–25 µm semi-additive copper interposers**, **wire-bond/WLCSP assembly**, and **sub-$500 microfluidic liquid cooling**) delivers 10M–1B+ transistor custom computers immediately—while creating the exact physical platform for future adaptive fan-out and open BoW chiplets.

---

## 1. Solving the Bare-Die Sourcing Bottleneck (2025–2026 Reality)

**The Hard Truth:** Catalog bare logic/FPGA/MCU dice with **25–55 µm microbumps** (required by UCIe-A / OpenHBI) do **not** exist at qty 1–100—foundries sell those only as full wafers under NDA. Here are the **three bare-die/chiplet feeding paths that actually work today**:

| Strategy | Pitch | Verified 2025–2026 Economics | Readiness |
|---|---:|---|---|
| **A. Commodity WLCSP-as-Chiplets** | **350–400 µm** | Catalog pricing, **MOQ 1** (DigiKey/Mouser MCUs, PMICs, sensors, `EPC2203` eGaN LGA) | **Immediate (Month 1)** |
| **B. Open-Shuttle Bare Silicon** | **~180 µm** wire-bond | **ChipFoundry `chipIgnite` SKY130:** $14,950 for 100 bare dies (15 mm², 38 IOs -> **$187/working die** @ 80% yield, or $1,495/member across 10 people). **IHP SG13G2:** ~€2,800/mm² open rate (20 bare dies, `bondpad_70x70`) | **Immediate (Custom ASICs)** |
| **C. Pooled Bare-Die Co-op Lots** | 100–250 µm | **Micross/SemiDice** (Everspin 256 Kb–16 Mb MRAM, Wolfspeed/Navitas/SemiQ power die by quote) + prototype saw dicing (GDSI, APD, DISCO Hi-Tec) | **Phase 2 (Memory/Power)** |
| *UCIe-A / OpenHBI Microbump* | *25–55 µm* | *Requires wafer bumping + sub-µm flip-chip (€20k+)* | *Defer* |

* **Why WLCSP + Wire-Bond Wins First:** At 400 µm pitch, WLCSP offers 6.25 contacts/mm² (vs. 59.2/mm² at 130 µm BoW), *but* the vendor already paid for wafer redistribution, bumping, and Known-Good-Die testing. Pair WLCSP commodity compute with custom open-shuttle wire-bonded dies featuring a **BoW-lite** 38-IO perimeter (16 bidirectional data pins + forwarded clock + 4 control + JTAG/BIST + CRC/retry): **16 wires @ 500 Mbps = 8 Gbps (1 GB/s raw)** over simple bond wires!

---

## 2. Open Interconnect Standards vs. Local 15–25 µm RDL

| Standard | Organic/Standard Tier | Advanced Tier | Open RTL Status (2026) | Fit for Personal Foundry |
|---|---|---|---|---|
| **OCP ODSA BoW 2.0** *(Jul 2024)* | **130 µm bump**, **~25 µm L/S**, 2–32 Gbps/wire, **≤25 mm reach**, 1.034 Tb/s/mm, <0.5 pJ/bit | 40 µm bump, ≤5 mm, 5.12 Tb/s/mm | Spec repo (`opencomputeproject/ODSA-BoW`); custom digital PHY straightforward | **BEST FIT** (wire-order edge spec, no rigid bump map) |
| **UCIe 2.0 / 3.0** | **100–130 µm bump**, 16 lanes, ≤25 mm, 28–224 GB/s/mm | 25–55 µm (UCIe-A), 1–25 µm (UCIe-3D) | `ucb-bar/ucie` (Chisel digital + behavioral analog PHY only) | Heavy protocol overhead; UCIe-S viable later |
| **AIB 2.0** | Standard/advanced parallel | 55 µm | `chipsalliance/aib-phy-hardware` (extracted RTL) | Good reference RTL for BoW-lite |
| **OpenHBI v1.0** | — | 40–55 µm Y-pitch, ≤3 mm, 42 data/DWORD | Spec PDF | Defer until microbumps |

---

## 3. Local 15–25 µm Semi-Additive Copper (SAP) Glass Interposer

Fraunhofer IZM (IMAPS 2024) demonstrated 405 nm DMD + Ti/Cu (<100 nm) SAP copper down to 5 µm L/S. A small co-op with Hacker Fab DMD + sputter + acid Cu bath can reliably qualify **25/25 µm production -> 20/20 µm -> 15/15 µm** (avoiding stressed SU-8 and OSAT-only laser-via ABF in favor of **photoimageable polyimide / dry-film PID**).

### Recommended 3-Layer Stack (No Through-Glass Vias Needed)
```text
   WLCSP / Wire-Bonded Bare Dies / SMD Passives
 ════════════════════════════════════════════════
 L3   5–10 µm Cu     Signals, bond fingers (ENEPIG) & WLCSP pads
      10 µm          Photoimageable Polyimide (εr ≈ 3.4 -> nominal 50 Ω)
 L2   8–10 µm Cu     Continuous Ground Plane
      10–15 µm       Photoimageable Polyimide
 L1   10 µm Cu       Power & utility routing (perimeter breakout to carrier PCB)
 ════════════════════════════════════════════════
      500 µm         Flat Borosilicate Glass or Polished Alumina
```

### Step-by-Step SAP Process Traveler & Electroplating Math
1. Clean & plasma-activate glass/alumina -> RF-sputter **15 nm Ti + 75 nm Cu** adhesion/seed layer.
2. Coat/laminate **15–20 µm** plating resist -> expose 20–25 µm openings on 405 nm DMD stepper -> develop & descum.
3. **Acid Copper Electroplate at $J = 2\text{ A/dm}^2$** (20–25 °C, controlled agitation). By Faraday's law ($v = \frac{\eta J M}{2 F \rho}$ at 95% efficiency), plating rate is **$0.419\ \mu\text{m/min}$**:
   * **5 µm Cu = 11.9 min | 8 µm = 19.1 min | 10 µm = 23.9 min.** *(A 100 $\text{cm}^2$ panel at 30% exposed area draws 0.60 A.)*
4. Strip resist -> **two-step selective seed etch** (Cu etch first, then Ti etch). With 100% overetch on a 75 nm seed, isotropic undercut is only **~0.15 µm/side** (20 µm line -> 19.7 µm, -1.5%).
5. Spin/laminate 10 µm polyimide -> expose 40–60 µm vias on 80–100 µm landing pads -> repeat seed/plate for L2 & L3 -> **ENEPIG** finish on wire-bond fingers (or immersion Sn on solder-only pads).

### Quantitative Signal-Integrity & Power-Integrity Budget
For a **$20\ \mu\text{m} \times 5\ \mu\text{m}$ plated Cu trace** over **10 µm polyimide ($\varepsilon_r = 3.4$)**:
* **DC Resistance:** $R = \frac{1.68\times10^{-8}\,(0.01)}{20\times10^{-6}\cdot 5\times10^{-6}} = \mathbf{1.68\ \Omega/\text{cm}}$ (0.84 Ω @ 5 mm; 2.52 Ω @ 15 mm).
* **Microstrip Impedance:** **$Z_0 = 49.5\ \Omega$** (56.4 Ω @ 12.5 µm, 62.3 Ω @ 15 µm), flight time **$5.28\text{ ps/mm}$**, capacitance **$0.107\text{ pF/mm}$**.

| Reach | Trace $R$ | Line $C$ | Distributed $0.5RC$ | Flight Time $t_f$ | Conservative Unterminated | Source-Terminated Target ($R_s + R_{\text{drv}} \approx 50\ \Omega$) |
|---:|---:|---:|---:|---:|---:|---:|
| **5 mm** | 0.84 Ω | 0.53 pF | 0.22 ps | 26 ps | **2 Gbps** ($t_r > 158\text{ ps}$) | **4–8 Gbps** |
| **15 mm** | 2.52 Ω | 1.60 pF | 2.02 ps | 79 ps | **0.5–1 Gbps** ($t_r > 475\text{ ps}$) | **2–4 Gbps** |

* **Design rules:** Maintain $\ge 3H$ (30 µm) trace edge spacing ($5H$ for clocks); length-match forwarded-clock slices within 0.5 mm (2.6 ps skew). Keep high current off fine traces (a 1 mm × 10 µm Cu bus drops 84 mV / 0.42 W at 5 A over 10 mm -> use full power planes + local PoL decoupling).

### Interconnect Evolution: Wire-Bond -> Flip-Chip -> Adaptive Face-Up Fan-Out
* **Wire Bond (Gen 1 — Today):** Used K&S `4524AD` ($5.6k–$15k) or West Bond `7476E` ($13k–$17.5k). A 2 mm bond wire adds **~2 nH** ($X_L = 12.6\ \Omega$ @ 1 GHz, resonates ~2.5 GHz into 2 pF -> clean up to ~0.5–1 Gbps/wire).
* **Flip-Chip Bumps (Gen 2):** 0.075 nH ($0.47\ \Omega$ @ 1 GHz) — unlocks multi-Gbps BoW, requires ≥100–130 µm reflow/ACF or €20k Tresky/Finetech bonder below 80 µm.
* **Adaptive Face-Up Fan-Out (Gen 3 — The Real Prize):** Embed bare dies face-up in planarized cavities -> optically map pad positions (Pillar-1 CV) -> regenerate wafer-unique DMD artwork (Deca style) -> plate copper RDL *directly onto die pads*. **Eliminates both wire-bond inductance AND sub-micron flip-chip placement**!

---

## 4. Sub-$500 3D-Printed Microfluidic Liquid Cooler (200 W / 4-Die Module)

> [!TIP]
> **Avoid Commercial DMLS "Copper" Traps:** Protolabs DMLS copper is `CuNi2SiCr` (~190 W/m·K, less than half pure copper) with ~1 mm enclosed-channel powder traps. While **Holo PureForm** (92% Cu conductivity, 50–100 µm features) and **GRCop-42** (Illinois 2026: 0.113–0.137 K/W) perform brilliantly, the **sub-$500 co-op winner** is a **machined/skived pure copper microchannel cold plate topped with an MSLA 3D-printed removable distribution manifold** (zero resin in the heat-conduction path!).

### $475 Complete Liquid-Cooling Loop BOM
Machined/skived Cu cold plate ($150) + MSLA resin jet/plenum manifold & Viton O-rings ($40) + PWM centrifugal pump ($80) + radiator/fans ($85) + tubing/50 µm filter/reservoir ($55) + TIM/sensors/compliant mounts ($65) = **$475**.

### 4-Die × 50 W (200 W Total) Thermal Stack Calculation
* **Core Geometry:** Four parallel 10 × 10 mm zones; each has **24 microchannels** (200 µm wide × 1.0 mm deep, 200 µm Cu fins, 0.5 mm Cu base, 10 mm flow length).
* **Hydraulics:** Total flow **1,200 mL/min** (300 mL/min/zone) -> $v = 1.04\text{ m/s}$, $D_h = 333\ \mu\text{m}$, $\text{Re} \approx 347$ (laminar), core $\Delta P \approx \mathbf{3.6\text{ kPa}}$ (budget **15–30 kPa** full loop). Water temp rise across block = **2.39 °C**.

| Thermal Resistance Element | Per 50 W Die | 4-Die System Equiv. |
|---|---:|---:|
| 30 µm TIM (5 W/m·K) | 0.060 K/W | 0.015 K/W |
| 0.5 mm Copper Base | 0.0128 K/W | 0.0032 K/W |
| Microchannel Convection ($h \approx 9,000\text{ W/m}^2\text{K}$, 90% fin eff.) | 0.231 K/W | 0.058 K/W |
| Mean Coolant Warming | 0.0239 K/W | 0.006 K/W |
| **Idealized Total** *(16.4 °C die-surface rise)* | **0.328 K/W** | **0.082 K/W** |
| **Practical Budget (with spreading/maldistribution)** | **0.48–0.72 K/W** | **0.12–0.18 K/W** *(24–36 °C rise)* |

*Zero aluminum anywhere in the copper loop; use corrosion-inhibited coolant, 50 µm inline filtration, height-matched Cu pedestals for bond-wire clearance, and hardware flow/temp cutoff.*

---

## 5. $60k Co-op Capital Stack & 6-Month Flagship Build ("Foundry One")

### Incremental Co-op Equipment Budget (Assuming Tier 2 Stepper + Sputter Access)
* Hacker Fab stepper & sputter RDL upgrades: **$6,000** | Used K&S `4524AD` ball bonder: **$10,000**
* SAP acid-Cu plating tank, rectifiers, wet bench, ventilation & waste: **$9,000**
* Dry-film lamination, plasma cleaner, polyimide cure oven, reflow: **$6,000**
* Optical die placement & inspection microscope: **$6,000** | Profilometer & cross-section prep: **$4,000**
* Used high-BW scope / TDR access & test fixtures: **$8,000** | Cooling fab & instrumentation: **$3,000** | Consumables & contingency: **$8,000**
* **Total: $60,000** (**$6,000–$12,000/member** for a 5–10 person collective; defer €20k flip-chip bonder until Gen 2).

### Flagship Deliverable — "Foundry One" (6-Month Execution)
* **Hardware:** 30 × 30 mm 3-layer glass SAP copper interposer (**25/25 µm** production, **20/20 µm** test coupons) integrating **4× catalog WLCSP MCUs (≥100 MHz)** in a 1-coordinator / 3-worker distributed computer (3× dedicated 24 MHz SPI links = 72 Mbps raw with CRC) + **2× reserved 180 µm-pitch wire-bond sites** for the co-op's first SKY130/IHP custom bare dies + separate **200 W <0.18 K/W** liquid-cooled thermal demonstrator.
* **6-Month Schedule:** M1 setup & Cu adhesion coupons -> M2 2-layer RDL/via/TDR qualification -> M3 3-layer RDL + single-MCU bring-up -> M4 4-node cluster + distributed firmware -> M5 200 W thermal demo & reliability -> M6 **10-unit pilot release**.
* **Hard Release Gates:** ≥80% electrical yield across 20 interposers, zero uncorrected errors over $10^{12}$ bits/link, and measured <0.18 K/W thermal resistance at 200 W.
