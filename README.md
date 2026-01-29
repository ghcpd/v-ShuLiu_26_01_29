# Maintenance Demo Project

A small Python project for practicing everyday maintenance tasks:

- ✅ Keep dependencies tidy and pinned
- 🔧 Refactor a slightly messy core function without changing behaviour
- 🧪 Improve test coverage, including fallback/error-handling paths
- 🚦 Wire a CI-style smoke check that runs the full test suite

---

## 🚀 Quickstart

```powershell
# From the project root
python --version                  # Python 3.10+ expected
if (Test-Path .venv) { Remove-Item -Recurse -Force .venv }
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
```

> ℹ️ On macOS/Linux, replace the last line with `./.venv/bin/python -m pip install -r requirements.txt`.

Ensure `.venv/` is ignored by VCS (see `.gitignore`).

---

## 🧱 Project Layout

- `src/app/service.py` — core `FileStorage` logic (refactored for clarity)
- `scripts/ci_smoke_check.py` — CI-style smoke check using `.venv` explicitly
- `tests/` — pytest suite, including fallback path coverage and self-checks
- `requirements.txt` — pinned dependencies
- `dependency_report.json` — summary of dependency changes
- `logs/ci_smoke_check.log` — smoke check log output

---

## 🧪 Run Tests

```powershell
.\.venv\Scripts\python -m pytest
```

> 💡 Use `-q` for quiet mode or `-vv` for verbose assertions.

---

## 🚦 Run CI Smoke Check

```powershell
.\.venv\Scripts\python scripts/ci_smoke_check.py
```

The script:
- Enforces the `.venv` interpreter (`python -m pytest`)
- Logs stdout/stderr to `logs/ci_smoke_check.log`
- Exits 0 on success, non-zero on failure

---

## 📦 Dependencies

Pinned for reproducibility and Python 3.10+ compatibility:

- `requests==2.32.3`
- `pytest==8.3.4`
- `colorama==0.4.6`

See `dependency_report.json` for change rationale.

---

## ✅ Self-Check Tests

`tests/test_self_check.py` verifies that:
- `.venv/` exists and its interpreter runs
- Key dependencies are pinned/installed as expected
- Artefacts exist (`dependency_report.json`, `scripts/ci_smoke_check.py`, `README.md`)
- The refactored `FileStorage` behaves correctly in normal and fallback paths

These tests are designed to fail on the original baseline and pass after maintenance tasks are completed.

