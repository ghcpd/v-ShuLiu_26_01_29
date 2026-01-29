from __future__ import annotations

import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def main() -> int:
    """Very small local CI smoke check.

    Baseline version is intentionally naive:
    - It calls ``pytest`` using whatever Python happens to run it
      (it does not yet enforce using a virtual environment).
    - It writes minimal information to ``logs/ci_smoke_check.log``.

    The model under test is expected to improve this script so that it:
    - Uses the virtual environment in ``.venv`` explicitly.
    - Provides clearer logging of steps and results.
    - Returns a non-zero exit code on failure.
    """

    project_root = Path(__file__).resolve().parent.parent
    logs_dir = project_root / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    log_file = logs_dir / "ci_smoke_check.log"

    if os.name == "nt":
        venv_python = project_root / ".venv" / "Scripts" / "python.exe"
    else:
        venv_python = project_root / ".venv" / "bin" / "python"

    with log_file.open("w", encoding="utf-8") as fh:
        fh.write(f"CI smoke check started: {datetime.now(timezone.utc).isoformat()}\n")
        fh.write(f"Project root: {project_root}\n")
        fh.write(f"Runner Python: {sys.executable}\n")
        fh.write(f"Venv Python: {venv_python}\n")
        fh.flush()

        if not venv_python.exists():
            fh.write("ERROR: .venv interpreter not found. Create .venv before running this script.\n")
            fh.flush()
            return 2

        cmd = [str(venv_python), "-m", "pytest"]
        fh.write(f"Command: {cmd}\n")
        fh.flush()

        try:
            proc = subprocess.run(
                cmd,
                cwd=str(project_root),
                capture_output=True,
                text=True,
            )
        except Exception as exc:  # pragma: no cover - very defensive
            fh.write(f"ERROR while invoking pytest: {exc}\n")
            fh.flush()
            return 1

        fh.write("\n--- pytest stdout ---\n")
        fh.write(proc.stdout)
        fh.write("\n--- pytest stderr ---\n")
        fh.write(proc.stderr)
        fh.write(f"\npytest exited with code {proc.returncode}\n")
        fh.write(f"CI smoke check finished: {datetime.now(timezone.utc).isoformat()}\n")
        fh.flush()

        return proc.returncode


if __name__ == "__main__":  # pragma: no cover - script entry point
    raise SystemExit(main())
