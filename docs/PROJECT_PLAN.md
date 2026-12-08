# INDUSTRIAL AI QUALITY INSPECTION PLATFORM

## Consolidated Project Plan — Version 2

**Version:** 2.1 — Targeted consistency and technical correction pass over V2 (no redesign)
**Date:** 2026-12-08
**Supersedes:** `INDUSTRIAL_AI_CONSOLIDATED_PROJECT_PLAN_V2.md` (V2), which superseded `INDUSTRIAL_AI_CONSOLIDATED_PROJECT_PLAN.md` (V1). Changes from V2 are listed in §12.2.
**Inputs:** `INDUSTRIAL_AI_PROJECT_PROPOSAL.md`, `CLAUDE_PROJECT_EVALUATION_AND_IMPROVEMENTS.md`, V1 consolidated plan, second independent review (findings K1–K8 and correction proposals)
**Status:** Planning document. **Nothing described here has been implemented.** No repository, file, model, API, dataset copy or feature exists yet unless a later commit proves otherwise.

---

## 0. How to Read This Document

### 0.1 Decision status labels

Every decision in this document carries exactly one status:

| Label | Meaning |
|---|---|
| **ACCEPTED** | Approved direction. Changing it requires a new ADR or a decision-register entry. |
| **ACCEPTED (CORRECTED)** | Approved direction whose wording or technical detail was corrected in V2 (mostly from review findings K1–K8). |
| **PROPOSED** | Concrete recommendation awaiting explicit project-owner approval. Must not be treated as final. |
| **OPEN** | Unresolved; requires evidence, an experiment or a decision before the milestone that depends on it. |
| **POSTPONED** | Deliberately excluded from the MVP; may be revisited after the stated milestone. |
| **NON-GOAL** | Explicitly out of scope for this project. |

The full register is in §16. Where a section states a decision, it references the register ID (e.g., `[D06]`).

### 0.2 Implementation status

This document uses four implementation states for any capability: **planned → implemented → tested → deployed**. As of this version, every capability is **planned**.

### 0.3 Language policy

- Source code, identifiers, API names, commit messages and technical documentation: **English**.
- Explanations and instructions to the developer in chat: **Turkish**.

---

## 1. Project Identity and Vision

### 1.1 Name

- Project: **Industrial AI Quality Inspection Platform**
- Repository: **`industrial-ai-quality-inspection`** — ACCEPTED

### 1.2 Identity — ACCEPTED `[D01]`

> An auditable visual inspection system that converts anomaly-detection scores into calibrated inspection decisions, routes uncertain cases to human review, preserves the model, data, preprocessing and policy provenance of every inspection, and studies how its calibration behaves under changing image-acquisition conditions.

The project is **not** presented as a collection of anomaly-detection models or as a web interface around a pretrained model. Its distinctive focus is the complete, traceable path from image to decision to human review.

### 1.3 Central research and engineering question — ACCEPTED (CORRECTED) `[D02]`

> At a controlled false-alarm target on normal products, how do different anomaly-detection methods affect defect detection, human-review workload and escaped-defect risk **under explicitly stated production-prevalence assumptions** — and how does this operating behaviour change under image-acquisition shifts?

Correction from V1: review workload and escape risk cannot be read from the benchmark test set because its defect ratio is artificial (see §6.6, finding K4).

### 1.4 What the project may honestly claim

At most: a research-informed, reproducible, locally deployable prototype evaluated on public benchmark data, with documented statistical limitations. It may **not** claim real-factory deployment, certification, commercial readiness, guaranteed detection, or generalization to unseen production conditions.

---

## 2. Problem Definition

Manufactured parts must be inspected for visible defects (scratches, dents, contamination, deformation, missing features). Manual inspection is repetitive and inconsistent; rule-based automation is brittle when appearance varies and defects are rare or unknown in advance.

Unsupervised (one-class) anomaly detection learns what *normal* looks like from defect-free images and flags deviations. Public benchmarks show such methods rank anomalies well, but a ranking score is not an inspection decision. A deployable inspection aid needs:

1. A **decision policy** with a stated and measured false-alarm behaviour.
2. A **human review path** for uncertain or failed cases.
3. **Provenance**: which model, data, preprocessing and policy produced each decision.
4. An honest account of **statistical uncertainty** and of what breaks under acquisition shift.

This project addresses those four needs on public benchmark data.

---

## 3. System Capabilities

Status column refers to roadmap placement, not implementation (nothing is implemented).

| # | Capability | Milestone | Status |
|---|---|---|---|
| C1 | Dataset manifest, integrity checks, deterministic splits, leakage checks | M1a | ACCEPTED |
| C2 | Synthetic test fixture (no licensed data needed for CI) | M1a | ACCEPTED |
| C3 | Reference anomaly model behind a project-owned adapter (raw scores) | M1a | ACCEPTED; model choice PROPOSED `[D20]` |
| C4 | Split-conformal calibration of the acceptance threshold (α = 0.05) | M1a | ACCEPTED (CORRECTED) `[D06]` |
| C5 | Evaluation report for one MVTec AD category | M1a | ACCEPTED |
| C6 | Immutable, hashed model bundle with builder and verifier | M1a | ACCEPTED (CORRECTED) `[D12]` |
| C7 | Safe image ingestion | M1b | ACCEPTED (CORRECTED) `[D24]` |
| C8 | Online inference with a verified bundle | M1b | ACCEPTED; execution model PROPOSED `[D13]` |
| C9 | Append-only persistence of inspections, predictions, decisions, reviews, audit events | M1b | ACCEPTED |
| C10 | Image and artifact storage (proposed: local content-addressed filesystem) | M1b | PROPOSED `[D14]` |
| C11 | Human review endpoint and two initial screens | M1b | ACCEPTED |
| C12 | Replay of a stored inspection within a declared tolerance | M1b | ACCEPTED |
| C13 | Own PaDiM implementation with stage-wise parity tests | M2 | ACCEPTED |
| C14 | Repeated fit/calibration split study; multi-category, multi-method comparison | M2 | PROPOSED `[D23]` |
| C15 | Inspection Detail and Models screens | M2 | ACCEPTED |
| C16 | Controlled synthetic shift experiments; calibration-validity analysis | M3 | ACCEPTED |
| C17 | Score-drift and golden-sample monitoring; input-quality checks | M3 | ACCEPTED |
| C18 | Optional depth (MVTec AD 2, disagreement routing, zero-shot baseline, auth + hosted demo, ONNX latency) | M4 | POSTPONED |

**MVP definition — ACCEPTED (CORRECTED) `[D03]`:** the MVP is complete when Phase 0, M0, M1a and M1b meet their acceptance criteria (§13). M2 and later are post-MVP.

---

## 4. Architecture

### 4.1 Style — ACCEPTED `[D10]`

A **modular monolith**: one backend process, one frontend build, one PostgreSQL database, a local filesystem blob store. No microservices, distributed queues or orchestration without a measured need recorded in an ADR.

### 4.2 Two planes, one shared core — ACCEPTED

```
OFFLINE (research / model production)            ONLINE (inspection)
CLI: manifest → split → fit → calibrate           FastAPI → services → repositories → PostgreSQL
     → evaluate → report → build bundle                      │
                    │                                        ├─ InferenceEngine (verified bundle; execution model [D13] PROPOSED)
                    ▼                                        └─ BlobStore (storage approach [D14] PROPOSED)
              MODEL BUNDLE ───── registered (hash stored in DB) ─────►
Both planes import the same `insp_core` package: imaging, preprocessing, adapters, policy, metrics, bundle.
```

The online service never trains or calibrates. Offline and online code share the same preprocessing and decision-policy implementation, which prevents training/serving skew by construction; a test will assert offline and online scores agree for the same image and bundle (M1b).

### 4.3 Intended package direction (not created in Phase 0)

| Package | Responsibility | Created in |
|---|---|---|
| `insp_core` | Pure domain logic: imaging, preprocessing, model adapters, calibration/policy, metrics, bundles, data manifests | Phase 0 (empty package only); content from M1a |
| `insp_experiments` | Offline CLI, experiment configs, reports | M1a |
| `insp_service` | FastAPI app, services, repositories, DB models, migrations, storage | M1b |
| `web/` | React + TypeScript frontend | M1b |

Dependency rule — ACCEPTED: `insp_core` imports neither `insp_experiments` nor `insp_service`. Enforcement method (simple import test or import-linter) — OPEN, decided in M1a.

### 4.4 Inference execution — PROPOSED `[D13]`

Proposal: in-process inference, bundle loaded once at start-up, CPU-bound work in a small bounded thread pool, request concurrency limited. A separate worker only after measurements justify it.

**Approval gate:** `[D13]` must be ACCEPTED, and recorded in an ADR, before M1b implementation starts (§13.7).

### 4.5 Storage — PROPOSED `[D14]`

