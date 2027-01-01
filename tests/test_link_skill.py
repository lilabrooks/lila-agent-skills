from __future__ import annotations

import os
import shutil
from pathlib import Path

import pytest
from conftest import PROJECT_ROOT, run

LINK_SCRIPT = Path("scripts/link-skill.sh")


def link_skill(home: Path, host: str, skill: str = "example"):
    return run(
        ["sh", str(home / "local clone" / LINK_SCRIPT), host, skill],
        env={**os.environ, "HOME": str(home)},
        check=False,
    )


@pytest.fixture
def package(tmp_path: Path) -> Path:
    root = tmp_path / "local clone"
    (root / "scripts").mkdir(parents=True)
    shutil.copy(PROJECT_ROOT / LINK_SCRIPT, root / LINK_SCRIPT)
    source = root / "skills/example"
    source.mkdir(parents=True)
    (source / "SKILL.md").write_text("example", encoding="utf-8")
    return source


@pytest.mark.parametrize(
    ("host", "directory"), [("codex", ".agents"), ("claude", ".claude")]
)
def test_link_is_repeatable(
    tmp_path: Path, package: Path, host: str, directory: str
) -> None:
    link = tmp_path / directory / "skills/example"
    for _ in range(2):
        result = link_skill(tmp_path, host)
        assert result.returncode == 0, result.stderr
        assert link.is_symlink() and link.samefile(package)
        assert (link / "SKILL.md").read_text(encoding="utf-8") == "example"
        assert not (package / "example").is_symlink()


@pytest.mark.parametrize("kind", ["file", "directory", "link", "dangling"])
def test_conflicts_are_preserved(tmp_path: Path, package: Path, kind: str) -> None:
    link = tmp_path / ".agents/skills/example"
    link.parent.mkdir(parents=True)
    if kind == "file":
        link.write_text("local", encoding="utf-8")
    elif kind == "directory":
        link.mkdir()
    else:
        link.symlink_to(tmp_path / "other" if kind == "dangling" else package.parent)
    original = link.lstat()
    result = link_skill(tmp_path, "codex")
    assert result.returncode == 1
    assert "left unchanged" in result.stderr
    assert link.lstat() == original
    assert not (link / "example").is_symlink()


@pytest.mark.parametrize(
    ("host", "skill"),
    [("other", "example"), ("codex", "missing"), ("codex", "../skills/example")],
)
def test_invalid_requests_create_no_install(
    tmp_path: Path, package: Path, host: str, skill: str
) -> None:
    assert link_skill(tmp_path, host, skill).returncode != 0
    assert not (tmp_path / ".agents").exists()
    assert not (tmp_path / ".claude").exists()
