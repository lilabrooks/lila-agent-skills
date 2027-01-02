from __future__ import annotations

from pathlib import Path

import pytest
from conftest import SECRET_CHECK_SCRIPT, git, init_repository, run_python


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


@pytest.mark.parametrize("staged_secret", [True, False])
def test_partial_staging_scans_each_version_without_changing_it(
    tmp_path: Path, *, staged_secret: bool
) -> None:
    root = tmp_path / "repo"
    init_repository(root)
    file = root / "tracked.txt"
    if staged_secret:
        write_synthetic_credential(file)
    else:
        file.write_text("clean change\n", encoding="utf-8")
    git(root, "add", "tracked.txt")
    if staged_secret:
        file.write_text("clean working copy\n", encoding="utf-8")
    else:
        write_synthetic_credential(file)
    index = root / ".git/index"
    before = index.read_bytes(), file.read_bytes()

    staged = run_python(SECRET_CHECK_SCRIPT, "--root", root, "--staged")
    working = run_python(SECRET_CHECK_SCRIPT, "--root", root)

    assert staged.returncode == (1 if staged_secret else 0)
    assert working.returncode == (0 if staged_secret else 1)
    assert (index.read_bytes(), file.read_bytes()) == before


def test_initial_commit_scans_staged_path_even_if_removed_locally(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    init_repository(root, commit=False)
    name = "--draft data/subfolder/example.txt"
    file = root / name
    file.parent.mkdir(parents=True)
    write_synthetic_credential(file)
    git(root, "add", "--", name)
    file.unlink()

    result = run_python(SECRET_CHECK_SCRIPT, "--root", root, "--staged")

    assert result.returncode == 1
    assert name in result.stdout
    assert not file.exists()


def test_staged_deletion_and_gitlink_have_no_blob_to_scan(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    init_repository(root)
    git(root, "rm", "tracked.txt")
    write_synthetic_credential(root / "tracked.txt")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    git(root, "update-index", "--add", "--cacheinfo", f"160000,{head},module")

    result = run_python(SECRET_CHECK_SCRIPT, "--root", root, "--staged")

    assert result.returncode == 0
    assert "no repository files to inspect" in result.stdout


def test_staged_symlink_does_not_read_its_target(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    init_repository(root)
    outside = tmp_path / "external.txt"
    write_synthetic_credential(outside)
    (root / "link.txt").symlink_to(outside)
    git(root, "add", "link.txt")

    result = run_python(SECRET_CHECK_SCRIPT, "--root", root, "--staged")

    assert result.returncode == 0
    assert "no probable credentials found" in result.stdout


def test_staged_scan_fails_when_blob_is_missing(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    init_repository(root)
    missing = "1" * len(git(root, "rev-parse", "HEAD").stdout.strip())
    git(root, "update-index", "--cacheinfo", f"100644,{missing},tracked.txt")

    result = run_python(SECRET_CHECK_SCRIPT, "--root", root, "--staged")

    assert result.returncode == 2
    assert "ERROR" in result.stderr


def test_staged_scan_rejects_unmerged_paths(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    init_repository(root)
    git(root, "branch", "topic")
    for branch in ("topic", "main"):
        git(root, "switch", branch)
        (root / "tracked.txt").write_text(branch + "\n", encoding="utf-8")
        git(root, "commit", "-am", branch)
    assert git(root, "merge", "topic", check=False).returncode == 1

    result = run_python(SECRET_CHECK_SCRIPT, "--root", root, "--staged")

    assert result.returncode == 2
    assert "unmerged" in result.stderr
