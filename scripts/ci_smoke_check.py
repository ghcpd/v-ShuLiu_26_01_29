from __future__ import annotations

import subprocess
import sys
from pathlib import Path
import os
from typing import Sequence


# Paths and constants
PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOGS_DIR = PROJECT_ROOT / "logs"
LOG_FILE = LOGS_DIR / "ci_smoke_check.log"


def _venv_python() -> Path:
    scripts_dir = "Scripts" if os.name == "nt" else "bin"
    exe_name = "python.exe" if os.name == "nt" else "python"
    return PROJECT_ROOT / ".venv" / scripts_dir / exe_name


def _run_command(cmd: Sequence[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        list(cmd),
        cwd=str(cwd),
        capture_output=True,
        text=True,
        check=False,
    )


def _write_log_header(fh) -> None:
    fh.write("Running CI smoke check...\n")
    fh.write(f"Project root: {PROJECT_ROOT}\n")
    fh.write(f"Using interpreter: {_venv_python()}\n")
    fh.flush()


def _log_process(fh, cmd: Sequence[str], proc: subprocess.CompletedProcess[str]) -> None:
    fh.write(f"$ {' '.join(cmd)}\n")
    if proc.stdout:
        fh.write("[stdout]\n" + proc.stdout + "\n")
    if proc.stderr:
        fh.write("[stderr]\n" + proc.stderr + "\n")
    fh.write(f"[exit code] {proc.returncode}\n")
    fh.flush()


def main() -> int:
    """Local CI smoke check that enforces `.venv` usage and logs results."""

    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    venv_python = _venv_python()
    if not venv_python.exists():
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        with LOG_FILE.open("w", encoding="utf-8") as fh:
            _write_log_header(fh)
            fh.write(f"ERROR: Expected virtualenv interpreter at {venv_python}\n")
            fh.flush()
        return 1

    with LOG_FILE.open("w", encoding="utf-8") as fh:
        _write_log_header(fh)

        cmd = [str(venv_python), "-m", "pytest"]
        try:
            proc = _run_command(cmd, cwd=PROJECT_ROOT)
        except Exception as exc:  # pragma: no cover - very defensive
            fh.write(f"ERROR while invoking pytest: {exc}\n")
            fh.flush()
            return 1

        _log_process(fh, cmd, proc)

        return proc.returncode


if __name__ == "__main__":  # pragma: no cover - script entry point
    raise SystemExit(main())
