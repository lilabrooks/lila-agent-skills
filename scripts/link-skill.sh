#!/bin/sh
# Link a single package from this checkout without replacing existing installs.
set -eu

if [ "$#" -ne 2 ]; then
    echo "Usage: sh scripts/link-skill.sh codex|claude SKILL" >&2
    exit 2
fi
case "$1" in
    codex) directory="${HOME:?}/.agents/skills" ;;
    claude) directory="${HOME:?}/.claude/skills" ;;
    *) echo "Choose codex or claude." >&2; exit 2 ;;
esac

name=$2
case "$name" in
    ''|*[!a-z0-9-]*) echo "Invalid skill name: $name" >&2; exit 2 ;;
esac
root=$(CDPATH='' cd -P "$(dirname "$0")/.." && pwd)
package="$root/skills/$name"
link="$directory/$name"
if [ ! -f "$package/SKILL.md" ]; then
    echo "Missing skill package: $package" >&2
    exit 1
fi
if [ -L "$link" ] && [ "$link" -ef "$package" ]; then
    echo "Already linked: $link"
    exit 0
fi
if [ -e "$link" ] || [ -L "$link" ]; then
    echo "Existing installation left unchanged: $link" >&2
    exit 1
fi

mkdir -p "$directory"
ln -s "$package" "$link"
echo "Linked $link to $package"
