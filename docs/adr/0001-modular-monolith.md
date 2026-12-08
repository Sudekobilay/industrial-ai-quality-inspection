# ADR-0001: Modular Monolith

- **Status:** Accepted
- **Decision register:** D10

## Context

The project needs offline research/model-production and online inspection capabilities while retaining a small, understandable local system.

## Decision

Use a modular monolith: one backend process, one frontend build when introduced, one PostgreSQL database when introduced, and a local filesystem blob store. Offline and online planes share the project-owned `insp_core` package. `insp_core` must not import `insp_experiments` or `insp_service`.

## Consequences

Do not introduce microservices, distributed queues, or orchestration without a measured need and a new recorded decision. Phase 0 creates only the empty `insp_core` package; later package content belongs to its milestone.
