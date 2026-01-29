# Maintenance Demo Project

This is a small Python project used to practice typical maintenance tasks:

- Keeping dependencies tidy and up to date
- Refactoring a slightly messy function without changing behaviour
- Improving test coverage, especially for fallback and error-handling paths
- Wiring a simple CI-style smoke check that runs the test suite

## What This Project Does

This project demonstrates a simple storage service that loads and processes items from a backend. It includes:

- A `FileStorage` class that loads items from a primary backend with fallback support
- Item processing with filtering, normalization, and sorting
- Comprehensive error handling and fallback mechanisms
- Full test coverage including edge cases and error paths

## Setup Instructions

### 1. Create Virtual Environment and Install Dependencies

```bash
# Create a new virtual environment
python -m venv .venv

# Activate the virtual environment
# On Windows:
.venv\Scripts\activate
# On Unix/macOS:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Verify Installation

```bash
# Check Python version (should be 3.10+)
python --version

# Verify pytest is installed
pytest --version
```

## Running Tests

### Run All Tests

```bash
# From project root, using the virtual environment:
.venv\Scripts\python.exe -m pytest

# Or with verbose output:
.venv\Scripts\python.exe -m pytest -v

# Or with coverage:
.venv\Scripts\python.exe -m pytest --cov=src --cov-report=html
```

### Run Specific Test Files

```bash
# Run only baseline tests:
.venv\Scripts\python.exe -m pytest tests/test_service_baseline.py

# Run only error handling tests:
.venv\Scripts\python.exe -m pytest tests/test_service_error_handling.py

# Run only self-check tests:
.venv\Scripts\python.exe -m pytest tests/test_maintenance_self_check.py
```

## Running the CI Smoke Check

The CI smoke check script runs the full test suite and logs detailed results:

```bash
# From project root:
.venv\Scripts\python.exe scripts/ci_smoke_check.py

# The script will:
# - Use the .venv Python explicitly
# - Run all tests with pytest
# - Log detailed output to logs/ci_smoke_check.log
# - Exit with code 0 on success, non-zero on failure
```

## Project Artifacts

### Key Files and Directories

- **`src/app/service.py`** - Core storage service implementation (refactored for clarity)
- **`tests/`** - Test suite with comprehensive coverage
  - `test_service_baseline.py` - Original baseline tests
  - `test_service_error_handling.py` - Error path and fallback tests
  - `test_maintenance_self_check.py` - Self-check tests verifying maintenance tasks
- **`dependency_report.json`** - Documents all dependency changes with reasons
- **`scripts/ci_smoke_check.py`** - CI smoke check script
- **`logs/ci_smoke_check.log`** - Latest CI smoke check results
- **`requirements.txt`** - All dependencies pinned for reproducibility
- **`.venv/`** - Virtual environment (not tracked in git)

### Dependency Report

See `dependency_report.json` for a detailed record of:
- Each dependency that was updated or pinned
- Original and new versions
- Justification for each change

The report documents:
- **requests**: Updated from 2.28.1 to 2.32.5 (security patches)
- **pytest**: Updated from 7.4.0 to 8.4.2 (stability improvements)
- **colorama**: Pinned at 0.4.6 (was unpinned)

### Refactoring Details

The `FileStorage.process_items()` method was refactored to:
- Extract validation logic into `_is_valid_item()` helper
- Extract normalization logic into `_normalize_items()` helper
- Improve readability while maintaining identical behavior
- All tests pass with the refactored code

## Development Workflow

1. **Make changes** to source code
2. **Run tests** locally: `.venv\Scripts\python.exe -m pytest`
3. **Run CI check** before committing: `.venv\Scripts\python.exe scripts/ci_smoke_check.py`
4. **Review logs** at `logs/ci_smoke_check.log` if tests fail

## Requirements

- Python 3.10 or higher
- All dependencies listed in `requirements.txt` (installed automatically)

## License

This is a demonstration project for maintenance engineering practices.
