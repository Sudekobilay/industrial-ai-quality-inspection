# Decision Register

The consolidated plan is the source for this register. Status labels are preserved; a proposal or open item is not an approved implementation choice. Any change to an accepted decision must be recorded through the project's decision/ADR process.

| ID | Topic | Decision / proposal | Status | Resolve by |
|---|---|---|---|---|
| D01 | Project identity | Auditable calibrated inspection decision system (§1.2) | ACCEPTED | — |
| D02 | Research question | Includes prevalence assumptions (§1.3) | ACCEPTED (CORRECTED) | — |
| D03 | MVP boundary | Phase 0 + M0 + M1a + M1b | ACCEPTED (CORRECTED) | — |
| D04 | Primary dataset / first category | MVTec AD, `metal_nut`; expansion in M2 | ACCEPTED | — |
| D05 | Dataset licensing policy | CC BY-NC-SA 4.0; no data in Git (§5.2) | ACCEPTED | — |
| D06 | False-alarm target | α = 0.05 in MVP; infeasible α fails explicitly; α = 0.01 needs n ≥ 99 and a separate decision (§6.2) | ACCEPTED (CORRECTED) | — |
| D07 | Data roles | `fit`, `calib`, `test`; no `dev` in MVP (§5.3) | ACCEPTED (CORRECTED) | — |
| D08 | VisA | Licence discrepancy recorded; re-verify before use | POSTPONED | M3 (if used) |
| D09 | NEU | Separate supervised track only | POSTPONED | — |
| D10 | Architecture | Modular monolith, two planes (§4) | ACCEPTED | — |
| D10b | Security mode | Trusted local single user (§11.2) | ACCEPTED | — |
| D11 | MVP decision policy | Accept / review / input-rejected; no auto-reject (§6.1) | ACCEPTED | — |
| D12 | Model bundle | Contents, backbone pinning, DB-trusted hash (§8) | ACCEPTED (CORRECTED) | — |
| D13 | Inference execution | In-process, bundle loaded once, bounded concurrency (§4.4) | PROPOSED | Before M1b starts (ADR required) |
| D14 | Storage | Local content-addressed filesystem; object storage postponed (§4.5) | PROPOSED | Before M1b starts (ADR required) |
| D15 | Autoencoder | Optional educational baseline | POSTPONED | — |
| D15b | Experiment tracking | File-based run records; MLflow postponed (§11.3) | ACCEPTED | — |
| D16 | anomalib boundary | Adapter-only; leakage and post-processing rules (§5.6) | ACCEPTED (CORRECTED) | — |
| D17 | Frontend | 4 screens; 2 in M1b, 2 in M2 (§9.2) | ACCEPTED (CORRECTED) | — |
| D18 | Replay | Declared environment + numerical tolerance (§8.5) | ACCEPTED | — |
| D19 | Fit/calib ratio | 80/20 (`metal_nut`: 176/44) (§5.4) | PROPOSED | End of M0 |
| D20 | Initial reference model | PaDiM via pinned anomalib (§5.5) | PROPOSED | End of M0 |
| D21 | Raw score principle | Raw, un-normalized, deterministic, recorded in bundle (§5.7) | ACCEPTED | — |
| D21b | Exact raw score definition | Fixed after inspecting the pinned library (§5.7) | OPEN | End of M0, or M1a step 4 |
| D22 | Prevalence scenarios π | Values for review/escape scenarios (§6.6) | OPEN | End of M0 |
| D22a | Operational quantities method | `q_N`, `q_A`, FPR, TPR formulation with stated assumptions (§6.6) | ACCEPTED (CORRECTED) | — |
| D22b | Test-set power reporting | Exact intervals; limits stated (§6.4) | ACCEPTED | — |
| D23 | Repeated-split study | M2, R = 5–10, PaDiM; sensitivity analysis only (§6.4) | PROPOSED | Start of M2 |
| D24 | Accepted image formats | 8-bit L/RGB PNG/JPEG only; EXIF not applied (§11.1) | ACCEPTED (CORRECTED) | — |
| D25 | Input resolution / crop | Reference default, recorded | OPEN | End of M0 |
| D26 | Review outcome labels | `confirmed_normal` / `confirmed_defective` / `needs_second_review` (§10) | ACCEPTED (CORRECTED) | — |
| D27 | Code licence | MIT License; project code only — MVTec AD keeps its separate CC BY-NC-SA 4.0 licence | ACCEPTED | — |
| D28 | Repository visibility | Public from day one | ACCEPTED | — |
| D29 | Python version | Python 3.12.x; `.python-version`: `3.12`; `requires-python = ">=3.12,<3.13"`; dependencies locked in `uv.lock` | ACCEPTED | — |
| D30 | Windows CI job | Add when path-handling code exists | OPEN | M1a |
| D31 | Git workflow and branch conventions | Trunk-based development with short-lived branches, pull requests, Conventional Commits, squash merge; bootstrap exception for first commit(s); `main` protection requires PRs and passing CI and applies to administrators (§14.7) | ACCEPTED | — |
| D32 | Product default threshold | After protocol and review-capacity analysis | OPEN | Post-MVP |
| D33 | Error response format | RFC 9457 Problem Details (§9.1) | PROPOSED | Before the first M1b endpoint |
| D34 | Uncertainty propagation for π-scenarios | Method chosen in M0 (§6.6) | OPEN | End of M0 |
| D35 | Local deployment | Docker Compose (api + db; web when screens exist) | ACCEPTED | — |

## Open technical questions

- Perceptual near-duplicate detection across roles: worth the cost in M1a?
- Exact tolerance values for replay and parity (set when measured, before interpretation).
- Whether calibration-conditional guarantees are worth adding in M3/M4.

## Phase 0 decisions approved for this repository

- Python 3.12.x and `requires-python = ">=3.12,<3.13"` (D29).
- uv manages dependencies and the lockfile.
- Hatchling is approved as the build backend for this implementation task.
- `pytest` and `ruff` are the only development dependencies.
- MIT applies to project code only; datasets retain their own licences (D27).
- Public repository (D28), trunk-based workflow (D31), and modular-monolith architecture (D10).

The approved Hatchling choice records the project owner's implementation approval; it does not change unrelated decision statuses in the consolidated plan.
