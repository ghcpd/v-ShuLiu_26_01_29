from __future__ import annotations

import subprocess
import sys
from datetime import datetime
from pathlib import Path


def main() -> int:
    """CI smoke check script that runs the full test suite.

    Improved version that:
    - Uses the virtual environment in `.venv` explicitly
    - Provides clear logging of steps, commands, and results
    - Returns non-zero exit code on failure
    """
    project_root = Path(__file__).resolve().parent.parent
    logs_dir = project_root / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    log_file = logs_dir / "ci_smoke_check.log"

    # Determine the correct Python executable in .venv
    venv_python = project_root / ".venv" / "Scripts" / "python.exe"
    if not venv_python.exists():
        # Unix-like systems
        venv_python = project_root / ".venv" / "bin" / "python"
    
    if not venv_python.exists():
        print("ERROR: Virtual environment not found at .venv/", file=sys.stderr)
        return 1

    with log_file.open("w", encoding="utf-8") as fh:
        # Write header
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        fh.write(f"{'='*70}\n")
        fh.write(f"CI Smoke Check - {timestamp}\n")
        fh.write(f"{'='*70}\n\n")
        fh.write(f"Project root: {project_root}\n")
        fh.write(f"Python executable: {venv_python}\n")
        fh.write(f"Log file: {log_file}\n\n")
        fh.flush()

        # Verify Python version
        fh.write("Step 1: Verifying Python version...\n")
        fh.flush()
        try:
            version_proc = subprocess.run(
                [str(venv_python), "--version"],
                cwd=str(project_root),
                capture_output=True,
                text=True,
            )
            fh.write(f"  {version_proc.stdout.strip()}\n\n")
            fh.flush()
        except Exception as exc:
            fh.write(f"  ERROR: {exc}\n\n")
            fh.flush()
            return 1

        # Run pytest with the .venv Python
        fh.write("Step 2: Running test suite with pytest...\n")
        cmd = [str(venv_python), "-m", "pytest", "-v", "--tb=short"]
        fh.write(f"  Command: {' '.join(cmd)}\n")
        fh.flush()

        try:
            proc = subprocess.run(
                cmd,
                cwd=str(project_root),
                capture_output=True,
                text=True,
            )
            
            # Write pytest output to log
            fh.write(f"\n{'='*70}\n")
            fh.write("PYTEST OUTPUT:\n")
            fh.write(f"{'='*70}\n")
            if proc.stdout:
                fh.write(proc.stdout)
            if proc.stderr:
                fh.write("\nSTDERR:\n")
                fh.write(proc.stderr)
            fh.write(f"\n{'='*70}\n\n")
            fh.flush()

            # Write summary
            if proc.returncode == 0:
                fh.write("✓ SUCCESS: All tests passed!\n")
                fh.write(f"Exit code: {proc.returncode}\n")
                print("✓ CI smoke check passed!")
            else:
                fh.write(f"✗ FAILURE: Tests failed with exit code {proc.returncode}\n")
                fh.write(f"Exit code: {proc.returncode}\n")
                print(f"✗ CI smoke check failed! Exit code: {proc.returncode}", file=sys.stderr)
                print(f"See {log_file} for details.", file=sys.stderr)
            
            fh.flush()
            return proc.returncode

        except Exception as exc:
            fh.write(f"\n✗ ERROR while invoking pytest: {exc}\n")
            fh.write("Exit code: 1\n")
            fh.flush()
            print(f"✗ ERROR: {exc}", file=sys.stderr)
            return 1


if __name__ == "__main__":
    raise SystemExit(main())
