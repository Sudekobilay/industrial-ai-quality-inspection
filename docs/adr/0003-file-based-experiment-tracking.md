# ADR-0003: File-Based Experiment Tracking

- **Status:** Accepted
- **Decision register:** D15b

## Context

The offline research workflow needs reproducible records without adding infrastructure to the MVP foundation.

## Decision

Use file-based run records that capture configuration, Git commit and dirty state, environment, dataset manifest hash, split ID, seeds, metrics, and per-image scores. MLflow is postponed.

## Consequences

Run-record implementation belongs to M1a. Phase 0 adds no experiment-tracking dependency or runtime functionality.
