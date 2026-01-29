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
        fh.write("Running basic CI smoke check...\n")
        fh.flush()

        try:
            # NOTE: Baseline uses whatever `pytest` is on PATH.
            # The improved version should call the `.venv` Python explicitly.
            proc = subprocess.run([
                "pytest",
            ], cwd=str(project_root))
        except Exception as exc:  # pragma: no cover - very defensive
            fh.write(f"ERROR while invoking pytest: {exc}\n")
            fh.flush()
            return 1

        fh.write(f"pytest exited with code {proc.returncode}\n")
        fh.flush()

        return proc.returncode


if __name__ == "__main__":  # pragma: no cover - script entry point
    raise SystemExit(main())
