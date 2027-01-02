from __future__ import annotations

from pathlib import Path

import pytest
from conftest import SECRET_CHECK_SCRIPT, init_repository, run_python


def test_non_repository_returns_usage_error(tmp_path: Path) -> None:
    result = run_python(SECRET_CHECK_SCRIPT, "--root", tmp_path)

    assert result.returncode == 2
    assert "not a Git repository" in result.stderr


def test_clean_repository_passes(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    init_repository(root)

    result = run_python(SECRET_CHECK_SCRIPT, "--root", root)

    assert result.returncode == 0
    assert "no probable credentials found" in result.stdout


def test_ignored_untracked_file_is_skipped(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    init_repository(root)
    (root / ".gitignore").write_text("ignored.txt\n", encoding="utf-8")
    write_synthetic_credential(root / "ignored.txt")

    result = run_python(SECRET_CHECK_SCRIPT, "--root", root)

    assert result.returncode == 0


def write_synthetic_credential(path: Path) -> None:
    password = "-".join(("correct", "horse", "battery", "staple"))
    path.write_text(f'password = "{password}"\n', encoding="utf-8")


@pytest.mark.parametrize("filename", ["tracked.txt", "--untracked credentials.txt"])
def test_probable_secret_fails(tmp_path: Path, filename: str) -> None:
    root = tmp_path / "repo"
    init_repository(root)
    write_synthetic_credential(root / filename)

    result = run_python(SECRET_CHECK_SCRIPT, "--root", root)

    assert result.returncode == 1
    assert filename in result.stdout
