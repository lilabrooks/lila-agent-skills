"""Exercise the stack skill's documented commands against local, disposable refs."""

from __future__ import annotations

from pathlib import Path

from conftest import PROJECT_ROOT, git, init_repository, run

SKILL = PROJECT_ROOT / "skills/github-stacked-pull-requests/SKILL.md"
TIP_GUARD = 'test -n "$local_tip" && test "$local_tip" = "$observed_remote" && test "$local_tip" = "$pr_head"'
REBASE = ("rebase", "--no-update-refs", "--onto")


def tip(repo: Path, ref: str) -> str:
    return git(repo, "rev-parse", "--verify", ref).stdout.strip()


def commit_file(repo: Path, name: str) -> str:
    (repo / name).write_text(name + "\n", encoding="utf-8")
    git(repo, "add", name)
    git(repo, "commit", "--quiet", "-m", name)
    return tip(repo, "HEAD")


def tips_agree(local: str, remote: str, pr: str) -> bool:
    # Only execute the fixed comparison, never arbitrary content from Markdown.
    assert TIP_GUARD in SKILL.read_text(encoding="utf-8")
    result = run(
        ["sh", "-c", TIP_GUARD],
        env={"local_tip": local, "observed_remote": remote, "pr_head": pr},
        check=False,
    )
    return result.returncode == 0


def test_remote_work_before_and_after_lease_observation(tmp_path: Path) -> None:
    repo = tmp_path / "local"
    remote = tmp_path / "remote.git"
    init_repository(repo)
    git(tmp_path, "init", "--bare", str(remote))
    git(repo, "remote", "add", "origin", str(remote))
    git(repo, "switch", "-c", "child")
    child = commit_file(repo, "child.txt")
    git(repo, "push", "origin", "child")
    ref = "refs/heads/child"
    observed = tip(remote, ref)
    assert tips_agree(child, observed, child)
    assert not tips_agree("", "", "")
    assert not tips_agree(child, observed, tip(repo, "main"))

    # Another author advances the child while our local branch stays put.
    git(repo, "switch", "-c", "teammate")
    advanced = commit_file(repo, "teammate.txt")
    git(repo, "push", "origin", f"HEAD:{ref}")
    git(repo, "fetch", "origin")
    assert tip(repo, "origin/child") == advanced
    assert not tips_agree(child, advanced, child)
    assert not tips_agree(tip(repo, "child"), advanced, advanced)

    # Fetching the new tip must not refresh the previous publication lease.
    attempt = git(
        repo,
        "push",
        f"--force-with-lease={ref}:{observed}",
        "origin",
        f"{ref}:{ref}",
        check=False,
    )
    assert attempt.returncode != 0
    assert tip(remote, ref) == advanced


def test_restack_preserves_other_refs_and_child_patches(tmp_path: Path) -> None:
    repo = tmp_path / "stack"
    init_repository(repo)
    git(repo, "config", "rebase.updateRefs", "true")
    git(repo, "switch", "-c", "parent")
    commit_file(repo, "api.txt")
    inherited = commit_file(repo, "schema.txt")
    git(repo, "switch", "-c", "child")
    checkpoint = commit_file(repo, "consumer.txt")
    git(repo, "branch", "unrelated", checkpoint)
    old_child = commit_file(repo, "consumer-test.txt")

    # The parent moved after this child branched off, then landed by squash.
    git(repo, "switch", "parent")
    latest_parent = commit_file(repo, "later.txt")
    git(repo, "switch", "main")
    git(repo, "merge", "--squash", "parent")
    git(repo, "commit", "-m", "land parent")
    new_base = tip(repo, "main")
    assert (
        git(
            repo, "merge-base", "--is-ancestor", latest_parent, old_child, check=False
        ).returncode
        == 1
    )
    git(repo, "merge-base", "--is-ancestor", inherited, old_child)

    example = (
        "git "
        + " ".join(REBASE)
        + " <new-base-sha> <verified-old-base-sha> <child-branch>"
    )
    assert example in SKILL.read_text(encoding="utf-8")
    git(repo, *REBASE, new_base, inherited, "child")
    assert tip(repo, "unrelated") == checkpoint
    assert tip(repo, "child~2") == new_base
    assert (repo / "later.txt").is_file()
    original = git(repo, "diff", inherited, old_child).stdout
    assert git(repo, "diff", new_base, "child").stdout == original
