# Contributing to Baato Python Client

Thank you for contributing!

## Development Setup

This project uses `uv` and `hatchling` with a `src/` layout (Python 3.10+).

1. Clone the repository and install dependencies:
   ```bash
   git clone git@github.com:baato/python-client.git
   cd python-client
   uv sync
   uv run pre-commit install
   ```

2. Run linting, type-checking, and tests before opening a pull request:
   ```bash
   uv run ruff check src tests
   uv run mypy src tests
   uv run pytest
   ```

## Pull Requests

- Keep changes focused and add or update unit tests in `tests/` for any new behavior or bug fixes.
- Ensure `ruff`, `mypy`, and `pytest` all pass cleanly.

## Contributors

- Santosh Magar
- Aadesh Baral
