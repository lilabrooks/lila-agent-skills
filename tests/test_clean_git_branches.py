"""Check the cleanup skill's exact lease against a disposable local remote."""

from pathlib import Path

from conftest import PROJECT_ROOT, git, init_repository


def test_remote_deletion_requires_the_reviewed_tip(tmp_path: Path) -> None:
    skill = PROJECT_ROOT / "skills/clean-git-branches/SKILL.md"
    example = (
        "git push --no-follow-tags --force-with-lease=refs/heads/<candidate>:<recorded-sha> "
        "<remote> :refs/heads/<candidate>"
    )
    assert example in skill.read_text(encoding="utf-8")
    repo = tmp_path / "repo"
    remote = tmp_path / "remote.git"
    init_repository(repo)
    git(tmp_path, "init", "--bare", str(remote))
    git(repo, "remote", "add", "origin", str(remote))
    reviewed = git(repo, "rev-parse", "HEAD").stdout.strip()
    tag = "refs/tags/unchanged"
    unchanged = "refs/heads/unchanged"
    advanced = "refs/heads/advanced"
    git(repo, "push", "origin", f"HEAD:{tag}", f"HEAD:{unchanged}", f"HEAD:{advanced}")

    # Another writer advances one branch between inspection and deletion.
    git(repo, "commit", "--allow-empty", "-m", "new work")
    latest = git(repo, "rev-parse", "HEAD").stdout.strip()
    git(repo, "push", "origin", f"HEAD:{advanced}")
    for ref in (advanced, unchanged):
        result = git(
            repo,
            "push",
            "--no-follow-tags",
            f"--force-with-lease={ref}:{reviewed}",
            "origin",
            f":{ref}",
            check=False,
        )
        assert (result.returncode == 0) == (ref == unchanged)
    assert git(remote, "rev-parse", advanced).stdout.strip() == latest
    assert git(remote, "rev-parse", tag).stdout.strip() == reviewed
    assert (
        git(
            remote, "show-ref", "--verify", "--quiet", unchanged, check=False
        ).returncode
        == 1
    )