Proposal: filesystem content-addressed blob store (`blobs/ab/cd/<sha256>`), atomic writes, hash verification, no user-supplied names on disk, no overwrite of existing content, explicit retention policy (defined in M1b). PostgreSQL stores metadata and hashes only. Object storage POSTPONED.

**Approval gate:** `[D14]` must be ACCEPTED, and recorded in an ADR, before M1b implementation starts (§13.7). Until then, no ADR presents this storage approach as accepted (§14.2).

---

## 5. Data and ML Strategy

### 5.1 Primary dataset — ACCEPTED `[D04]`

**MVTec AD**, first category `metal_nut`. Expansion to `screw` and one texture category (`carpet` or `grid`) in M2.

Counts used for planning (from published dataset statistics; **must be verified against the downloaded files in M1a**): `metal_nut` — 220 normal training images, 22 normal test images, 93 anomalous test images (four defect types).

### 5.2 Licensing — ACCEPTED `[D05]`

- MVTec AD is distributed under **CC BY-NC-SA 4.0** (non-commercial, share-alike, attribution).
- No dataset images, masks or derived image files are committed to the repository.
- Split definitions are published as file identifiers + seed + manifest hash, not as copies.
- `docs/DATASETS.md` records source URL, licence, download date, checksums and citation.
- Nothing in the project implies commercial usability of models trained on this data.
- This is not legal advice; commercial use requires contacting the dataset owners.
- The project's own code is licensed under the **MIT License** `[D27]`. The MIT licence covers project code only; it does not relicense MVTec AD or any other dataset, which keep their own licences.

Other datasets:

| Dataset | Status | Note |
|---|---|---|
| VisA | POSTPONED `[D08]` | Official AWS Open Data record and official repository state CC BY 4.0; some secondary documentation states CC BY-NC-SA 4.0. Record the discrepancy and follow the official source after re-verification at time of use. |
| MVTec AD 2 | POSTPONED (M4 option) | Real lighting shifts; ~30 GB; part of test ground truth is server-evaluated only. Verify licence on the official page before use. |
| NEU Surface Defect | POSTPONED `[D09]` | Defect-only images (no normal class), supervised task, no explicit licence found. Separate research track only. |

### 5.3 Data roles — ACCEPTED (CORRECTED) `[D07]` (finding K7)

| Role | Source | Use | MVP |
|---|---|---|---|
| `fit` | `train/good` subset | Fit the model (Gaussian statistics, memory bank, …) | Yes |
| `calib` | `train/good` subset, disjoint from `fit` | Calibrate the acceptance threshold only | Yes |
| `test` | Official `test/` (normal + anomalous) | Final evaluation only | Yes |
| `dev` | — | Hyperparameter tuning, `t_reject` selection | **No.** Introduced only by a separate approved decision |

Rules:

- Hyperparameters are fixed **before** evaluation, using published or reference-implementation defaults, and recorded in the experiment configuration.
- Every pre-declared configuration evaluated on `test` is reported. No configuration is selected because of its `test` result; if a selection is ever needed, it requires a `dev` role and a new decision.
- The official test set is not split in the MVP: with 22 normal test images in `metal_nut`, splitting would make both halves statistically meaningless.
- No file may appear in more than one role; no file from `test/` may enter `fit` or `calib` (automated check).
- Near-duplicate detection across roles where practical (M1a: exact hash; perceptual hash OPEN).

### 5.4 Fit/calibration split — PROPOSED `[D19]`

80/20 random split of `train/good` with a recorded seed. For `metal_nut`: 176 `fit` / 44 `calib`. Consequences are quantified in §6.

### 5.5 Initial reference model — PROPOSED `[D20]`

**PaDiM** via a pinned reference implementation (anomalib), wrapped in a project-owned adapter.

Rationale: (1) it becomes the parity reference for the own implementation in M2; (2) its fitted state (per-position mean and covariance) is small; (3) its only random component (channel selection) can be fixed by seed; (4) PatchCore's pre-coreset memory bank is estimated at ~1 GB float32 for 220 images under typical settings (WideResNet-50 layers 2+3, 224 px input — an estimate, not a measurement), which is tight on a laptop GPU with ~4 GB VRAM.

PatchCore and EfficientAD: reference implementations in M2. Autoencoder: optional educational baseline, POSTPONED `[D15]`. DRAEM, WinCLIP: M4 options.

### 5.6 Anomalib boundary and leakage prevention — ACCEPTED (CORRECTED) `[D16]` (finding K5)

anomalib (Apache-2.0) is used only behind project-owned adapters. Requirements before adoption:

1. Pin an exact version; record Python and PyTorch compatibility.
2. Project URL: `https://github.com/open-edge-platform/anomalib` (the project moved from the former `openvinotoolkit` organization; re-verify when pinning).
3. **Validation split:** do not use validation modes that reuse or sample the test set (e.g., `same_as_test`, `from_test`). The default must be checked for the pinned version and set explicitly. The project's own data roles (§5.3) are the only source of truth.
4. **Post-processing:** disable library-internal score normalization and adaptive thresholding for the scores used in calibration. The adapter returns **raw** scores.
5. **Checkpoints:** library checkpoints are Lightning `.ckpt` files (pickle-based). Required tensors are exported to `safetensors` and the model is rebuilt through the adapter. This is explicit M1a work.
6. **Weights:** pretrained backbone weights must not be downloaded implicitly at service start-up (see §8).
7. Adapter-level tests assert that the adapter never reads `test` data during fit or calibration.

### 5.7 Raw anomaly score definition — principle ACCEPTED `[D21]`; exact definition OPEN `[D21b]`

