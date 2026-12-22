# AGENTS.md

Python 3.12 + Poetry + pytest-playwright project (`package-mode = false`, no installable package; tests live in `tests/`). The repo is a QA course project: keep the stack minimal.

## Commands

- Install deps: `poetry install`
- Install browser (Chromium only): `poetry run playwright install --with-deps chromium`
- All tests: `poetry run pytest`
- Single test: `poetry run pytest tests/test_file.py::test_name`
- With Allure results: `poetry run pytest --alluredir=allure-results`
- Lint/format/CI config checks: `poetry run pre-commit run --all-files`

## Tooling rules

- All checks run through pre-commit: `ruff-check` (`--exit-non-zero-on-fix`), `ruff-format`, plus `actionlint`, `check-github-workflows`, `check-github-actions`, `check-yaml`/`check-toml`. Any workflow edit must pass `poetry run pre-commit run --all-files`.
- Ruff has no config in `pyproject.toml`; defaults apply. Formatting and import fixes are done by pre-commit hooks, not manual flags.
- `poetry.lock` is committed. Dependabot updates pip and GitHub Actions daily (`.github/dependabot.yml`).
- `allure-results` is gitignored; generated Allure reports are not committed.

## CI

- `.github/workflows/tests.yml` runs on every push with two jobs:
  - `lint`: Poetry install + `pre-commit run --all-files`.
  - `test`: Poetry install + `playwright install --with-deps chromium` + `pytest --alluredir=allure-results`, then builds Allure report via `simple-elf/allure-report-action` and publishes to the `gh-pages` branch (`peaceiris/actions-gh-pages`, last 20 reports kept).
- The `gh-pages` checkout has `continue-on-error: true` so the first run works before that branch exists.
- There is no local `playwright.config.*`; pytest-playwright defaults apply. Tests currently live under `tests/` with an empty root `conftest.py`.
