## Maintenance demo project

This project is a small Python service example used to practice maintenance
work such as dependency upgrades, refactoring a core function, and improving
test coverage (including fallback/error handling).

## Setup

Create a virtual environment and install dependencies:

1. Create the virtual environment:

	- Windows (PowerShell):
	  - `py -3 -m venv .venv`

2. Install dependencies:

	- `./.venv/Scripts/python.exe -m pip install -r requirements.txt`

## Running tests

Run the full test suite with the virtual environment interpreter:

- `./.venv/Scripts/python.exe -m pytest`

## CI smoke check

Run the CI-style smoke check script (also uses the virtual environment):

- `./.venv/Scripts/python.exe scripts/ci_smoke_check.py`

Logs are written to logs/ci_smoke_check.log.

## Key artifacts

- Dependency change report: dependency_report.json
- CI smoke check script: scripts/ci_smoke_check.py
- Refactored core logic: src/app/service.py
- Self-check tests: tests/test_self_check.py
