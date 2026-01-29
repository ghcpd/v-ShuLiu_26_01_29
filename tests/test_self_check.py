from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]


def _venv_python_path() -> Path:
    if sys.platform.startswith("win"):
        return ROOT / ".venv" / "Scripts" / "python.exe"
    return ROOT / ".venv" / "bin" / "python"


def test_venv_exists_and_python_present():
    venv_dir = ROOT / ".venv"
    assert venv_dir.is_dir(), "Expected .venv directory to exist"
    py_exe = _venv_python_path()
    assert py_exe.exists(), f"Expected virtualenv python at {py_exe}"


def test_dependencies_versions_and_pins():
    import requests
    import colorama

    assert requests.__version__ == "2.32.3"
    assert colorama.__version__ == "0.4.6"

    req_text = (ROOT / "requirements.txt").read_text()
    assert "colorama==0.4.6" in req_text
    assert "requests==2.32.3" in req_text


def test_dependency_report_and_artefacts():
    dep_report = ROOT / "dependency_report.json"
    assert dep_report.exists(), "dependency_report.json missing"
    data = json.loads(dep_report.read_text())
    colorama_entry = next((x for x in data if x["package"] == "colorama"), None)
    assert colorama_entry is not None
    assert colorama_entry["updated_version"] == "0.4.6"

    assert (ROOT / "scripts" / "ci_smoke_check.py").exists()
    assert (ROOT / "README.md").exists()


def test_service_behaviour_normal_and_fallback():
    from src.app.service import FileStorage

    class _Backend:
        def __init__(self):
            self.calls = 0

        def load_items(self):  # type: ignore[override]
            self.calls += 1
            if self.calls == 1:
                return ["  ok  ", "#comment", None, "   "]
            return ["unexpected"]

        def load_fallback_items(self):  # type: ignore[override]
            return ["fallback", "  apple"]

    storage = FileStorage(primary=_Backend())
    assert storage.process_items() == ["ok"]

    class _ErrorBackend:
        def load_items(self):  # type: ignore[override]
            raise RuntimeError("boom")

        def load_fallback_items(self):  # type: ignore[override]
            return [" fallback", "apple"]

    storage2 = FileStorage(primary=_ErrorBackend())
    assert storage2.process_items() == ["apple", "fallback"]

    with pytest.raises(RuntimeError):
        storage2.process_items(use_fallback_on_error=False)
