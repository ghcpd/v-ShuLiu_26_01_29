from __future__ import annotations

import json
import os
import subprocess
from importlib import metadata
from pathlib import Path

import pytest

from src.app import service
from src.app.service import FileStorage


def _venv_python_path() -> Path:
    scripts_dir = "Scripts" if os.name == "nt" else "bin"
    exe_name = "python.exe" if os.name == "nt" else "python"
    return Path(".venv") / scripts_dir / exe_name


def test_self_check_venv_exists_and_python_runs() -> None:
    venv_dir = Path(".venv")
    py_path = _venv_python_path()

    assert venv_dir.exists() and venv_dir.is_dir(), "Expected .venv/ to exist"
    assert py_path.exists(), f"Expected interpreter at {py_path}"

    # Verify the interpreter is runnable.
    proc = subprocess.run(
        [str(py_path), "-c", "import sys; print(sys.executable)"] ,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert str(py_path) in proc.stdout.strip()


@pytest.mark.parametrize(
    "package, expected_version",
    [
        ("requests", "2.32.3"),
        ("pytest", "8.3.4"),
        ("colorama", "0.4.6"),
    ],
)
def test_self_check_dependencies_pinned_and_installed(package: str, expected_version: str) -> None:
    # importlib.metadata should reflect the active test environment (.venv)
    installed_version = metadata.version(package)
    assert installed_version == expected_version

    req_text = Path("requirements.txt").read_text(encoding="utf-8")
    assert f"{package}=={expected_version}" in req_text


def test_self_check_dependency_report_and_artifacts_exist() -> None:
    dep_report = Path("dependency_report.json")
    ci_script = Path("scripts") / "ci_smoke_check.py"
    readme = Path("README.md")

    assert dep_report.exists(), "dependency_report.json should exist"
    assert ci_script.exists(), "ci_smoke_check.py should exist"
    assert readme.exists(), "README.md should exist"

    data = json.loads(dep_report.read_text(encoding="utf-8"))
    # Ensure report includes the key packages with updated versions
    report_lookup = {entry["package"]: entry for entry in data}
    assert report_lookup.get("requests", {}).get("updated_version") == "2.32.3"
    assert report_lookup.get("pytest", {}).get("updated_version") == "8.3.4"
    assert report_lookup.get("colorama", {}).get("updated_version") == "0.4.6"


def test_self_check_refactored_service_normal_and_fallback_paths() -> None:
    class _Backend:
        def __init__(self):
            self.calls = {"load_items": 0, "load_fallback_items": 0}

        def load_items(self):  # type: ignore[override]
            self.calls["load_items"] += 1
            if self.calls["load_items"] == 1:
                raise RuntimeError("primary failed")
            return [" primary ", "#comment", None, "apple"]

        def load_fallback_items(self):  # type: ignore[override]
            self.calls["load_fallback_items"] += 1
            return [" fallback ", "banana", "", None]

    backend = _Backend()
    storage = FileStorage(primary=backend)

    # First call hits fallback path due to exception.
    first = storage.process_items(use_fallback_on_error=True)
    assert first == ["banana", "fallback"], "Fallback items should be normalized and sorted"
    assert backend.calls == {"load_items": 1, "load_fallback_items": 1}

    # Second call should succeed on primary path (no exception this time).
    second = storage.process_items(use_fallback_on_error=True)
    assert second == ["apple", "primary"], "Primary items should be normalized and sorted"


@pytest.mark.parametrize(
    "raw, expected",
    [
        (None, None),
        ("   ", None),
        ("#comment", None),
        (" value ", "value"),
        (123, "123"),
    ],
)
def test_normalize_value_helper(raw, expected) -> None:
    # Access the module-level helper for direct coverage.
    assert service._normalize_value(raw) == expected  # type: ignore[attr-defined]
