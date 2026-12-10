# Changelog

## [Unreleased]

## 2.0.0

### Breaking Changes
- Dropped Python <3.10 support (now requires Python 3.10+).
- Replaced `requests` with `httpx` and added `AsyncBaatoClient`.
- Removed the Map Styles API (`map_style()`).
- Raised structured exceptions (`BaatoAuthError`, `BaatoAPIError`, `BaatoNetworkError`, `InvalidConfigError`, `InvalidParamsError`) instead of returning `None` on request failures.

### Improvements
- Migrated to `src/baato/` layout with `uv`, `hatchling`, and `hatch-vcs` (git-tag-based versioning) in `pyproject.toml`.
- Added strict type annotations (`py.typed`) and `mypy --strict` / `ruff` checks.
- Added safe query-parameter encoding, connection pooling, context manager support, and a 10s default timeout.
- Replaced live-API tests with deterministic mocked unit tests via `respx`.
