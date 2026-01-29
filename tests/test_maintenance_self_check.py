"""Self-check tests to verify maintenance tasks were completed correctly.

These tests verify:
1. Virtual environment exists and is functional
2. Dependencies were updated and pinned correctly
3. Required artifacts exist (dependency_report.json, CI script, README)
4. Refactored code behaves correctly in normal and fallback paths
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import List
from unittest.mock import Mock

import pytest

from src.app.service import FileStorage, StorageBackend


class TestVirtualEnvironmentSetup:
    """Verify virtual environment was created and configured properly."""

    def test_venv_directory_exists(self) -> None:
        """Verify .venv directory exists in project root."""
        project_root = Path(__file__).resolve().parent.parent
        venv_dir = project_root / ".venv"
        
        assert venv_dir.exists(), ".venv directory should exist"
        assert venv_dir.is_dir(), ".venv should be a directory"

    def test_venv_has_python_executable(self) -> None:
        """Verify .venv contains a Python executable."""
        project_root = Path(__file__).resolve().parent.parent
        
        # Check for Windows executable
        python_exe = project_root / ".venv" / "Scripts" / "python.exe"
        python_unix = project_root / ".venv" / "bin" / "python"
        
        assert python_exe.exists() or python_unix.exists(), \
            ".venv should contain a Python executable"

    def test_running_from_venv(self) -> None:
        """Verify tests are running from the virtual environment."""
        # When running with .venv, sys.prefix should contain '.venv'
        venv_active = ".venv" in sys.prefix or "venv" in sys.prefix.lower()
        
        assert venv_active, "Tests should be running from .venv"


class TestDependencyMaintenance:
    """Verify dependencies were reviewed, updated, and documented."""

    def test_requirements_file_exists(self) -> None:
        """Verify requirements.txt exists."""
        project_root = Path(__file__).resolve().parent.parent
        req_file = project_root / "requirements.txt"
        
        assert req_file.exists(), "requirements.txt should exist"

    def test_dependencies_are_pinned(self) -> None:
        """Verify all dependencies in requirements.txt are pinned."""
        project_root = Path(__file__).resolve().parent.parent
        req_file = project_root / "requirements.txt"
        
        content = req_file.read_text(encoding="utf-8")
        
        # Check that requests, pytest, and colorama are all pinned
        assert "requests==" in content, "requests should be pinned"
        assert "pytest==" in content, "pytest should be pinned"
        assert "colorama==" in content, "colorama should be pinned"
        
        # Colorama should not be unpinned
        lines = [line.strip() for line in content.split("\n") if line.strip()]
        unpinned_colorama = any(
            line == "colorama" or line.startswith("colorama #")
            for line in lines
            if not line.startswith("#")
        )
        assert not unpinned_colorama, "colorama should be pinned with =="

    def test_dependency_report_exists(self) -> None:
        """Verify dependency_report.json was created."""
        project_root = Path(__file__).resolve().parent.parent
        report_file = project_root / "dependency_report.json"
        
        assert report_file.exists(), "dependency_report.json should exist"

    def test_dependency_report_structure(self) -> None:
        """Verify dependency_report.json has the correct structure."""
        project_root = Path(__file__).resolve().parent.parent
        report_file = project_root / "dependency_report.json"
        
        with report_file.open(encoding="utf-8") as f:
            report = json.load(f)
        
        assert isinstance(report, list), "Report should be a list"
        assert len(report) > 0, "Report should contain at least one entry"
        
        # Check required fields in each entry
        for entry in report:
            assert "package" in entry, "Each entry should have 'package'"
            assert "original_version" in entry, "Each entry should have 'original_version'"
            assert "updated_version" in entry, "Each entry should have 'updated_version'"
            assert "reason" in entry, "Each entry should have 'reason'"

    def test_dependency_report_documents_changes(self) -> None:
        """Verify dependency report documents the expected changes."""
        project_root = Path(__file__).resolve().parent.parent
        report_file = project_root / "dependency_report.json"
        
        with report_file.open(encoding="utf-8") as f:
            report = json.load(f)
        
        packages = {entry["package"] for entry in report}
        
        # Should document changes to at least these packages
        assert "requests" in packages, "Should document requests upgrade"
        assert "pytest" in packages, "Should document pytest upgrade"
        assert "colorama" in packages, "Should document colorama pinning"


class TestRequiredArtifacts:
    """Verify required project artifacts exist."""

    def test_ci_smoke_check_script_exists(self) -> None:
        """Verify CI smoke check script exists."""
        project_root = Path(__file__).resolve().parent.parent
        ci_script = project_root / "scripts" / "ci_smoke_check.py"
        
        assert ci_script.exists(), "scripts/ci_smoke_check.py should exist"

    def test_readme_exists(self) -> None:
        """Verify README.md exists."""
        project_root = Path(__file__).resolve().parent.parent
        readme = project_root / "README.md"
        
        assert readme.exists(), "README.md should exist"

    def test_readme_has_required_sections(self) -> None:
        """Verify README.md contains required documentation."""
        project_root = Path(__file__).resolve().parent.parent
        readme = project_root / "README.md"
        
        content = readme.read_text(encoding="utf-8").lower()
        
        # Check for key sections
        assert "venv" in content or "virtual environment" in content, \
            "README should explain venv setup"
        assert "pytest" in content or "test" in content, \
            "README should explain how to run tests"
        assert "ci" in content or "smoke check" in content, \
            "README should explain CI smoke check"

    def test_gitignore_excludes_venv(self) -> None:
        """Verify .gitignore excludes .venv directory."""
        project_root = Path(__file__).resolve().parent.parent
        gitignore = project_root / ".gitignore"
        
        assert gitignore.exists(), ".gitignore should exist"
        
        content = gitignore.read_text(encoding="utf-8")
        assert ".venv" in content, ".gitignore should exclude .venv/"


class TestRefactoredFunctionBehavior:
    """Verify refactored function maintains correct behavior."""

    def test_refactored_function_normal_path(self) -> None:
        """Verify normal path still works after refactoring."""
        backend = Mock(spec=StorageBackend)
        backend.load_items.return_value = ["  item1  ", "#comment", "item2", ""]
        storage = FileStorage(primary=backend)

        result = storage.process_items()

        # Should filter, strip, sort correctly
        assert result == ["item1", "item2"]
        backend.load_items.assert_called_once()

    def test_refactored_function_fallback_path(self) -> None:
        """Verify fallback path works correctly after refactoring."""
        backend = Mock(spec=StorageBackend)
        backend.load_items.side_effect = RuntimeError("Load failed")
        backend.load_fallback_items.return_value = ["fallback1", "  fallback2  "]
        storage = FileStorage(primary=backend)

        result = storage.process_items(use_fallback_on_error=True)

        # Should use fallback and process correctly
        assert result == ["fallback1", "fallback2"]
        backend.load_items.assert_called_once()
        backend.load_fallback_items.assert_called_once()

    def test_refactored_function_error_propagation(self) -> None:
        """Verify error propagation works when fallback disabled."""
        backend = Mock(spec=StorageBackend)
        backend.load_items.side_effect = ValueError("Test error")
        storage = FileStorage(primary=backend)

        with pytest.raises(ValueError, match="Test error"):
            storage.process_items(use_fallback_on_error=False)

    def test_refactored_function_sorting(self) -> None:
        """Verify sorting behavior is maintained."""
        backend = Mock(spec=StorageBackend)
        backend.load_items.return_value = ["zebra", "apple", "mango", "banana"]
        storage = FileStorage(primary=backend)

        result = storage.process_items()

        assert result == ["apple", "banana", "mango", "zebra"]

    def test_refactored_function_handles_none(self) -> None:
        """Verify None handling is maintained."""
        backend = Mock(spec=StorageBackend)
        backend.load_items.return_value = [None, "valid", None, "other", None]
        storage = FileStorage(primary=backend)

        result = storage.process_items()

        assert result == ["other", "valid"]


class TestTestCoverage:
    """Verify new tests were added for previously untested paths."""

    def test_error_handling_test_file_exists(self) -> None:
        """Verify error handling test file was created."""
        project_root = Path(__file__).resolve().parent.parent
        error_test_file = project_root / "tests" / "test_service_error_handling.py"
        
        assert error_test_file.exists(), \
            "test_service_error_handling.py should exist to test error paths"

    def test_baseline_test_file_still_exists(self) -> None:
        """Verify baseline tests were not removed."""
        project_root = Path(__file__).resolve().parent.parent
        baseline_test = project_root / "tests" / "test_service_baseline.py"
        
        assert baseline_test.exists(), \
            "test_service_baseline.py should still exist"
