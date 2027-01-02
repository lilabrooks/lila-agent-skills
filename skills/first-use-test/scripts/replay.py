#!/usr/bin/env python3
"""Build a self-contained offline player from reviewed, redacted session evidence."""

from __future__ import annotations

import argparse
import base64
import json
import os
import struct
import zlib
from pathlib import Path
from typing import Any

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "replay.html"
PNG = b"\x89PNG\r\n\x1a\n"


def read_screen(root: Path, name: str) -> tuple[str, int, int]:
    """Keep static PNG image chunks only. Pixels still need review before capture."""
    file = root / name
    if (
        not name.lower().endswith(".png")
        or Path(name).is_absolute()
        or ".." in Path(name).parts
        or not file.resolve().is_relative_to(root)
        or not file.is_file()
    ):
        raise ValueError(
            "screen must be an existing local PNG inside the manifest directory"
        )
    data = file.read_bytes()
    if not data.startswith(PNG) or data[8:16] != b"\0\0\0\rIHDR":
        raise ValueError("invalid PNG header")
    output = bytearray(PNG)
    offset = len(PNG)
    pixels = False
    while offset + 12 <= len(data):
        size, kind = struct.unpack_from(">I4s", data, offset)
        end = offset + 12 + size
        if end > len(data) or zlib.crc32(data[offset + 4 : end - 4]) != int.from_bytes(
            data[end - 4 : end], "big"
        ):
            raise ValueError("damaged PNG chunk")
        if kind in {b"IHDR", b"PLTE", b"IDAT", b"tRNS", b"IEND"}:
            output.extend(data[offset:end])
        if kind == b"acTL":
            raise ValueError("use one static PNG per step")
        if kind == b"IDAT":
            pixels = True
        if kind == b"IEND":
            break
        offset = end
    else:
        raise ValueError("incomplete PNG")
    width, height = struct.unpack_from(">II", data, 16)
    if not pixels or not width or not height:
        raise ValueError("empty PNG")
    return base64.b64encode(output).decode("ascii"), width, height


def unique_fields(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Reject duplicate JSON keys before one value can overwrite another."""
    record = dict(pairs)
    if len(record) != len(pairs):
        raise ValueError("duplicate JSON key")
    return record


def register_id(value: str, seen: set[str], kind: str) -> None:
    """Compare IDs as displayed, ignoring case and extra whitespace."""
    key = " ".join(value.split()).casefold()
    if key in seen:
        raise ValueError(f"{kind} IDs must be unique")
    seen.add(key)


def fields(
    value: object, required: str, optional: str = "", nested: str = ""
) -> dict[str, Any]:
    """Reject unexpected fields, including raw event logs, before embedding anything."""
    if not isinstance(value, dict):
        raise ValueError("expected a JSON object")
    if missing := set(required.split()) - value.keys():
        raise ValueError("missing field(s) " + ", ".join(sorted(missing)))
    if value.keys() - set((required + " " + optional).split()):
        raise ValueError("unexpected fields, use the reviewed replay schema")
    for key in value.keys() - set(nested.split()):
        if not isinstance(value[key], str) or not value[key].strip():
            raise ValueError(f"{key} must be nonempty text")
    return value


def rows(value: object, key: str) -> list[Any]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{key} must be a nonempty list")
    return value


def target(point: object, previous: tuple[int, int] | None) -> list[float]:
    if (
        previous is None
        or not isinstance(point, list)
        or len(point) != 2
        or any(
            type(n) not in (int, float) or not 0 <= n < limit
            for n, limit in zip(point, previous, strict=True)
        )
    ):
        raise ValueError("point must be [x, y] inside the preceding screen")
    return [point[0] / previous[0], point[1] / previous[1]]


def prepare_run(value: object, root: Path, *, paired: bool, attempts: set[str]) -> None:
    run = fields(
        value,
        "outcome evidence steps" + (" revision attempt" if paired else ""),
        "interpretation" if paired else "interpretation revision attempt",
        "steps",
    )
    if "attempt" in run:
        register_id(run["attempt"], attempts, "attempt")
    previous = None
    for index, item in enumerate(rows(run["steps"], "steps"), 1):
        try:
            step = fields(
                item, "action", "screen text gap point observation inference", "point"
            )
            if len(step.keys() & {"screen", "text", "gap"}) != 1:
                raise ValueError("supply exactly one of screen, text or gap")
            if "point" in step:
                step["point"] = target(step["point"], previous)
            previous = None
            if "screen" in step:
                step["screen"], width, height = read_screen(root, step["screen"])
                previous = (width, height)
        except ValueError as error:
            raise ValueError(f"step {index}: {error}") from error


def render(manifest: Path) -> str:
    data = fields(
        json.loads(
            manifest.read_text(encoding="utf-8"), object_pairs_hook=unique_fields
        ),
        "title sessions",
        nested="sessions",
    )
    sessions: set[str] = set()
    attempts: set[str] = set()
    root = manifest.resolve().parent
    for index, value in enumerate(rows(data["sessions"], "sessions"), 1):
        session = fields(
            value, "id label task", "run before after limitations", "run before after"
        )
        register_id(session["id"], sessions, "session")
        runs = session.keys() & {"run", "before", "after"}
        if runs not in ({"run"}, {"before", "after"}):
            raise ValueError("supply one run or both before and after")
        for key in sorted(runs):
            try:
                prepare_run(session[key], root, paired=key != "run", attempts=attempts)
            except ValueError as error:
                raise ValueError(f"session {index}, {key}: {error}") from error
    # Keep untrusted text inside the inert JSON block, including literal </script>.
    payload = json.dumps(data, ensure_ascii=True, allow_nan=False).replace(
        "<", r"\u003c"
    )
    return TEMPLATE.read_text(encoding="utf-8").replace("<!--REPLAY_JSON-->", payload)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "manifest", type=Path, help="reviewed JSON, see references/replays.md"
    )
    parser.add_argument("output", type=Path, help="new local .html file")
    args = parser.parse_args()
    if args.output.suffix.lower() != ".html":
        parser.error("output must be a new .html file")
    try:
        page = render(args.manifest)
        fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(page)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