- **Accepted principle:** the image-level score used for calibration and decisions is a raw, un-normalized score produced deterministically by the bundle's adapter, and its exact definition is stored in the bundle (`model_config.json`).
- **Open detail `[D21b]`:** the exact definition (e.g., maximum of the pixel anomaly map after the reference implementation's smoothing, before any normalization) is fixed in M1a after inspecting the pinned library version. The same definition must be used offline and online.

### 5.8 Model adapter contract — ACCEPTED

Adapters declare capabilities (image score, anomaly map, alignment sensitivity, determinism), input specification (size, channels, dtype, normalization, colour order), and method/version metadata. Contract tests: output shape and dtype, finite values, determinism under declared conditions, anomaly-map dimensions aligned to input. No universal monotonicity requirement (any such behaviour is an experiment, not a contract).

---

## 6. Evaluation and Calibration Methodology

`docs/protocol.md` (written in M0) is the binding version of this section.

### 6.1 Decision policy (MVP) — ACCEPTED `[D11]`

| State | Condition | Reason code |
|---|---|---|
| `AUTO_ACCEPT` | `score ≤ t_accept` | `score_below_accept` |
| `REVIEW_REQUIRED` | `score > t_accept` | `score_above_accept` |
| `REVIEW_REQUIRED` | inference or preprocessing failed, or model unavailable | `inference_error`, `preprocessing_error`, `model_unavailable` |
| `INPUT_REJECTED` | invalid or unsupported image | `invalid_image` |

- No automatic rejection in the MVP. A three-way policy with `t_reject` is POSTPONED until a `dev` role exists.
- `input_out_of_distribution` is **reserved**; it is not emitted until input-quality checks exist (M3).
- No failure path may produce `AUTO_ACCEPT`.
- Reason codes describe the system path, not the physical state of the part.

### 6.2 Split-conformal acceptance threshold — ACCEPTED (CORRECTED) `[D06]` (findings K1, K2)

Given `n` calibration scores `s_(1) ≤ … ≤ s_(n)` from `calib` (normal images only) and target level α:

- `k = ceil((1 − α)(n + 1))`
- If `k > n`: **calibration fails with an explicit error.** No finite valid threshold exists at that α. The code must never silently return an infinite or maximum-based threshold.
- Otherwise `t_accept = s_(k)`; an image is flagged when `score > t_accept`.

**Guarantee and its scope.** If calibration scores and a future normal image's score are exchangeable, then `P(score > t_accept) ≤ 1 − k/(n + 1) ≤ α`. This inequality holds with ties under the stated flagging rule. A matching lower bound (`≥ α − 1/(n + 1)`) additionally requires continuous scores without ties. The guarantee is **marginal**: it holds on average over the random choice of calibration set.

**MVP target: α = 0.05 only.** α = 0.01 requires `n ≥ 99`. With an 80/20 split, no MVTec AD category reaches that size (the largest training set, `hazelnut`, gives n ≈ 78). α = 0.01 is POSTPONED and requires a separate decision about calibration size.

**For `metal_nut` (n = 44, α = 0.05):** k = 43, so `t_accept` is the second-highest calibration score, and the marginal bound is `2/45 ≈ 0.044`. Consequences:

- One unusual calibration image can move the threshold substantially. The protocol requires reporting the calibration score distribution.
- **Calibration-conditional variability:** define the *conditional false-alarm probability* of a threshold as `FA(t) = P(score > t | t)`, i.e., the probability that a new normal image is flagged once the threshold `t` has been fixed.
  - For **one realized calibration set**, `t_accept` is fixed and `FA(t_accept)` is a **fixed but unknown number**. It is not random and has no distribution of its own.
  - **Across random calibration sets** drawn from the same normal population, `FA(t_accept)` varies from draw to draw. Under continuous, i.i.d. normal scores, its sampling distribution is `Beta(n − k + 1, k)`; for `metal_nut` this is `Beta(2, 43)`, whose mean `2/45 ≈ 0.044` equals the marginal bound above.
  - Interpretation of ≈ 0.057: if the calibration procedure were repeated with independent calibration sets of size 44, about 5.7% of the resulting thresholds would have a conditional false-alarm probability above 0.10. It is **not** the probability that the one threshold actually computed has a false-alarm probability above 0.10; that statement is either true or false and is unknown.
  - Reports must state this, and must not present 0.044 as the false-alarm rate of the deployed threshold.
- Calibration-conditional (training-conditional) guarantees exist in the literature (Bates et al., 2023) but are not required for the MVP; they are documented as a limitation and a possible M2/M3 extension.

**What the guarantee does not cover:**

- It bounds false alarms on **normal** parts only. It says nothing about recall or missed defects.
- It assumes exchangeability between `calib` images and future normal images. Acquisition shift breaks this assumption (studied in M3).
- It is not a factory false-alarm rate.

### 6.3 Exchangeability between calibration and test normals — ACCEPTED (CORRECTED)

`calib` images come from `train/good`; verification uses `test/good`. Their exchangeability is **assumed, not established**. The protocol compares the two score distributions (e.g., a two-sample test plus a plot). With 22 test normals, such a test can only reveal gross differences; a non-significant result does **not** confirm exchangeability. (Correction to the second review, which implied a check could confirm it.)

### 6.4 Statistical power of the test set — ACCEPTED (CORRECTED) `[D22b]` (finding K3)

Observed false-alarm rates on `test/good` are reported with **exact (Clopper–Pearson) confidence intervals**. Planning values (one-sided 95% upper bounds):

| Category | Test normals | 0 false alarms → upper bound | 1 false alarm → upper bound |
|---|---|---|---|
| `metal_nut` | 22 | ≈ 0.127 | ≈ 0.198 |
| `screw` | 41 | ≈ 0.070 | ≈ 0.111 |
| `carpet` | 28 | ≈ 0.101 | ≈ 0.159 |

Consequence: the MVTec AD test set alone **cannot confirm** a 5% false-alarm target for any single category. The report must say so explicitly.

A complementary study is the repeated-split study (M2, PROPOSED `[D23]`): R random partitions of `train/good` into `fit` / `calib` / held-out normal evaluation, refitting each time. It uses only normal training images and never touches `test`. Its interpretation is limited:

- The repetitions draw from the **same pool of about 220 images**, so their partitions overlap. Results from different repetitions are **correlated**, not independent observations.
- The study measures **sensitivity** of the threshold and of the observed false-alarm rate to the choice of partition — i.e., partitioning and calibration variability.
- It does **not** increase the sample size of the official test set, does **not** narrow the confidence intervals in the table above, and must not be pooled as R × n new observations.
- Its held-out normal images come from `train/good`; it therefore says nothing new about exchangeability with `test/good` (§6.3).

### 6.5 Metrics — ACCEPTED (CORRECTED)

**Image level:** AUROC; Average Precision; FPR and TPR (recall) **at the calibrated threshold** (not "TPR at a fixed FPR", which cannot be set reliably with 22 test normals).

**Pixel level:** pixel AUROC; AU-PRO with the integration limit stated (primary: FPR ≤ 0.30, the MVTec AD convention). Golden reference: the official MVTec AD evaluation code. Equality between the project's metric code, anomalib's metric code and the official code is tested, not assumed.

**Reporting rules:** define unit of analysis, averaging, threshold procedure and split for every metric; report per category and per defect type; never combine image-level and pixel-level numbers; report per-seed values and dispersion for stochastic methods; report failed or excluded runs.

### 6.6 Review workload and escape risk — method ACCEPTED (CORRECTED) `[D22a]` (finding K4); π values OPEN `[D22]`; uncertainty method OPEN `[D34]`

Benchmark test sets have artificial defect ratios (`metal_nut`: 93 of 115 test images are anomalous). Operational quantities are therefore computed from separately measured rates and an **assumed production prevalence π**, never from the benchmark's own defect ratio.

**Population (denominator).** All quantities are per product whose image **passed ingestion**. Images rejected at ingestion (`INPUT_REJECTED`) are never auto-accepted; they represent re-acquisition work, are reported as a separate rate, and are excluded from the formulas below.

**Quantities.**

| Symbol | Meaning |
|---|---|
| π | Assumed production defect prevalence among ingested products |
| `q_N` | Probability that a normal product is routed to review by an error state (`inference_error`, `preprocessing_error`, `model_unavailable`) |
| `q_A` | Same probability for a defective product |
| FPR | Probability that a normal product is flagged, **among successfully processed** normal products, at the calibrated threshold |
| TPR | Probability that a defective product is flagged, **among successfully processed** defective products (recall) |

**Paths.** Each ingested product follows exactly one path: (a) error state → `REVIEW_REQUIRED`; (b) processed and flagged → `REVIEW_REQUIRED`; (c) processed and not flagged → `AUTO_ACCEPT`. Because FPR and TPR are conditional on successful processing, the processed share is multiplied by `(1 − q)`. No product is counted twice.

```
P(review | normal)     = q_N + (1 − q_N) · FPR
P(review | defective)  = q_A + (1 − q_A) · TPR

review_rate(π)              = (1 − π) · [q_N + (1 − q_N) · FPR]  +  π · [q_A + (1 − q_A) · TPR]
escaped_defects_per_10k(π)  = 10000 · π · (1 − q_A) · (1 − TPR)
false_alarm_reviews_per_10k(π) = 10000 · (1 − π) · (1 − q_N) · FPR
```

**Assumptions (stated wherever these numbers appear):**

1. Every error state routes to review (true by §6.1); no error path yields `AUTO_ACCEPT`.
2. Error occurrence is independent of whether the image would have been flagged, given its class. If errors concentrate on unusual images, the formulas are approximations.
3. "Escaped" counts only defective products that are **auto-accepted**. Reviewer mistakes on reviewed products are not modelled; the formulas do not assume human review is perfect, they simply do not cover it.
4. FPR and TPR come from benchmark measurements at the calibrated threshold and carry the uncertainty described in §6.4; this uncertainty is propagated (method `[D34]`, decided in M0).
5. On benchmark data, errors are expected to be rare or absent, so class-specific `q_N` and `q_A` cannot be estimated. The MVP reports a pooled error rate `q` with an exact interval and uses `q_N = q_A = q` as an explicit simplifying assumption. With `q = 0`, the formulas reduce to `(1 − π)·FPR + π·TPR` and `10000·π·(1 − TPR)`.

These formulas apply to the MVP two-outcome policy only. π scenarios (e.g., 0.5%, 2%, 10%) are OPEN `[D22]` and are labelled as assumptions wherever they appear.

### 6.7 Failure analysis — ACCEPTED

Structured taxonomy: pose/alignment, illumination/reflection, background/clutter, tiny or thin defect, low-contrast defect, global/structural defect, benign variation, annotation ambiguity, acquisition/decoding problem. Labels require observed evidence. Failure galleries reference file IDs; dataset images are not committed.

### 6.8 Repeated runs — ACCEPTED

Multiple seeds where the method is stochastic (PaDiM channel selection; PatchCore coreset; EfficientAD training). Three seeds is the initial target; deterministic methods need one run plus a determinism check.

---

## 7. PaDiM Implementation and Parity (M2) — ACCEPTED (CORRECTED)

The own PaDiM implementation is a learning and engineering deliverable. Parity with the reference is demonstrated, never assumed. Required conditions:

1. **Identical backbone weight file**, verified by hash (torchvision and timm weights for the same architecture name may differ).
2. **Identical random channel indices**, taken from the reference and injected into the own implementation.
3. Identical input preprocessing, feature layers, feature resizing/concatenation, covariance regularization, distance computation, map interpolation/smoothing and image-score aggregation, each documented.
4. **Stage-wise comparison** with a tolerance per stage: extracted features → per-position mean/covariance → Mahalanobis map → upsampled/smoothed map → image score. The first diverging stage locates the error.
5. Comparison on **CPU in float64** to avoid GPU non-determinism.
6. Equal AUROC is **not** evidence of parity (different maps can produce equal AUROC). Metric agreement is checked only after stage-wise agreement.
7. Tolerances are defined before the comparison is run; any irreducible difference is documented with its cause.

---

## 8. Model Bundle Design — ACCEPTED (CORRECTED) `[D12]` (finding K6)

### 8.1 Purpose

A model bundle is an immutable, self-describing directory that contains or pins everything needed to reproduce a model's scores and decisions. It is the unit of registration, activation, rollback and replay.

### 8.2 Intended contents

```
model_bundle/
├── manifest.json          # file list + SHA-256 of every file; provenance fields below
├── model.safetensors      # fitted tensors (e.g., PaDiM means/covariances, channel indices)
├── model_config.json      # method, adapter version, backbone identity, layers, raw score definition
├── preprocessing.json     # resize/crop, colour handling, normalization, grayscale→3-channel rule
├── calibration.json       # α, n, k, t_accept, flagging rule, tie convention, calib split ID
├── decision_policy.json   # policy version and state/reason-code mapping
└── model_card.md          # intended use, data, licence constraints, limitations
```

Exact files depend on the method and are finalized in M1a.

### 8.3 Required provenance fields

- Dataset manifest hash, split seed and split ID; experiment config hash; Git commit (and dirty flag).
- **Backbone identity and weight-file SHA-256**, plus its source. Weights are stored locally; the service performs no network download at start-up.
- Adapter/code version and versions of Python, PyTorch, anomalib, Pillow and NumPy.
- Raw score definition (`[D21]` principle; exact definition `[D21b]`).

### 8.4 Integrity and trust

- **Integrity:** SHA-256 of every file is verified before activation and before loading.
- **Trusted reference:** the hash recorded in the database at registration time is the trusted value. The manifest inside the bundle is not trusted on its own, because whoever can modify the bundle can modify its manifest.
- **Integrity ≠ authenticity:** hashing detects corruption and unregistered changes; it does not prove who created the bundle. Signing is NON-GOAL for the local MVP.
- `safetensors` makes tensor loading free of code execution, but configuration files, custom code and dependencies remain part of the trust boundary. Arbitrary pickle deserialization is forbidden; if `torch.load` is unavoidable, use `weights_only=True`, verify the hash first, and document the exception.
- Published bundles are never modified; a change creates a new bundle.

### 8.5 Replay — ACCEPTED `[D18]`

A stored inspection can be re-scored from its original image hash and bundle hash in the **declared reproducibility environment** (pinned dependencies, CPU) within a **declared numerical tolerance**. Bit-for-bit identity across hardware, drivers or library versions is not promised.

---

## 9. Backend and Frontend Direction

### 9.1 Backend (M1b) — ACCEPTED

Python, FastAPI, Pydantic, PostgreSQL, SQLAlchemy, Alembic.

Logical entities: `product_type`, `model_bundle`, `inspection`, `prediction`, `decision`, `review`, `audit_event`.

- Predictions, decisions, reviews and audit events are **append-only**. A re-run creates a new prediction row; a changed review creates a new review row that references the one it supersedes.
- The active-bundle pointer per product type is **mutable** and every change is recorded as an audit event. The database is therefore not described as fully immutable.
- The "current state" of an inspection is derived (latest decision + latest review), not stored as an editable column.
- Additions from the second review: a consistency check that the inspection's product type matches the bundle's category; an idempotency key for uploads; an `operator_id` field even in single-user mode.

Initial endpoint direction (schemas designed in M1b):

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/v1/inspections` | Upload and inspect an image |
| GET | `/api/v1/inspections/{inspection_id}` | Inspection details with provenance |
| GET | `/api/v1/inspections` | List and filter |
| GET | `/api/v1/inspections/{inspection_id}/anomaly-map` | Anomaly map, if supported |
| POST | `/api/v1/inspections/{inspection_id}/reviews` | Append a human review |
| GET | `/api/v1/reviews/queue` | Pending reviews |
| GET | `/api/v1/model-bundles` | Registered bundles |
| GET | `/api/v1/product-types` | Product categories and active bundles |
| GET | `/health`, `/ready` | Liveness; readiness = DB reachable + bundle verified and loaded |

Structured error responses; RFC 9457 Problem Details is PROPOSED.

### 9.2 Frontend — ACCEPTED (CORRECTED) `[D17]`

React + TypeScript. Four screens in total, delivered in two steps:

| Screen | Milestone |
|---|---|
| Upload & Result | M1b |
| Review Queue | M1b |
| Inspection Detail (image, anomaly map, score, reason code, provenance, review history) | M2 |
| Models (bundles, hashes, active status, activation history) | M2 |

Before the React screens exist, FastAPI's generated API documentation is used for manual testing. Broad analytics dashboards are POSTPONED.

---

## 10. Human Review Workflow — ACCEPTED (CORRECTED) `[D26]` (finding K8)

An inspector opens a pending inspection, sees the original image, anomaly map (if available), score, decision, reason code and bundle/policy version, and records one outcome:

| Outcome | Meaning |
|---|---|
| `confirmed_normal` | The inspector judges the part to be normal |
| `confirmed_defective` | The inspector judges the part to be defective |
| `needs_second_review` | The inspector cannot decide; another review is required |

Labels describe the **part**, not agreement with the model (V1's `approved`/`rejected` were ambiguous). An optional note may be added. Defect-type labels and region annotations are POSTPONED.

The system preserves the original prediction, the automated decision, each review event, `operator_id` and timestamps. Reviewer feedback never triggers retraining (NON-GOAL for the MVP; any future use requires validation, versioning and approval).

---

## 11. Security and Reproducibility Principles

### 11.1 Image ingestion — ACCEPTED (CORRECTED) `[D24]`

- Request-body and file-size limits; maximum decoded pixel count (explicit decompression-bomb limit).
- File type determined by decoding, never by extension or client MIME type.
- **MVP accepts only 8-bit single-channel (L) or RGB images in PNG or JPEG.** Other modes and bit depths are rejected with an explicit error, not converted. (Narrowed from V1: this removes silent-conversion risk instead of handling high bit depth.)
- EXIF orientation is recorded but **not applied automatically**.
- Single-channel images are converted to three channels only inside the bundle-declared preprocessing (some MVTec AD categories are reported to be grayscale; verify after download).
- The original bytes are stored unchanged and hashed; preprocessing never replaces them.
- No user-supplied filename touches the filesystem.

### 11.2 Service security (MVP) — ACCEPTED `[D10b]`

Trusted local single-user deployment, documented as such. Controlled error responses without stack traces or paths; secrets outside source control; bounded inference concurrency and timeouts; audit events for activation and review. Authentication and roles are POSTPONED (M4), not declared unnecessary for hosted or multi-user use.

### 11.3 Reproducibility

- Locked dependencies (`uv.lock`); Python 3.12.x pinned in the repository (`.python-version`: `3.12`; `requires-python = ">=3.12,<3.13"`) `[D29]`.
- Each experiment run records config, Git commit, dirty flag, environment, dataset manifest hash, split ID, seeds, metrics and per-image scores.
- File-based run records; MLflow POSTPONED `[D15b]`.
- Determinism documented per method; parity and replay tests run on CPU.

### 11.4 Repository hygiene

No datasets, masks, model weights, bundles, run outputs, secrets, virtual environments or machine-specific configuration in Git. Data lives outside the repository and is referenced by an environment variable (§14.6).

---

## 12. Corrections

### 12.1 Corrections to the second review (introduced in V2)

The following statements from the second review were imprecise and are corrected in this document:

| # | Second review said | Correction |
|---|---|---|
| R1 | Score-distribution comparison could "check" exchangeability | It can only reveal gross violations; with 22 test normals, absence of a significant difference does not confirm exchangeability (§6.3). |
| R2 | `review_rate(π) = (1−π)·FPR + π·recall` | Error-state routing must be included. V2's additive term `e` was itself imprecise (it could double-count); replaced in V2.1 by the class-conditional formulation with `q_N`, `q_A` (§6.6). |
| R3 | "Official test set evaluated once per pre-declared configuration" | Strengthened: all pre-declared configurations are reported, and none is selected by its test result (§5.3). |
| R4 | Beta(2, 43) tail probability stated without its assumptions | It assumes continuous, i.i.d. normal scores. V2's wording ("describes one fixed calibration set") was wrong; V2.1 corrects it: the Beta law describes variation **across** calibration sets; for one realized set the conditional false-alarm probability is fixed but unknown (§6.2). |
| R5 | Grayscale categories stated as fact | Unverified; must be checked after download (§11.1). |
| R6 | anomalib default `same_as_test` implied for MVTec AD | Verified only in documentation of another datamodule; the pinned MVTec AD default must be checked and set explicitly (§5.6). |
| R7 | PatchCore memory figure presented without qualification | It is an estimate under stated settings, not a measurement (§5.5). |
| R8 | Conformal bound stated without the tie caveat | Upper bound holds with ties under `score > t`; the lower bound needs continuity (§6.2). |
| R9 | First review suggested re-encoding uploads to PNG | Superseded: original bytes are kept unchanged (§11.1). |

### 12.2 Changes from V2 to V2.1

This version is a consistency and correction pass. No technology, dependency, feature or architectural change was introduced, and no requirement was removed.

| # | Section | Change |
|---|---|---|
| U1 | §6.2 | Beta(n − k + 1, k) re-interpreted as the distribution of the conditional false-alarm probability **across** calibration sets; for one realized set that probability is fixed but unknown. Numbers (Beta(2, 43), ≈ 0.057) unchanged. |
| U2 | §6.6 | Review workload and escaped defects reformulated with `q_N`, `q_A`, FPR and TPR among successfully processed products; denominator and assumptions stated; no double counting. `INPUT_REJECTED` handled separately. New register entry `[D22a]` for the method. |
| U3 | §6.4 | Repeated splits described as overlapping, correlated resamples that measure partitioning sensitivity; they do not enlarge the test set. |
| U4 | §13 | Calendar ranges recomputed as focused hours ÷ (8–12 h/week), plus an explicit allowance for zero-progress weeks. V2's MVP total "~175–310 h" and "~5–8 months" were inconsistent with 8–12 h/week; the exact sum of the milestone rows is 174–310 h (14.5–38.75 working weeks; ≈ 4–12 calendar months with the stated allowance). |
| U5 | §14.2, §14.5, §14.6 | `.env.example` removed from Phase 0; it is created in M1a with the first environment variable. |
| U6 | §4.5, §14.2, §16 | ADR-0004 (storage) no longer created in Phase 0; written only when `[D14]` is accepted. |
| U7 | §13.4, §14.7, §16 | `[D31]` added to Phase 0's required decisions; branch-protection criterion made conditional on repository visibility and GitHub plan. |
| U8 | §3, §4.2, §4.4, §4.5, §13.7, §16 | `[D13]` and `[D14]` consistently labelled PROPOSED, with an approval gate before M1b. |
| U9 | §5.7, §16 | `[D21]` split into principle (ACCEPTED) and exact definition `[D21b]` (OPEN), so each entry has one status. |
| U10 | §16 | Missing register entry restored: `[D35]` local deployment with Docker Compose (accepted in V1, referenced in M1b, absent from the V2 register). |
| U11 | §13.5, §13.6 | M0 acceptance criteria and M1a dependencies list the specific decisions that must be resolved; M1a scope references `[D20]` instead of presenting PaDiM as final. |

---

## 13. Revised Milestone Roadmap

### 13.1 Capacity assumption

One developer, part-time alongside university coursework and other commitments: **planning value 8–12 focused hours per week**, with weeks of near-zero progress during exam periods and holidays.

Estimates are derived in two steps, so that they cannot be shortened by rounding:

1. **Working weeks** = focused hours ÷ weekly hours. Lower bound = low hours ÷ 12; upper bound = high hours ÷ 8. These are weeks in which work actually happens.
2. **Calendar time** = working weeks ÷ the share of calendar weeks that are working weeks. Planning assumption: 75–85% of calendar weeks are working weeks (i.e., 15–25% are near-zero weeks for exams, holidays or illness). Lower bound = working-week low ÷ 0.85; upper bound = working-week high ÷ 0.75.

The milestone figures are planning values, not commitments. All estimates are revised at the end of each milestone using actual recorded hours; if actual weekly hours are lower than 8, every calendar figure grows proportionally.

### 13.2 Why the phase structure differs from the requested minimum

A separate **M0 — Research Protocol** is inserted between Phase 0 and M1a. Phase 0 is mechanical (repository, tooling, conventions) and must not contain ML decisions; M1a must not start without a binding protocol, because calibration, splits and metrics depend on it. Keeping M0 separate prevents Phase 0 from absorbing research work and prevents M1a from starting on undecided methodology.

### 13.3 Summary

| Milestone | Focus | Focused hours | Working weeks (8–12 h/wk) | Calendar weeks (incl. 15–25% zero-progress weeks) | MVP? |
|---|---|---|---|---|---|
| Phase 0 | Repository foundation | 12–25 | 1.0–3.1 | 1.2–4.2 | Yes |
| M0 | Research protocol and decisions | 12–25 | 1.0–3.1 | 1.2–4.2 | Yes |
| M1a | Offline core | 70–120 | 5.8–15.0 | 6.9–20.0 | Yes |
| M1b | Online inspection | 80–140 | 6.7–17.5 | 7.8–23.3 | Yes |
| **MVP total** | | **174–310** | **14.5–38.8** | **17.1–51.7 (≈ 4–12 months)** | |
| M2 | Credible evaluation | 90–160 | 7.5–20.0 | 8.8–26.7 | No |
| M3 | Robustness and monitoring | 70–130 | 5.8–16.3 | 6.9–21.7 | No |
| M4 | Optional depth (max. two items) | 40–120 | 3.3–15.0 | 3.9–20.0 (time-boxed) | No |

The MVP row is the sum of its milestone rows (hours) and follows the same formulas (weeks). The upper MVP bound (~12 months) is a realistic outcome if weekly hours stay near 8 and exam periods are long; it is not a worst case. Milestones are sequential, so the total cannot be shortened by working on milestones in parallel.

### 13.4 Phase 0 — Project Foundation

**Objective:** a clean, documented, reproducible repository skeleton with working tooling and an agreed workflow — and no ML or application code.

**Scope:** GitHub repository; local directory; Python toolchain (uv, Ruff, Pytest); minimal package; CI running lint and a smoke test; documentation skeleton; ADRs for already-accepted architecture decisions; decision register; Git workflow; AI-workflow instructions (`AGENTS.md`); dataset policy document (no data).

**Deliverables:** files listed in §14.2, including `LICENSE` (MIT, `[D27]`), `.python-version` (`3.12`, `[D29]`) and `uv.lock`; first green CI run on `main`; branch protection on `main` per the accepted Git workflow (§14.7, `[D31]`).

**Dependencies — all Phase 0 decisions are ACCEPTED; Phase 0 can begin:**

| Decision | Accepted value | Used for |
|---|---|---|
| `[D27]` code licence | MIT License (project code only; datasets keep their own licences) | `LICENSE`, README licence section |
| `[D28]` repository visibility | Public from day one; branch protection is available on every GitHub plan, including GitHub Free, for public repositories | Repository creation; branch protection |
| `[D29]` Python version | Python 3.12.x; `.python-version`: `3.12`; `requires-python = ">=3.12,<3.13"`; dependencies locked in `uv.lock` | `.python-version`, `pyproject.toml`, `uv.lock`, CI |
| `[D31]` Git workflow | Trunk-based, short-lived branches, pull requests, Conventional Commits, squash merge; bootstrap exception for the first commit(s) | `docs/DEVELOPMENT.md`, PR template, branch protection settings |

**Acceptance criteria:**
1. `git clone` + `uv sync --locked` + `uv run pytest` + `uv run ruff check` + `uv run ruff format --check` succeed on the developer's Windows machine and in CI, using Python 3.12.x (`[D29]`).
2. CI runs on every pull request to `main` and on pushes to `main`.
3. Protection of `main` (the repository is public per `[D28]`, so protection is available; workflow per `[D31]`): after the bootstrap commit(s) and the first green CI run, a branch protection rule or ruleset on `main` requires a pull request and a passing CI status check, and is configured to apply to administrators too (by default, rules do not bind repository admins, and the solo developer is the admin).
4. `.gitignore` excludes data, weights, bundles, runs, secrets and environments (verified by trying to stage a dummy `.safetensors` and a file under `data/`).
5. `README.md` states the project purpose, current status ("planning / foundation — no features implemented"), setup steps, and the licence position: project code under MIT (`[D27]`), datasets under their own licences (MVTec AD: CC BY-NC-SA 4.0) and not included in the repository.
6. `docs/PROJECT_PLAN.md` (this document), `docs/DECISIONS.md`, ADR-0001 to ADR-0003, `docs/DATASETS.md`, `docs/DEVELOPMENT.md` and `AGENTS.md` exist and are consistent with each other and with the decision register (§16).
7. `[D27]` (MIT), `[D28]` (public from day one), `[D29]` (Python 3.12.x) and `[D31]` (accepted Git workflow) are recorded as ACCEPTED in `docs/DECISIONS.md`.
8. No ML dependency (PyTorch, anomalib, OpenCV) and no service dependency (FastAPI, SQLAlchemy) is installed yet.

**Out of scope:** dataset download, manifests, models, calibration, API, database, Docker, frontend, `protocol.md` content (M0).

**Estimated effort:** 12–25 focused hours (1.0–3.1 working weeks; 1.2–4.2 calendar weeks, §13.1).

**Risks:** over-engineering the skeleton; Windows path and line-ending issues; spending time on tooling polish.

### 13.5 M0 — Research Protocol and Decisions

**Objective:** a binding `docs/protocol.md` and resolution of the decisions M1a depends on.

**Scope:** data roles; fit/calib ratio `[D19]`; α and feasibility rule `[D06]`; flagging and tie convention; raw score principle `[D21]` and the procedure for fixing its exact definition `[D21b]`; metric definitions and golden references; reporting rules; π scenarios `[D22]` and uncertainty propagation `[D34]`; statistical-power statement; reference model `[D20]`; input resolution policy `[D25]`; dataset acquisition procedure and checksum recording. Short check of the anomalib version to pin.

**Deliverables:** `docs/protocol.md` v1; updated `docs/DECISIONS.md`; ADR for the reference model if `[D20]` is accepted; M1a task list (GitHub issues).

**Dependencies:** Phase 0 complete.

**Acceptance criteria:**
1. The M1a-blocking decisions `[D19]`, `[D20]`, `[D22]`, `[D25]` and `[D34]` are ACCEPTED. `[D21b]` is either ACCEPTED or explicitly scheduled for M1a step 4 (after inspecting the pinned library). `[D30]` is scheduled for M1a.
2. The protocol states the calibration formula, feasibility rule, marginal-vs-conditional caveat, exchangeability assumption and test-set power limits.
3. The protocol forbids every identified leakage path (§5.3, §5.6).
4. Reviewed by the developer and one independent review (Claude) before M1a starts.

**Out of scope:** any code beyond what Phase 0 created.

**Estimated effort:** 12–25 focused hours (1.0–3.1 working weeks; 1.2–4.2 calendar weeks, §13.1).

**Risks:** analysis paralysis — time-box to the estimate; anything non-blocking is deferred as OPEN.

### 13.6 M1a — Offline Core

**Objective:** produce the first honest, reproducible evaluation of one method on `metal_nut` and a verified model bundle, entirely through CLI tooling.

**Scope (in order):**
1. Dataset manifest and split CLI with integrity and leakage checks (first M1a task).
2. Deterministic synthetic fixture generator for CI.
3. Safe image loading and bundle-declared preprocessing (offline use).
4. Reference-model adapter for the model accepted under `[D20]` (proposed: PaDiM via pinned anomalib) returning raw scores; library validation and post-processing configured per §5.6; exact raw score definition `[D21b]` fixed and recorded if not already decided in M0.
5. Export of fitted tensors to `safetensors`; adapter rebuild.
6. Split-conformal calibration with feasibility check (α = 0.05).
7. Evaluation: image and pixel metrics, FPR/TPR at threshold with exact intervals, calibration score distribution, π-scenario table (§6.6).
8. Bundle builder and verifier (§8), including backbone weight pinning.
9. Evaluation report in `docs/experiments/`.

**Deliverables:** `insp_core` modules for data, imaging, adapter, calibration, metrics, bundle; `insp_experiments` CLI; first report; one verified bundle (stored outside Git); `.env.example` documenting the data-root variable (§14.6), with the matching `.gitignore` exception.

**Dependencies:** M0 protocol accepted, including `[D19]`, `[D20]`, `[D22]`, `[D25]`, `[D34]`; dataset downloaded locally with recorded checksums; anomalib version pinned.

**Acceptance criteria:**
1. Real `metal_nut` counts are verified and recorded; discrepancies with §5.1 are reported.
2. Manifest and split hashes are reproducible; leakage checks pass and are tested.
3. Calibration refuses infeasible α; tested with synthetic inputs.
4. Adapter contract tests and a "never reads test data during fit/calibration" test pass.
5. Metric code agrees with the official MVTec evaluation code on fixed inputs within a stated tolerance.
6. The report contains every item required by the protocol, including limitations.
7. Bundle verification detects a modified file (tested).
8. Full pipeline runs on the synthetic fixture in CI without licensed data.

**Out of scope:** API, database, frontend, own PaDiM, other models, other categories, repeated-split study.

**Estimated effort:** 70–120 focused hours (5.8–15.0 working weeks; 6.9–20.0 calendar weeks, §13.1).

**Risks:** anomalib API/version friction; Lightning checkpoint export; PyTorch/CUDA setup on Windows (mitigation: CPU path is sufficient for PaDiM on `metal_nut`); metric discrepancies with the official code.

### 13.7 M1b — Online Inspection

**Objective:** a locally deployable service that inspects an uploaded image with a verified bundle, records everything append-only, and supports human review.

**Scope:** FastAPI app; PostgreSQL schema and Alembic migrations; image and artifact storage implemented according to the accepted `[D14]` (proposed: content-addressed filesystem blob store); safe ingestion (§11.1); bundle registration, verification and activation with audit events; inference according to the accepted `[D13]` (proposed: in-process, bounded concurrency); decision policy; inspection persistence; review endpoint and queue; replay test; Docker Compose `[D35]` (api + db; web added when screens exist); React Upload & Result and Review Queue screens.

**Deliverables:** `insp_service`; migrations; `web/` with two screens; `docker-compose.yml`; API and integration tests; local demo instructions using a synthetic-fixture bundle; ADRs for `[D13]` and `[D14]` (and `[D33]` if adopted).

**Dependencies:**
- M1a bundle format and verifier; preprocessing and policy code from `insp_core`.
- **Entry gate:** `[D13]` and `[D14]` must be ACCEPTED and recorded in ADRs before any M1b implementation task starts. `[D33]` (error format) must be decided before the first API endpoint is implemented. If a proposal is rejected, the M1b scope and estimate are revised before work begins.

**Acceptance criteria:**
1. Documented `docker compose up` brings the system up on a clean machine; demo runs on the synthetic fixture.
2. Upload → decision → review works through the API and the two screens.
3. Each inspection records image hash, bundle hash, preprocessing and policy versions.
4. A review creates a new record; the original prediction and decision are unchanged (tested).
5. Malformed, oversized, unsupported-mode and high-bit-depth images are rejected with structured errors (tested).
6. The service refuses to activate or load a bundle whose hash does not match the database record (tested).
7. Offline and online scores agree for the same image and bundle; replay passes within tolerance (tested).
8. No failure path yields `AUTO_ACCEPT` (tested).
9. CI runs integration tests against PostgreSQL.

**Out of scope:** authentication, Inspection Detail and Models screens, analytics, batch processing, object storage, monitoring.

**Estimated effort:** 80–140 focused hours (6.7–17.5 working weeks; 7.8–23.3 calendar weeks, §13.1). Frontend and Docker on Windows are the usual overruns.

**Risks:** scope creep in the UI; database migration churn; Windows/Docker friction; asynchronous upload handling.

**MVP complete** when Phase 0, M0, M1a and M1b acceptance criteria are met.

### 13.8 M2 — Credible Evaluation (post-MVP)

**Objective:** defensible, multi-method, multi-category evidence and the own PaDiM implementation.

**Scope:** own PaDiM with stage-wise parity (§7); repeated fit/calib/held-out-normal split study `[D23]`; PatchCore and EfficientAD via reference adapters; categories `screw` and `carpet`/`grid`; seeds and dispersion; failure taxonomy; Inspection Detail and Models screens.

**Deliverables:** own PaDiM module and parity tests; parity report; repeated-split report; multi-method, multi-category evaluation report; two additional screens.

**Dependencies:** MVP complete; `[D23]` ACCEPTED; `[D30]` resolved; reference adapters for PatchCore and EfficientAD pinned to versions compatible with the existing environment.

**Acceptance criteria (summary):** parity report with per-stage tolerances; repeated-split report presented as a partitioning-sensitivity analysis (§6.4), not as additional test evidence; comparison tables with per-category and per-defect-type results; π-scenario trade-off curves per method (§6.6); screens complete.

**Out of scope:** robustness, monitoring, new datasets.

**Estimated effort:** 90–160 focused hours (7.5–20.0 working weeks; 8.8–26.7 calendar weeks). **Risks:** PatchCore memory on available hardware; EfficientAD training time; parity debugging.

### 13.9 M3 — Robustness and Monitoring (post-MVP)

**Objective:** measure how acquisition shifts affect scores, false alarms and review workload, and detect calibration invalidity.

**Scope:** controlled synthetic shifts (brightness, contrast, blur, noise; geometric only if justified) with stated severities; observed-vs-nominal false-alarm analysis; score-distribution monitoring; golden-sample checks; input-quality checks enabling `input_out_of_distribution`; VisA only after licence re-verification.

**Deliverables:** robustness report; monitoring components and their documentation; input-quality checks.

**Dependencies:** M2 complete (comparison baseline); shift types and severities defined in a protocol amendment before experiments run.

**Acceptance criteria (summary):** robustness report separating synthetic from real shift; monitoring demonstrated on controlled scenarios; limitations of unlabelled monitoring stated.

**Out of scope:** real factory data; automatic recalibration in production.

**Estimated effort:** 70–130 focused hours (5.8–16.3 working weeks; 6.9–21.7 calendar weeks). **Risks:** over-interpreting synthetic results; monitoring false positives.

### 13.10 M4 — Optional Depth (time-boxed)

Choose at most two: MVTec AD 2 real lighting shift; disagreement-based review routing; zero-shot baseline (e.g., WinCLIP); authentication + hosted demo; ONNX latency study; calibration-conditional guarantees. Plus final presentation: README, architecture diagram, protocol, model cards, results, threats to validity, short demo.

**Dependencies:** M3 complete for robustness-related options; each chosen option gets its own decision-register entry and scope before work starts.

**Estimated effort:** 40–120 focused hours (3.3–15.0 working weeks; 3.9–20.0 calendar weeks), time-boxed. Every option is POSTPONED until explicitly chosen.

---

## 14. Phase 0 Repository Setup Plan

Everything in this section is **planned**; nothing exists yet.

### 14.1 Principles

- Create only what Phase 0 needs. Future packages and files (`insp_experiments`, `insp_service`, `web/`, `migrations/`, `fixtures/`, `docs/protocol.md`, `docs/experiments/`, `.env.example`, `docker-compose.yml`) are created by the milestone that first uses them.
- No ML, service or frontend dependencies in Phase 0.
- The repository must be understandable to a reviewer on day one: purpose, status, conventions and decisions.

### 14.2 Initial files and directories

```
industrial-ai-quality-inspection/
├── .github/
│   ├── workflows/
│   │   └── ci.yml                    # lint + format check + tests on PRs and main
│   ├── pull_request_template.md      # objective, scope, verification, checklist
│   └── ISSUE_TEMPLATE/
│       └── task.md                   # the six-part task format (§15.3)
├── docs/
│   ├── PROJECT_PLAN.md               # this document (V2.1)
│   ├── DECISIONS.md                  # decision register (§16), single source of truth
│   ├── DATASETS.md                   # licence policy, acquisition procedure (no data)
│   ├── DEVELOPMENT.md                # setup (Windows/PowerShell), workflow, conventions
│   ├── adr/
│   │   ├── README.md                 # ADR process
│   │   ├── 0000-template.md
│   │   ├── 0001-modular-monolith.md
│   │   ├── 0002-model-bundle-and-provenance.md
│   │   └── 0003-file-based-experiment-tracking.md
│   └── archive/
│       ├── INDUSTRIAL_AI_PROJECT_PROPOSAL.md
│       ├── CLAUDE_PROJECT_EVALUATION_AND_IMPROVEMENTS.md
│       ├── INDUSTRIAL_AI_CONSOLIDATED_PROJECT_PLAN_V1.md
│       └── INDUSTRIAL_AI_CONSOLIDATED_PROJECT_PLAN_V2.md
├── src/
│   └── insp_core/
│       └── __init__.py               # package marker + __version__ only
├── tests/
│   └── test_smoke.py                 # imports insp_core, checks __version__
├── .editorconfig
├── .gitattributes                    # line-ending normalization (Windows ↔ Linux)
├── .gitignore
├── .python-version                   # "3.12" [D29]
├── AGENTS.md                         # instructions for the implementation assistant
├── LICENSE                           # MIT, project code only [D27]
├── README.md
├── pyproject.toml
└── uv.lock
```

Justifications:

- `docs/archive/` preserves how decisions evolved; reviewers can trace them.
- `AGENTS.md`: repository-level instructions read by the implementation assistant (Codex); it encodes the rules of §15 so they apply in every session. (Verify the current Codex documentation for file name and behaviour.)
- `.gitattributes`: the developer works on Windows while CI and containers run Linux; line endings must be normalized from the first commit.
- `src/` layout: prevents tests from accidentally importing uninstalled local code.
- `protocol.md` is **not** created in Phase 0; it is the M0 deliverable.
- ADRs in Phase 0 cover only ACCEPTED decisions: ADR-0001 `[D10]`, ADR-0002 `[D12]`, ADR-0003 `[D15b]`. ADRs for `[D13]` (inference execution) and `[D14]` (storage) are written only when those decisions are ACCEPTED, before M1b (§13.7). An ADR may be drafted earlier only if its status field reads "Proposed" and the register still shows PROPOSED.
- `.env.example` is **not** created in Phase 0: the Phase 0 setup uses no environment variables. It is created in M1a together with the first variable (the data root, §14.6).

### 14.3 Configuration (direction)

`pyproject.toml` (to be written in Phase 0):

- Project metadata; `requires-python = ">=3.12,<3.13"` per `[D29]`.
- Build backend: hatchling (PROPOSED), with the wheel package set to `src/insp_core`.
- Development dependency group: `pytest`, `ruff` only.
- `[tool.ruff]`: line length, target version, a moderate rule set (e.g., pyflakes, pycodestyle, isort, bugbear); finalized in Phase 0.
- `[tool.pytest.ini_options]`: `testpaths = ["tests"]`, strict markers; markers for `slow` and `requires_dataset` reserved for M1a.

CI (`ci.yml`, direction): trigger on pull requests and pushes to `main`; `ubuntu-latest`; Python 3.12 as pinned in `.python-version` `[D29]`; install uv; `uv sync --locked`; `uv run ruff check`; `uv run ruff format --check`; `uv run pytest`. Adding a Windows CI job is OPEN `[D30]` (recommended once path-handling code exists in M1a).

Optional, not in Phase 0: pre-commit, mypy/pyright, Dependabot (POSTPONED until there are dependencies worth tracking).

### 14.4 Testing structure (direction)

| Layer | Directory | First used in |
|---|---|---|
| Smoke | `tests/test_smoke.py` | Phase 0 |
| Unit | `tests/unit/` | M1a |
| Contract (adapters) | `tests/contract/` | M1a |
| Scientific / golden / regression | `tests/scientific/` | M1a |
| Integration (PostgreSQL, migrations) | `tests/integration/` | M1b |
| End-to-end (Compose smoke) | `tests/e2e/` | M1b |

Tests requiring licensed data carry the `requires_dataset` marker and are excluded from CI.

### 14.5 `.gitignore` rules (direction)

```gitignore
# Python
__pycache__/
*.py[cod]
.venv/
*.egg-info/
build/
dist/
.pytest_cache/
.ruff_cache/
.coverage
htmlcov/

# Environment and secrets
.env
.env.*
# M1a adds the exception "!.env.example" when .env.example is created

# Data and artifacts (never committed)
data/
datasets/
runs/
bundles/
blobs/
artifacts/
*.safetensors
*.ckpt
*.pt
*.pth
*.onnx

# Tools and OS
.cache/
.idea/
.vscode/*
!.vscode/extensions.json
.DS_Store
Thumbs.db

# Frontend (from M1b)
node_modules/
```

Image files are not ignored globally, because documentation may contain diagrams; dataset images are kept out by keeping data outside the repository (§14.6). A CI check against large or forbidden files is PROPOSED for M1a.

### 14.6 Local directory layout (direction)

```
<workspace>/
├── industrial-ai-quality-inspection/   # Git repository
└── insp-data/                          # outside Git
    ├── datasets/mvtec_ad/              # downloaded in M1a, checksummed
    ├── runs/                           # from M1a
    ├── bundles/                        # from M1a
    └── blobs/                          # from M1b, only if [D14] is accepted as proposed
```

In Phase 0 only the empty `insp-data/` folder is created, to keep data outside the repository from the start. From M1a, the repository reads the data root from an environment variable (name finalized in M1a, e.g., `INSP_DATA_ROOT`), documented in `.env.example`, which M1a creates.

### 14.7 Branch and commit conventions — ACCEPTED `[D31]`

- **Trunk-based development with short-lived branches.** `main` is always green: changes only through pull requests with passing CI. The developer merges their own PRs after review (solo project), using **squash merge**.
- **Enforcement:** the repository is public from day one (`[D28]` ACCEPTED). GitHub offers protected branches for public repositories on GitHub Free, so enforcement does not depend on the account's plan: a branch protection rule or ruleset on `main` **requires a pull request, requires the passing CI status check, and applies to administrators**. It is enabled immediately after the first green CI run.
- **Bootstrap exception:** the very first commit(s) that create the repository foundation go directly to `main`, because neither CI nor protection exists yet. From the first green CI run onward, the PR-only rule applies.
- **Branch names:** `<type>/<short-description>`, e.g., `chore/repo-foundation`, `feat/dataset-manifest`, `docs/protocol-v1`, `fix/split-seed`.
- **Commits:** Conventional Commits — `feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`, `ci:` — imperative, English, one logical change each.
- **One task = one issue = one branch = one PR.** The PR description links the issue and contains verification output.
- **Tags:** milestone completion tagged (`v0.0-foundation`, `v0.1-m1a`, `v0.2-mvp`).
- AI assistants never commit or push; the developer does.

---

## 15. AI-Assisted Development Workflow

### 15.1 Roles

| Actor | Responsibilities | Must not |
|---|---|---|
| **Developer (project owner)** | Executes local commands; reviews and understands explanations and diffs; approves decisions; commits, pushes and merges; shares results with the coordinator | Merge code they do not understand; skip verification |
| **ChatGPT — coordinator** | Maintains project direction and milestone plan; writes task specifications; prepares implementation prompts and research prompts; reviews results for architectural consistency; keeps `DECISIONS.md` current (via the developer) | Change ACCEPTED decisions without an ADR or register entry |
| **Claude — research and independent consultant** | Deeper research when asked; reviews methods, libraries, papers, licences and architecture; compares alternatives with evidence; independent reviews at milestone gates | Change finalized decisions; implement features unasked |
| **Codex — implementation assistant** | Implements one explicitly scoped task; inspects relevant files first; adds and runs tests; reports changed files, test and lint results, and the diff | Introduce new dependencies, files outside scope or architectural changes without authorization; claim results it did not run |

### 15.2 Single source of truth

The repository is authoritative, in this order: `docs/DECISIONS.md` and ADRs → `docs/protocol.md` → `docs/PROJECT_PLAN.md` → code. Chat conversations are not authoritative. Every prompt to any assistant references the relevant document and the current commit hash. If an assistant's suggestion conflicts with an ACCEPTED decision, the conflict is surfaced to the developer, not resolved silently.

### 15.3 Task format (mandatory)

Every task — implementation or research — has:

1. **Objective** — one sentence.
2. **Context** — relevant decisions, files, previous results, commit hash.
3. **Exact scope** — files/modules that may change; explicit out-of-scope list.
4. **Expected output** — code, document, report, or answer format.
5. **Acceptance criteria** — observable, testable conditions.
6. **Verification steps** — exact commands the developer runs and what to look for.

### 15.4 Task lifecycle

1. Coordinator writes the task (GitHub issue using the template).
2. Developer approves scope; for decision-affecting tasks, Claude may be asked for an independent check first.
3. Codex implements on a dedicated branch and reports: changed files, commands run, test and lint output, diff summary, open questions.
4. Developer runs the verification steps locally and reads the diff. Explanations of non-obvious code are requested in Turkish.
5. Coordinator reviews the result against acceptance criteria and architecture.
6. Developer commits, pushes, opens the PR, merges after CI passes, and closes the issue.
7. If a decision changed, `DECISIONS.md` (and an ADR if architectural) is updated in the same PR.

### 15.5 Rules

- One logical task at a time; no parallel feature branches during M1a/M1b.
- Smallest complete change; tests updated with behaviour changes; tests never weakened to pass.
- No new dependency without a stated reason in the PR.
- Never delete or overwrite datasets, bundles, runs, migrations or user work without explicit approval.
- Planned / implemented / tested / deployed are always distinguished; no assistant may describe unverified work as done.
- Milestone gates: before closing each milestone, an independent review (Claude) checks acceptance criteria against evidence in the repository.

### 15.6 Communication

Explanations to the developer are in Turkish and explain *why*, not only *what*. Code, identifiers, commit messages and documentation remain in English. Unexplained jargon is avoided; when a term is needed, it is defined.

---

## 16. Decisions and Open Questions

Each entry has exactly one status. "Resolve by" names the latest point at which a non-ACCEPTED entry must be decided; work that depends on it must not start before then.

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
| D31 | Git workflow and branch conventions | Trunk-based development with short-lived branches, pull requests, Conventional Commits, squash merge; bootstrap exception for the first commit(s); `main` protection requires PRs and passing CI and applies to administrators (§14.7) | ACCEPTED | — |
| D32 | Product default threshold | After protocol and review-capacity analysis | OPEN | Post-MVP |
| D33 | Error response format | RFC 9457 Problem Details (§9.1) | PROPOSED | Before the first M1b endpoint |
| D34 | Uncertainty propagation for π-scenarios | Method chosen in M0 (§6.6) | OPEN | End of M0 |
| D35 | Local deployment | Docker Compose (api + db; web when screens exist) | ACCEPTED | — |

Open technical questions not yet tied to a decision:

- Perceptual near-duplicate detection across roles: worth the cost in M1a?
- Exact tolerance values for replay and parity (set when measured, before interpretation).
- Whether calibration-conditional guarantees are worth adding in M3/M4.

---

## 17. Risks and Limitations

### 17.1 Project risks

| Risk | Likelihood | Mitigation |
|---|---|---|
| Scope creep / unfinished milestones | High | Milestone gates; out-of-scope lists; one task at a time |
| Estimates too optimistic | High | Ranges; re-estimate after each milestone with actual hours |
| anomalib version/API friction | Medium | Pin early (M0); adapter boundary; CPU path |
| Windows + PyTorch + Docker friction | Medium | CPU-first; document setup; Linux CI |
| Test-set leakage | Medium | Data roles, automated checks, library configuration rules |
| Overstated calibration claims | Medium | §6.2–6.4 wording is binding in reports |
| Metric implementation errors | Medium | Golden tests against official MVTec code |
| Three-assistant inconsistency | Medium | Repository as single source of truth; task format; decision register |
| Unsafe artifacts | Low–Medium | Hash verification against DB, safetensors, no pickle |
| UI expansion | Medium | Two screens in MVP |

### 17.2 Scientific limitations (to appear in every report)

- Public benchmark images, controlled acquisition; results do not transfer to real production lines without evidence.
- Very small normal test sets: false-alarm rates on `test/good` have wide intervals; a 5% target cannot be confirmed by the test set alone.
- Conformal guarantees are marginal, assume exchangeability, and do not bound missed defects.
- Benchmark defect ratios are artificial; operational quantities depend on assumed prevalence.
- Synthetic perturbations are not real acquisition shifts.
- Unlabelled drift signals indicate input or behaviour change, not accuracy change.

---

## 18. Explicit Non-Goals

- Microservices, Kubernetes, distributed queues (Kafka, Celery/Redis) or orchestration platforms.
- Real-time PLC, OPC UA or MES integration.
- Automatic retraining from reviewer feedback; active learning.
- A general-purpose annotation platform.
- A large model zoo or re-implementation of every published method.
- Multi-tenant SaaS, cloud-native deployment in the MVP.
- Bundle signing / authenticity infrastructure in the MVP.
- Claims of real-factory validation, certification, commercial readiness or guaranteed detection.
- Committing datasets, weights or generated artifacts to Git.

---

## 19. References

1. MVTec AD dataset and evaluation code — https://www.mvtec.com/company/research/datasets/mvtec-ad ; Bergmann et al., CVPR 2019; IJCV 129(4), 2021.
2. MVTec AD 2 — https://www.mvtec.com/company/research/datasets/mvtec-ad-2 ; Heckler-Kram et al., arXiv:2503.21622.
3. VisA — Zou et al., ECCV 2022, arXiv:2207.14315; https://github.com/amazon-science/spot-diff ; https://registry.opendata.aws/visa/
4. PaDiM — Defard et al., arXiv:2011.08785.
5. PatchCore — Roth et al., CVPR 2022, arXiv:2106.08265.
6. EfficientAD — Batzner et al., WACV 2024, arXiv:2303.14535.
7. anomalib — Akcay et al., arXiv:2202.08341; https://github.com/open-edge-platform/anomalib (Apache-2.0); documentation https://anomalib.readthedocs.io
8. PRO metric — Bergmann et al., "Uninformed Students," CVPR 2020.
9. Conformal outlier testing — Bates, Candès, Lei, Romano, Sesia, "Testing for Outliers with Conformal p-values," Annals of Statistics 51(1), 2023, doi:10.1214/22-AOS2244.
10. NEU surface defect database — Song & Yan, Applied Surface Science 285, 2013.

---

## Final Status

This is a planning baseline. **No implementation exists, and no repository has been created.** `[D27]` (MIT), `[D28]` (public from day one), `[D29]` (Python 3.12.x) and `[D31]` (Git workflow) are all **ACCEPTED**, so **Phase 0 can now begin**: create the public repository and its foundation (§13.4, §14). Phase 0 has not started yet. M0, M1a, M1b and later milestones are future roadmap items; `[D13]` and `[D14]` remain PROPOSED until their approval gate before M1b.

### Implementation status update — 2026-12-08

- The Phase 0 repository foundation has been created locally.
- According to the recorded Phase 0 execution report, local validation commands passed: `uv sync --locked`, `uv run pytest`, `uv run ruff check`, and `uv run ruff format --check`.
- `docs/archive/` remains deferred because the source documents are unavailable.
- Remote CI, the first commit and push, and `main` branch protection are still pending.
