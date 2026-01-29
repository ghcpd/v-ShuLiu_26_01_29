from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import Mock

from src.app.service import FileStorage


def test_self_check_environment_and_artifacts() -> None:
    project_root = Path(__file__).resolve().parents[1]

    venv_python = project_root / ".venv" / "Scripts" / "python.exe"
    assert venv_python.exists()

    requirements_text = (project_root / "requirements.txt").read_text(encoding="utf-8")
    assert "colorama==" in requirements_text
    assert "requests==2.32.3" in requirements_text
    assert "pytest==8.3.4" in requirements_text

    dependency_report = project_root / "dependency_report.json"
    assert dependency_report.exists()
    report_data = json.loads(dependency_report.read_text(encoding="utf-8"))
    packages = {entry["package"]: entry for entry in report_data}
    assert "requests" in packages
    assert "colorama" in packages

    assert (project_root / "scripts" / "ci_smoke_check.py").exists()
    assert (project_root / "README.md").exists()


def test_self_check_refactor_behavior_normal_and_fallback() -> None:
    backend = Mock()
    backend.load_items.return_value = [" b ", "#skip", "a"]
    storage = FileStorage(primary=backend)

    assert storage.process_items() == ["a", "b"]

    backend = Mock()
    backend.load_items.side_effect = RuntimeError("primary failed")
    backend.load_fallback_items.return_value = [" z ", "y"]
    storage = FileStorage(primary=backend)

    assert storage.process_items() == ["y", "z"]
