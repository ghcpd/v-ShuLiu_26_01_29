from __future__ import annotations

import subprocess
import sys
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

    with log_file.open("w", encoding="utf-8") as fh:
        def log(msg: str) -> None:
            fh.write(msg + "\n")
            fh.flush()
            print(msg)

        log("Running CI smoke check...")

        # Resolve the virtualenv python
        venv_bin = project_root / ".venv" / ("Scripts" if sys.platform.startswith("win") else "bin")
        candidates = [
            venv_bin / "python",
            venv_bin / "python.exe",
        ]
        venv_python = next((c for c in candidates if c.exists()), None)
        if venv_python is None:
            log(f"ERROR: Expected virtualenv Python at one of {candidates} but none were found")
            return 1

        cmd = [str(venv_python), "-m", "pytest"]
        log(f"Executing: {' '.join(cmd)} (cwd={project_root})")

        try:
            proc = subprocess.run(
                cmd,
                cwd=str(project_root),
                stdout=fh,
                stderr=subprocess.STDOUT,
                text=True,
            )
        except Exception as exc:  # pragma: no cover - very defensive
            log(f"ERROR while invoking pytest: {exc}")
            return 1

        log(f"pytest exited with code {proc.returncode}")
        return proc.returncode


if __name__ == "__main__":  # pragma: no cover - script entry point
    raise SystemExit(main())
