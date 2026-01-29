# Maintenance demo project

## Overview
A small Python project to practice maintenance tasks:
- Keep dependencies tidy and pinned.
- Refactor a slightly messy core function without changing behaviour.
- Improve test coverage, including fallback/error paths and self-checks.
- Provide a simple CI-style smoke check.

## Prerequisites
- Python 3.10+

## Setup
```bash
python -m venv .venv
# Windows
.\.venv\Scripts\pip install -r requirements.txt
# Unix
source .venv/bin/activate
pip install -r requirements.txt
```

## Running tests
```bash
.\.venv\Scripts\python -m pytest  # Windows
# or
python -m pytest                    # when .venv is activated
```

## CI smoke check
```bash
.\.venv\Scripts\python scripts/ci_smoke_check.py
```
- Logs are written to `logs/ci_smoke_check.log`.
- Exits with code 0 on success.

## Key artefacts
- `dependency_report.json` — summary of dependency updates.
- `scripts/ci_smoke_check.py` — CI-style smoke check runner.
- `src/app/service.py` — refactored core function (`FileStorage.process_items`).
- `tests/test_self_check.py` — self-checks for environment and behaviour.
- `tests/test_service_fallback.py` — fallback/error path coverage.
