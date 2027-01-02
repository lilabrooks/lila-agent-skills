from __future__ import annotations

import base64
import json
import os
import struct
import zlib
from pathlib import Path
from typing import Any

import pytest
from conftest import PROJECT_ROOT, run_python

SKILL = PROJECT_ROOT / "skills/first-use-test"
SCRIPT = SKILL / "scripts/replay.py"
FIXTURE = PROJECT_ROOT / "tests/fixtures/first_use_replay.json"


def png(
    width: int = 8, height: int = 4, *, metadata: bool = False, animated: bool = False
) -> bytes:
    def chunk(kind: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + kind
            + data
            + struct.pack(">I", zlib.crc32(kind + data))
        )

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0))
        + (chunk(b"tEXt", b"Note\0unreviewed") if metadata else b"")
        + (chunk(b"acTL", struct.pack(">II", 2, 0)) if animated else b"")
        + chunk(b"IDAT", zlib.compress(bytes((width + 1) * height)))
        + chunk(b"IEND", b"")
    )


def write_data(root: Path, data: Any) -> Path:
    path = root / "input.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def embedded(output: Path) -> dict[str, Any]:
    page = output.read_text(encoding="utf-8")
    raw = page.split('<script id="evidence" type="application/json">', 1)[1].split(
        "</script>", 1
    )[0]
    return json.loads(raw)


def test_preserves_single_and_uneven_paired_traces(tmp_path: Path) -> None:
    output = tmp_path / "sessions.html"
    run_python(SCRIPT, FIXTURE, output, check=True)
    assert embedded(output) == json.loads(FIXTURE.read_text(encoding="utf-8"))
    if os.name == "posix":
        assert output.stat().st_mode & 0o077 == 0
    original = output.read_bytes()
    assert run_python(SCRIPT, FIXTURE, output).returncode == 2
    assert output.read_bytes() == original


def test_accepts_matching_steps_on_distinct_attempts(tmp_path: Path) -> None:
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    single, pair = data["sessions"]
    single["run"].update(revision="v1", attempt="A1")
    pair["after"] = dict(pair["before"], revision="v2", attempt="B2")
    output = tmp_path / "sessions.html"
    run_python(SCRIPT, write_data(tmp_path, data), output, check=True)
    assert embedded(output) == data


def test_documented_example_embeds_portable_images_and_normalizes_prior_coordinates(
    tmp_path: Path,
) -> None:
    reference = (SKILL / "references/replays.md").read_text(encoding="utf-8")
    data = json.loads(reference.split("```json\n")[1].split("```")[0])
    steps = data["sessions"][0]["run"]["steps"]
    steps[1].update(action="Participant clicked Submit", point=[6, 1])
    (tmp_path / "A").mkdir()
    (tmp_path / "A/00.png").write_bytes(png(metadata=True))
    (tmp_path / "A/01.png").write_bytes(png(2, 2))
    manifest = write_data(tmp_path, data)
    output = tmp_path / "player.html"
    run_python(SCRIPT, manifest, output, check=True)
    page = output.read_text(encoding="utf-8")
    assert "A/00.png" not in page and str(tmp_path) not in page
    initial, result = embedded(output)["sessions"][0]["run"]["steps"]
    assert base64.b64decode(initial["screen"]) == png()
    assert base64.b64decode(result["screen"]) == png(2, 2)
    assert result["point"] == [0.75, 0.25]


def test_html_in_evidence_remains_data(tmp_path: Path) -> None:
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    data["title"] = "</script><script>alert('untrusted')</script>"
    data["sessions"][0]["run"]["steps"][0]["text"] = "<img src=bad onerror=alert(1)>"
    output = tmp_path / "sessions.html"
    run_python(SCRIPT, write_data(tmp_path, data), output, check=True)
    page = output.read_text(encoding="utf-8")
    assert data["title"] not in page
    assert "<img src=bad" not in page
    assert embedded(output) == data


