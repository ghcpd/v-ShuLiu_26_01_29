# Maintenance Demo Project

A small Python project for practicing maintenance engineering tasks:

- ✅ Keep dependencies tidy and pinned
- 🔧 Refactor a slightly messy core function (`FileStorage.process_items`)
- 🧪 Improve test coverage, especially fallback/error paths
- 🚦 Provide a CI-style smoke check script that runs the full test suite

---

## 🗂️ Project Overview
- Core logic lives in `src/app/service.py` (`FileStorage` loads items and normalizes them with an optional fallback path on error).
- Tests reside in `tests/`, including new fallback/error coverage and a self-check.
- CI-style smoke script: `scripts/ci_smoke_check.py` writes logs to `logs/ci_smoke_check.log`.
- Dependency audit report: `dependency_report.json`.

---

## 🐍 Setup: Create `.venv` and install deps
```powershell
# From project root
if (Test-Path .venv) { Remove-Item -Recurse -Force .venv }
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
```
> On POSIX shells: `python -m venv .venv && source .venv/bin/activate && python -m pip install -r requirements.txt`

---

## ✅ Run Tests
```powershell
.\.venv\Scripts\python -m pytest
```
> Equivalent: `pytest` when the virtualenv is activated.

---

## 🚦 Run CI Smoke Check
```powershell
.\.venv\Scripts\python scripts/ci_smoke_check.py
```
- Uses the `.venv` interpreter explicitly (`python -m pytest`).
- Logs to `logs/ci_smoke_check.log` (commands run, results, exit code).
- Exits with code 0 on success, non-zero on failure.

---

## 📄 Key Artefacts
| Artefact | Path | Notes |
| --- | --- | --- |
| Dependency report | `dependency_report.json` | Summarises changed/pinned packages (requests, pytest, colorama) |
| CI smoke log | `logs/ci_smoke_check.log` | Created/overwritten by `scripts/ci_smoke_check.py` |
| Core service | `src/app/service.py` | Refactored `process_items` with helper helpers `_load_items` & `_normalize_items` |
| Fallback tests | `tests/test_service_fallback.py` | Covers fallback-on-error and no-fallback raise |
| Self-check tests | `tests/test_self_check.py` | Verifies `.venv`, pins, artefacts, and normal/fallback behaviour |
| Baseline test | `tests/test_service_baseline.py` | Original happy-path coverage |

---

## 🧹 Housekeeping
- `.venv/` and `logs/` are ignored via `.gitignore`.
- Requirements are pinned for reproducibility:
  - `requests==2.32.3`
  - `pytest==8.3.3`
  - `colorama==0.4.6`

---

## 🔍 Notes
- The fallback/error-handling branches remain intact; behaviour preserved.
- Self-check tests are designed to fail on the original baseline (missing `.venv`, unpinned `colorama`, no `dependency_report.json`).
