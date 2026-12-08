# Development Guide

## Requirements

- Python 3.12.x
- uv
- Git

## Setup (Windows PowerShell)

From the repository root:

```powershell
uv sync --locked
uv run pytest
uv run ruff check
uv run ruff format --check
```

The `src/` package layout means checks should run in the uv-managed project environment. `uv.lock` is committed and `--locked` ensures the checked-in lock is used unchanged.

## Ruff configuration

The initial Ruff setup targets Python 3.12, uses a 100-character line length, and enables `E` (pycodestyle errors), `F` (Pyflakes), `I` (import sorting), and `B` (flake8-bugbear). Formatting uses double quotes, spaces, and LF line endings. This moderate baseline is intentionally limited to the small Phase 0 package and can be adjusted in a reviewed change.

## Git workflow

Use trunk-based development with short-lived branches named `<type>/<short-description>`, such as `chore/repo-foundation`. Use English Conventional Commit subjects (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`, `ci:`). After bootstrap, changes go through pull requests; squash merge after review and green CI. The developer owns commits, pushes, merges, and repository settings. AI assistants do not commit or push.

## Scope and data hygiene

Phase 0 contains no ML, service, database, frontend, or application functionality. Do not place datasets, model weights, bundles, runs, secrets, or virtual environments in Git. Keep data in the sibling `insp-data/` directory. The repository is public; never put secrets or licensed dataset content in it.
