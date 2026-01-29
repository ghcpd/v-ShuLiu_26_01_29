from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Dict

from src.app.service import FileStorage

PROJECT_ROOT = Path(__file__).resolve().parents[1]
VENV_DIR = PROJECT_ROOT / ".venv"


def _read_requirements() -> Dict[str, str]:
    req_file = PROJECT_ROOT / "requirements.txt"
    pins: Dict[str, str] = {}
    for line in req_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "==" in line:
            pkg, ver = line.split("==", 1)
            pins[pkg.strip().lower()] = ver.strip()
        else:
            # Unpinned line found
            pins[line.lower()] = ""
    return pins


def test_self_check_environment_and_artifacts_exist():
    # .venv exists and looks usable
    assert VENV_DIR.exists() and VENV_DIR.is_dir()
    py_exe = VENV_DIR / ("Scripts\\python.exe" if sys.platform.startswith("win") else "bin/python")
    assert py_exe.exists()

    # Verify dependencies import and versions align with pins
    pins = _read_requirements()
    expected = {
        "requests": "2.32.3",
        "pytest": "8.3.3",
        "colorama": "0.4.6",
    }
    for pkg, ver in expected.items():
        assert pins.get(pkg) == ver, f"Expected {pkg}=={ver} in requirements.txt"

    # dependency_report.json exists and reflects the changes
    report_path = PROJECT_ROOT / "dependency_report.json"
    assert report_path.exists()
    report = json.loads(report_path.read_text(encoding="utf-8"))
    report_map = {entry["package"].lower(): entry for entry in report}
    for pkg, ver in expected.items():
        entry = report_map.get(pkg)
        assert entry, f"Missing report entry for {pkg}"
        if pkg == "colorama":
            assert entry["original_version"] in {"", "unpinned"}
        else:
            assert entry["original_version"], f"original_version should be recorded for {pkg}"
        assert entry["updated_version"] == ver

    # Ensure key artefacts exist
    assert (PROJECT_ROOT / "scripts" / "ci_smoke_check.py").exists()
    assert (PROJECT_ROOT / "README.md").exists()

    # Spot-check that the virtualenv can actually run and import dependencies
    out = subprocess.check_output(
        [str(py_exe), "-c", "import requests, colorama, pytest; print(requests.__version__)"],
        text=True,
        timeout=30,
    ).strip()
    assert out.startswith("2.32.3")


def test_self_check_file_storage_behavior_normal_and_fallback():
    class _Backend:
        def __init__(self):
            self.load_called = False
            self.fallback_called = False

        def load_items(self):  # type: ignore[override]
            self.load_called = True
            return ["  apple  ", "#comment", "banana", "", None, "  carrot "]

        def load_fallback_items(self):  # type: ignore[override]
            self.fallback_called = True
            return ["  zulu  ", "", "alpha", "#skip", None]

    backend = _Backend()
    storage = FileStorage(primary=backend)

    # Normal path uses load_items and normalizes + sorts
    result_normal = storage.process_items()
    assert backend.load_called is True
    assert backend.fallback_called is False
    assert result_normal == ["apple", "banana", "carrot"]

    # Fallback path triggered when primary raises
    def failing_load_items():
        raise RuntimeError("boom")

    backend.load_called = False
    backend.fallback_called = False
    backend.load_items = failing_load_items  # type: ignore[assignment]

    result_fallback = storage.process_items(use_fallback_on_error=True)
    assert backend.fallback_called is True
    assert result_fallback == ["alpha", "zulu"]
