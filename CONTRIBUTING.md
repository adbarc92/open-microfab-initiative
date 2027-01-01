# Contributing to the Open Microfab Initiative

Welcome! This project is building an open, reproducible, HF-free/TMA-free path to decentralized microfabrication and chiplet integration — spanning computational lithography, defect-tolerant EDA, thin-film metrology, oxide CMOS PDKs, microfluidic cooling, and lab hardware blueprints.

You do **not** need a cleanroom to contribute. Almost every module in `src/` runs purely on Python + NumPy + SciPy + NetworkX with zero proprietary dependencies.

---

## 1. Local Development Setup

We use [`uv`](https://docs.astral.sh/uv/) for deterministic Python environments (`pyproject.toml` + `uv.lock`, Python `>=3.11`):

```bash
git clone https://github.com/OpenBarclay/open-microfab-initiative.git
cd open-microfab-initiative
uv sync --dev

# Run linter, full test suite, and end-to-end pre-hardware sign-off
uv run ruff check src tests
uv run pytest -v
uv run open-microfab verify
```

To regenerate the full pre-hardware tapeout, EDA, CAD, SPICE, and procurement bundle into `artifacts/`:

```bash
uv run open-microfab build-all --out artifacts
```

---

## 2. Repository Architecture

| Path | Ownership & Purpose |
|---|---|
| `src/litho_warp/` | Binary GDSII I/O, Moiré alignment, Brown-Conrady distortion warp, Fourier-optics OPC, stepper HAL, OPU focus loop, flexure OpenSCAD |
| `src/defect_router/` | Spatially correlated `DefectSea`, multiplexed BIST, PathFinder 2-layer adaptive router, geometry DRC/LVS verifier, 4-bit NAND2 ALU simulator, `nextpnr`/`OpenROAD`/GDS exports |
| `src/oxide_metrology/` | Oxide-TFT I–V/TLM extraction + `ngspice` export, Keithley 2400 / `uSMU` compliance HAL, normal reflectometry, oblique ellipsometry, IGZO/TeSe CMOS inverter & ring-oscillator ODE solver, lock-in IR thermography, fail-closed `BDMADA-Al` ALD sequencer |
| `src/chiplet_foundry/` | Anodic-$\text{Al}_2\text{O}_3$ / HF-free traveler DRC, 8-mask Gen 1 CMOS GDSII test coupon, SAP Cu plating & 50 Ω microstrip SI, BoW-lite padring/eye/CRC-16 ARQ, 200 W microfluidic cooler solver + OpenSCAD, procurement CSV BOMs |
| `src/open_microfab_cli/` | Unified `open-microfab` CLI (`build-all`, `verify`, `bom`) |
| `blueprints/` & `resources/` | Hardware lab BOMs, R&D dossiers, chiplet foundry design, and verified 2024–2026 open literature/repo indices |
| `SPECS.md` & `SPECS_P2.md` | Authoritative module contracts and numerical acceptance tolerances |

---

## 3. High-Impact Ways to Contribute

### Software, Physics & EDA (No Hardware Needed)
- **KLayout / OpenLane / `nextpnr` Live Drivers:** Connect `artifacts/gen1_oxide_cmos_coupon.gds` and `artifacts/nextpnr_blackout.py` to live KLayout DRC decks and `nextpnr-himbaechel` / OpenROAD CI flows.
- **OPC & Stepper Drivers:** Add multi-defocus process-window OPC (Bossung curves), real `hacker-fab/stepper` USB/DMD hardware backend adapters, and camera calibration notebooks.
- **Compact Models:** Add Verilog-A / OpenVAF OSDI oxide-TFT compact models (trapped-charge / stretched-exponential bias stress) alongside the Level-1 `ngspice` exporter.
- **More Synthesized Defect-Tolerant Cores:** Extend `defect_router.cpu_sim` from the 4-bit NAND2 ripple adder to an 8-bit ALU or minimal 8-bit RISC core routed on a 94%-yield fabric.

### Hardware Bring-Up & Wet-Bench Replication
- **Tier 1 Desk Validation (\$2,598):** Run physical Keithley/`uSMU` sweeps on pre-patterned ITO TFT substrates or Tiny Tapeout SKY130 chips through `oxide_metrology` and open a **Hardware Replication Report** issue with real measurements.
- **Sub-500 nm Hacker Fab Upgrade (\$895):** Machine `artifacts/xy_flexure_mount.scad`, assemble the OPU Z-focus sensor, and report measured 10k-site overlay vs. our Monte Carlo budget (`450.6 nm` p99.73).
- **200 W Cold Plate (\$475):** Machine `artifacts/microfluidic_coldplate_200w.scad`, MSLA-print the manifold, and log real pressure drop (`ΔP`) and thermal resistance ($R_\theta$) vs. `solve_microchannel_cooler`.
- **Gen 1 HF-Free Oxide CMOS Bring-Up:** Expose `artifacts/gen1_oxide_cmos_coupon.gds`, verify citric-acid anodic $\text{Al}_2\text{O}_3$ breakdown/ellipsometry (`19.5 nm`), and share real IGZO/TeSe transfer curves.

### Documentation & Procurement
- Keep supplier part numbers and surplus pricing current in `src/chiplet_foundry/procurement.py` (never invent part numbers — use `TBD` for unquoted allowances).
- Add verified open-access papers, university cleanroom SOPs, or KiCad PCB designs to `resources/`.

---

## 4. Engineering & Safety Standards for Pull Requests

1. **Branching:** Branch from `main` using `feat/<topic>`, `fix/<topic>`, or `docs/<topic>`.
2. **Deterministic Physics Tests:** Every algorithmic change must include deterministic `pytest` tests (`np.random.default_rng(seed)`) validating physical/mathematical invariants — not just smoke checks.
3. **Never Weaken Safety Interlocks:** Changes touching `oxide_pdk.py`, `ald_sequencer.py`, `instrument_hal.py`, or `stepper_hal.py` must preserve or strengthen fail-closed behavior and include negative/adversarial tests. See [SAFETY.md](SAFETY.md).
4. **Zero Lint Warnings & Clean CI:** Run `uv run ruff check src tests`, `uv run pytest -v`, and `uv run open-microfab verify` before opening a PR.
5. **Cross-Platform Hygiene:** Use `Path(...).as_posix()` in serialized manifests and LF (`\n`) line endings so Linux, macOS, and Windows produce identical artifacts.
6. **Licensing:** By submitting a pull request, you agree your contributions are licensed under the repository's multi-license terms in [LICENSE](LICENSE) (`Apache-2.0` for code, `CERN-OHL-P-2.0` for hardware CAD/GDS/BOMs, `CC-BY-4.0` for docs).
