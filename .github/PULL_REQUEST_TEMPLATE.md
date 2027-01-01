## Summary
- What does this PR add or fix?
- Which spec (`SPECS.md` / `SPECS_P2.md`) or roadmap item does it address?

## Verification
- [ ] `uv run ruff check src tests examples` passes with 0 errors
- [ ] `uv run pytest -v` passes with deterministic seeded tests
- [ ] `uv run open-microfab verify` passes (`PRE-HARDWARE SIGN-OFF: PASS`)
- [ ] If artifacts changed, regenerated via `uv run open-microfab build-all --out artifacts`

## Safety & License Checklist
- [ ] No chemical DRC (`oxide_pdk.py`) or hardware interlock (`ald_sequencer.py`, `instrument_hal.py`, `stepper_hal.py`) checks were weakened or bypassed
- [ ] Contributions comply with the repository multi-license terms in `LICENSE` (`Apache-2.0` / `CERN-OHL-P-2.0` / `CC-BY-4.0`)
