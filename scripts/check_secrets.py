#!/usr/bin/env python3
"""Scan repository files for probable credentials."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def repository_files(root: Path) -> list[str]:
    """Return tracked and non-ignored untracked files using Git's path rules."""
    result = subprocess.run(
        [
            "git",
            "-C",
            str(root),
            "ls-files",
            "--cached",
            "--others",
            "--exclude-standard",
            "-z",
        ],
        check=False,
        capture_output=True,
    )
    if result.returncode != 0:
        detail = result.stderr.decode(errors="replace").strip()
        raise RuntimeError(detail or "Git could not enumerate repository files")

    return [os.fsdecode(item) for item in result.stdout.split(b"\0") if item]


def staged_files(root: Path, snapshot: Path) -> list[str]:
    """Copy changed index blobs under their original paths, without checkout filters."""
    git = ["git", "--no-replace-objects", "-C", str(root)]
    # With renames disabled, each raw record has one header and one NUL-delimited path.
    result = subprocess.run(
        [*git, "diff", "--cached", "--raw", "--no-abbrev", "--no-renames", "-z", "--"],
        check=True,
        stdout=subprocess.PIPE,
    )
    records = result.stdout.removesuffix(b"\0").split(b"\0") if result.stdout else []
    filenames = []
    for header, raw_path in zip(records[::2], records[1::2], strict=True):
        _, mode, _, oid, status = header.split()
        if status == b"U":
            raise RuntimeError("resolve unmerged paths before scanning the index")
        if status == b"D" or mode == b"160000":  # Deletions and submodule commits.
            continue
        name = os.fsdecode(raw_path)
        path = Path(name)
        if path.is_absolute() or ".." in path.parts:
            raise RuntimeError("invalid staged path")
        target = snapshot / path
        target.parent.mkdir(parents=True, exist_ok=True)
        # Store symlink text as an ordinary file. Never follow it to another file.
        with target.open("xb") as output:
            subprocess.run(
                [*git, "cat-file", "blob", oid.decode("ascii")],
                check=True,
                stdout=output,
            )
        filenames.append(name)
    return filenames


def scan_files(executable: str, root: Path, filenames: list[str]) -> int:
    """Run detect-secrets-hook and return its exit status."""
    if not filenames:
        print("Secret scan: no repository files to inspect.")
        return 0

    result = subprocess.run(
        [executable, "--", *filenames],
        cwd=root,
        check=False,
    )
    if result.returncode == 0:
        print("Secret scan: no probable credentials found.")
    return result.returncode


def run_scan(root: Path, *, staged: bool = False) -> int:
    executable = shutil.which("detect-secrets-hook")
    if executable is None:
        print(
            "ERROR: detect-secrets-hook is unavailable; run `make secrets`.",
            file=sys.stderr,
        )
        return 2

    try:
        if staged:
            with TemporaryDirectory() as directory:
                snapshot = Path(directory)
                return scan_files(executable, snapshot, staged_files(root, snapshot))
        return scan_files(executable, root, repository_files(root))
    except (OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=Path.cwd(),
        help="Repository root (default: current directory)",
    )
    parser.add_argument(
        "--staged", action="store_true", help="Scan changed files from the Git index"
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    root = args.root.resolve()

    if not (root / ".git").exists():
        print(f"ERROR: not a Git repository: {root}", file=sys.stderr)
        return 2
    return run_scan(root, staged=args.staged)


if __name__ == "__main__":
    raise SystemExit(main())
