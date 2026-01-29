from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def _venv_python(project_root: Path) -> Path:
    if sys.platform.startswith("win"):
        return project_root / ".venv" / "Scripts" / "python.exe"
    return project_root / ".venv" / "bin" / "python"


def main() -> int:
    """Local CI smoke check that enforces .venv usage and logs clearly."""

    project_root = Path(__file__).resolve().parent.parent
    logs_dir = project_root / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    log_file = logs_dir / "ci_smoke_check.log"

    venv_python = _venv_python(project_root)
    cmd = [str(venv_python), "-m", "pytest"]

    with log_file.open("w", encoding="utf-8") as fh:
        fh.write("Running CI smoke check...\n")
        fh.write(f"Command: {' '.join(cmd)}\n")
        fh.flush()

        try:
            proc = subprocess.run(cmd, cwd=str(project_root), capture_output=True, text=True)
        except Exception as exc:  # pragma: no cover - very defensive
            fh.write(f"ERROR while invoking pytest: {exc}\n")
            fh.flush()
            print(f"ERROR while invoking pytest: {exc}", file=sys.stderr)
            return 1

        fh.write(proc.stdout)
        fh.write(f"pytest exited with code {proc.returncode}\n")
        fh.flush()

    # Mirror output to console for local runs
    if proc.stdout:
        print(proc.stdout)
    return proc.returncode


if __name__ == "__main__":  # pragma: no cover - script entry point
    raise SystemExit(main())
