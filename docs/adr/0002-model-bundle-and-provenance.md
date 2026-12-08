# ADR-0002: Model Bundle and Provenance

- **Status:** Accepted
- **Decision register:** D12

## Context

Inspection decisions must be auditable and replayable, and the bundle must be checked before activation or loading.

## Decision

Use an immutable, self-describing model-bundle directory with a manifest hashing its files and provenance for data, split, experiment, Git state, backbone weights, adapter, and runtime versions. Verify each file before use. The database's registered bundle hash is the trusted reference; a bundle's own manifest alone is not trusted. Use `safetensors` for fitted tensors and do not use arbitrary pickle deserialization.

## Consequences

Exact bundle files depend on the model method and are finalized in M1a. Hashes establish integrity, not authenticity. Signing remains outside the local MVP. Phase 0 records the accepted direction but implements no bundle functionality.
