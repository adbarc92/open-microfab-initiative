# Security & Safety-Interlock Vulnerability Policy (`SECURITY.md`)

## Scope

This policy covers security vulnerabilities and **safety-interlock defects** in `OpenBarclay/open-microfab-initiative`, with highest priority on:

1. **Chemical / Process Safety DRC Bypasses:** Any input that bypasses HF, BOE, TMA, silane, phosphine, TMAH, or post-TeSe thermal-budget enforcement in `src/chiplet_foundry/oxide_pdk.py`.
2. **Hardware Interlock Bypasses:** Any state transition that permits simultaneous precursor + oxidizer dosing in `src/oxide_metrology/ald_sequencer.py`, out-of-envelope SMU commands in `src/oxide_metrology/instrument_hal.py`, or UV shutter exposure while unaligned / enclosure-open in `src/litho_warp/stepper_hal.py`.
3. **File / Supply-Chain Integrity:** Binary GDSII parser bugs (`src/litho_warp/gds_io.py`), CSV/JSON injection, or unsafe code generation in EDA exports (`nextpnr`/`OpenROAD`).

## Reporting a Vulnerability

**Do not open a public GitHub issue for unpatched safety-interlock or security vulnerabilities.**

Instead, please report privately via:
- **GitHub Security Advisories:** `https://github.com/OpenBarclay/open-microfab-initiative/security/advisories/new`
- **Email:** `security@openbarclay.com`

Include a minimal reproduction script or failing unit test, affected file/line numbers, and impact assessment.

## Response Targets

- **Acknowledgment:** Within 72 hours.
- **Triage & Fix Plan:** Within 7 days for safety-interlock or high-severity issues.
- **Disclosure:** Coordinated disclosure after a patch and regression test are merged.
