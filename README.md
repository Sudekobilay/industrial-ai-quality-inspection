# Industrial AI Quality Inspection Platform

An auditable visual-inspection research platform for turning anomaly scores into calibrated inspection decisions, routing uncertain cases to human review, and preserving the provenance of each result.

## Project status

**Planning / foundation — no features implemented.** This repository currently contains only the Phase 0 foundation. It is not a production inspection system and has not been validated in a factory.

## Development setup

Requirements: Python 3.12.x and [uv](https://docs.astral.sh/uv/).

```powershell
uv sync --locked
uv run pytest
uv run ruff check
uv run ruff format --check
```

See [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) for the Windows/PowerShell workflow and repository conventions.

## Data and licensing

Project code is licensed under the MIT License; see [LICENSE](LICENSE). Datasets retain their own licences. MVTec AD is identified in the project plan as CC BY-NC-SA 4.0. Dataset images, masks, weights, and generated artifacts are not included in this repository. See [docs/DATASETS.md](docs/DATASETS.md).

## Project documents

- [Project plan](docs/PROJECT_PLAN.md)
- [Decision register](docs/DECISIONS.md)
- [Development guide](docs/DEVELOPMENT.md)
- [Dataset policy](docs/DATASETS.md)
