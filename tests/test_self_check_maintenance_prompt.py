from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from src.app.service import FileStorage


def _project_root() -> Path:
    # tests/ -> project root
    return Path(__file__).resolve().parent.parent


def test_self_check_prompt_requirements_and_artifacts_exist() -> None:
    root = _project_root()

    venv_dir = root / ".venv"
    assert venv_dir.exists() and venv_dir.is_dir(), ".venv/ is missing"

    if os.name == "nt":
        venv_python = venv_dir / "Scripts" / "python.exe"
    else:
        venv_python = venv_dir / "bin" / "python"

    assert venv_python.exists(), "Virtualenv python executable is missing"

    proc = subprocess.run(
        [str(venv_python), "-c", "import sys; print(sys.executable)"] ,
        cwd=str(root),
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0
    assert str(venv_python).lower() in proc.stdout.strip().lower()

    req_text = (root / "requirements.txt").read_text(encoding="utf-8")
    assert "pytest==8.3.4" in req_text
    assert "colorama==0.4.6" in req_text
    assert "requests" not in req_text

    report_path = root / "dependency_report.json"
    assert report_path.exists()
    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert isinstance(report, list) and report, "dependency_report.json is empty"

    assert (root / "scripts" / "ci_smoke_check.py").exists()
    assert (root / "README.md").exists()


def test_self_check_refactor_behaviour_normal_and_fallback() -> None:
    class Backend:
        def __init__(self, raise_on_primary: bool):
            self.raise_on_primary = raise_on_primary

        def load_items(self):  # type: ignore[override]
            if self.raise_on_primary:
                raise ValueError("fail")
            return ["  b ", "#c", "a", "", None]

        def load_fallback_items(self):  # type: ignore[override]
            return ["  z ", "y"]

    normal = FileStorage(primary=Backend(raise_on_primary=False)).process_items()
    assert normal == ["a", "b"]

    fallback = FileStorage(primary=Backend(raise_on_primary=True)).process_items(
        use_fallback_on_error=True
    )
    assert fallback == ["y", "z"]

    try:
        FileStorage(primary=Backend(raise_on_primary=True)).process_items(
            use_fallback_on_error=False
        )
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError when fallback disabled")
