## Maintenance demo project

Small Python project that demonstrates common maintenance work:

- Dependency hygiene (pin/upgrade/remove unused deps).
- Refactoring a slightly messy core function without changing behaviour.
- Improving test coverage for fallback/error-handling paths.
- A CI-style smoke check script that runs the full test suite and logs output.

### Setup

Create a virtual environment in `.venv` and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Run tests

```powershell
.\.venv\Scripts\python.exe -m pytest
```

### CI smoke check

Runs the full test suite using the `.venv` interpreter and writes logs to `logs/ci_smoke_check.log`.

```powershell
.\.venv\Scripts\python.exe scripts\ci_smoke_check.py
```

### Key artifacts

- Dependency change summary: `dependency_report.json`
- CI smoke check script: `scripts/ci_smoke_check.py`
- CI smoke check log: `logs/ci_smoke_check.log`
- Self-check tests (verify prompt implementation): `tests/test_self_check_maintenance_prompt.py`