@pytest.mark.parametrize("key", ["title", "id", "outcome", "action"])
def test_rejects_duplicate_keys_at_every_level(tmp_path: Path, key: str) -> None:
    raw = FIXTURE.read_text(encoding="utf-8")
    manifest = tmp_path / "duplicate.json"
    marker = f'"{key}":'
    manifest.write_text(
        raw.replace(marker, f'{marker} "overwritten", {marker}', 1), encoding="utf-8"
    )
    output = tmp_path / "bad.html"
    result = run_python(SCRIPT, manifest, output)
    assert result.returncode == 2 and "duplicate JSON key" in result.stderr
    assert not output.exists()


@pytest.mark.parametrize(
    ("field", "value", "reason"),
    [
        ("sessions", [], "nonempty list"),
        ("title", 42, "nonempty text"),
        ("sessions.0.run.evidence", None, "missing field"),
        ("sessions.0.run.steps", [], "nonempty list"),
        ("sessions.0.run.steps.0", "raw", "JSON object"),
        ("sessions.0.run.steps.0.input", ["paste"], "unexpected fields"),
        ("sessions.0.run.steps.0.gap", "missing", "exactly one"),
        ("sessions.0.run.steps.0.point", [0, 0], "preceding screen"),
        ("sessions.0.run.steps.1.point", [0, 0], "preceding screen"),
        ("sessions.1.id", "A", "unique"),
        ("sessions.1.id", "  a ", "unique"),
        ("sessions.1.limitations", ["raw"], "nonempty text"),
        ("sessions.1.before.attempt", None, "missing field"),
        ("sessions.1.after.attempt", None, "missing field"),
        ("sessions.1.before.revision", None, "missing field"),
        ("sessions.1.after.revision", None, "missing field"),
        ("sessions.1.before.revision", " ", "nonempty text"),
        ("sessions.1.after.attempt", " ", "nonempty text"),
        ("sessions.1.after.attempt", "B1", "attempt IDs must be unique"),
        ("sessions.1.before.attempt", " b2 ", "attempt IDs must be unique"),
        ("sessions.0.run.attempt", "B1", "attempt IDs must be unique"),
        ("sessions.1.before", None, "both before and after"),
        ("sessions.1.run", {}, "both before and after"),
    ],
)
def test_refuses_ambiguous_records(
    tmp_path: Path, field: str, value: object, reason: str
) -> None:
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    *parts, key = field.split(".")
    node = data
    for part in parts:
        node = node[int(part) if part.isnumeric() else part]
    if value is None:
        del node[key]
    else:
        node[int(key) if key.isnumeric() else key] = value
    output = tmp_path / "bad.html"
    result = run_python(SCRIPT, write_data(tmp_path, data), output)
    assert result.returncode == 2 and reason in result.stderr
    assert not output.exists()


@pytest.mark.parametrize(
    "screen",
    [
        "../outside.png",
        "linked.png",
        "https://example.invalid/a.png",
        "missing.png",
        "bad.svg",
        "bad.png",
        "animated.png",
        "truncated.png",
        "broken.png",
    ],
)
def test_rejects_unsafe_and_broken_captures(tmp_path: Path, screen: str) -> None:
    root = tmp_path / "study"
    root.mkdir()
    outside = tmp_path / "outside.png"
    outside.write_bytes(png())
    (root / "linked.png").symlink_to(outside)
    (root / "bad.svg").write_bytes(png())
    (root / "bad.png").write_bytes(b"Other file")
    (root / "animated.png").write_bytes(png(animated=True))
    (root / "truncated.png").write_bytes(png()[:-12])
    (root / "broken.png").write_bytes(png()[:-1] + b"\x00")
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    data["sessions"][0]["run"]["steps"][0] = {"action": "Start", "screen": screen}
    output = root / "bad.html"
    result = run_python(SCRIPT, write_data(root, data), output)
    assert result.returncode == 2 and "step 1" in result.stderr
    assert not output.exists()


@pytest.mark.parametrize("point", [[8, 1], [1], [3, -1], [True, False], "3,1"])
def test_rejects_invalid_coordinates(tmp_path: Path, point: object) -> None:
    (tmp_path / "frame.png").write_bytes(png())
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    steps = data["sessions"][0]["run"]["steps"]
    steps[0] = {"action": "Start", "screen": "frame.png"}
    steps[1]["point"] = point
    result = run_python(SCRIPT, write_data(tmp_path, data), tmp_path / "bad.html")
    assert result.returncode == 2 and "preceding screen" in result.stderr
