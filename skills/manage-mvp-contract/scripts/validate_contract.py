#!/usr/bin/env python3
"""Validate the deterministic structure of an MVP completion contract."""

from __future__ import annotations

import argparse
import ast
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import cast

SUPPORTED_METADATA = {
    "schema_version",
    "template_version",
    "contract_id",
    "status",
    "owner_confirmation",
    "superseded_by",
}
REQUIRED_METADATA = SUPPORTED_METADATA
VALID_STATUSES = {"draft", "active", "achieved", "superseded", "not-applicable"}
REQUIRED_HEADINGS_V1 = (
    "## Applicability",
    "## Goal and audience",
    "## MVP outcome",
    "## Primary interface and environment",
    "## Representative end-to-end path",
    "## Completion proof",
    "## Quality and safety floor",
    "## Dependencies and owner decisions",
    "## Permitted substitutes",
    "## Post-MVP boundary",
    "## Current proof and first gap",
    "## Achievement record",
)
REQUIRED_HEADINGS_BY_TEMPLATE = {
    "1": REQUIRED_HEADINGS_V1,
    "2": (
        *REQUIRED_HEADINGS_V1[:4],
        "## Runtime input closure",
        *REQUIRED_HEADINGS_V1[4:],
    ),
}
ACHIEVEMENT_FIELDS = (
    "Evidence identity",
    "Product source or candidate",
    "Build artifact",
    "Environment and configuration",
    "External dependencies",
    "Proof command or owner-gated check",
    "Fixtures",
    "Result",
    "Owner authorization",
)
OPTIONAL_ACHIEVEMENT_FIELDS = {"Build artifact", "External dependencies", "Fixtures"}
COMPLETION_PROOF_FIELDS = ("Verification command or check", "Expected result")
RUNTIME_INPUT_FIELDS = (
    "Behavior controlled",
    "Producer or authority",
    "Canonical source",
    "Schema or contract",
    "Lifecycle",
    "Loader",
    "Consumer",
    "Environment",
    "Secret handling",
    "Acceptance proof",
    "Status",
)
RUNTIME_INPUT_STATUSES = {"present", "missing", "stale", "fixture-only", "unproved"}
RUNTIME_SOURCE_SCHEMES = {"repo", "generated", "environment", "interface", "external"}
CONTRACT_ID = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
METADATA_LINE = re.compile(r"^(?P<key>[a-z][a-z0-9_]*)\s*:\s*(?P<value>.*)$")
PLACEHOLDER = re.compile(r"<[^>\n]+>")
COMMAND_PREFIXES = (
    "Verification command or check:",
    "Proof command or owner-gated check:",
)
REDIRECTION = re.compile(r"(?<=\S)\s+<\s+[^<>\s]+\s+>\s+(?=\S)")
RUNTIME_INPUT_HEADING = re.compile(
    r"^### Runtime input: (?P<identifier>[a-z0-9][a-z0-9._-]*)$"
)


@dataclass(frozen=True)
class ParsedContract:
    path: Path
    metadata: dict[str, str]
    sections: dict[str, str]
    text: str


@dataclass(frozen=True)
class ValidationResult:
    contract: ParsedContract | None
    errors: tuple[str, ...]
    warnings: tuple[str, ...]

    @property
    def ok(self) -> bool:
        return not self.errors


def decode_scalar(value: str, line_number: int) -> str:
    if not value:
        raise ValueError(f"frontmatter line {line_number} has an empty value")
    if value[0] not in {"'", '"'}:
        return value
    try:
        parsed = ast.literal_eval(value)
    except (SyntaxError, ValueError) as exc:
        raise ValueError(
            f"frontmatter line {line_number} has an invalid quoted value"
        ) from exc
    if not isinstance(parsed, str):
        raise ValueError(f"frontmatter line {line_number} must contain text")
    return parsed


def parse_frontmatter(lines: list[str]) -> tuple[dict[str, str], int]:
    if not lines or lines[0] != "---":
        raise ValueError("contract must begin with YAML frontmatter")
    try:
        closing = lines.index("---", 1)
    except ValueError as exc:
        raise ValueError("contract frontmatter has no closing delimiter") from exc

    metadata: dict[str, str] = {}
    for index, raw_line in enumerate(lines[1:closing], start=2):
        if not raw_line.strip():
            continue
        match = METADATA_LINE.fullmatch(raw_line)
        if match is None:
            raise ValueError(
                f"frontmatter line {index} must be one scalar key-value pair"
            )
        key = match.group("key")
        if key in metadata:
            raise ValueError(f"frontmatter contains duplicate key {key!r}")
        metadata[key] = decode_scalar(match.group("value").strip(), index)
    return metadata, closing


def parse_sections(
    lines: list[str], body_start: int, required_headings: tuple[str, ...]
) -> dict[str, str]:
    heading_positions: list[tuple[str, int]] = []
    for heading in required_headings:
        positions = [
            index
            for index, line in enumerate(lines[body_start:], start=body_start)
            if line == heading
        ]
        if not positions:
            raise ValueError(f"missing required heading {heading!r}")
        if len(positions) != 1:
            raise ValueError(f"required heading {heading!r} must appear exactly once")
        heading_positions.append((heading, positions[0]))

    indexes = [position for _, position in heading_positions]
    if indexes != sorted(indexes):
        raise ValueError("required headings are out of order")

    sections: dict[str, str] = {}
    all_headings = [
        index
        for index, line in enumerate(lines[body_start:], start=body_start)
        if line.startswith("## ")
    ]
    for heading, position in heading_positions:
        following = [index for index in all_headings if index > position]
        end = min(following) if following else len(lines)
        content = "\n".join(lines[position + 1 : end]).strip()
        if not content:
            raise ValueError(f"section {heading!r} must not be empty")
        sections[heading] = content
    return sections


def resolve_contract(path: Path, root: Path | None) -> tuple[Path, Path | None]:
    resolved_root = root.expanduser().resolve() if root is not None else None
    candidate = path.expanduser()
    if not candidate.is_absolute():
        candidate = (resolved_root or Path.cwd()) / candidate
    if candidate.is_symlink():
        raise ValueError("contract path must not be a symbolic link")
    resolved = candidate.resolve()
    if resolved_root is not None:
        try:
            resolved.relative_to(resolved_root)
        except ValueError as exc:
            raise ValueError("contract path escapes --root") from exc
    if not resolved.is_file():
        raise ValueError(f"contract is not a regular file: {resolved}")
    return resolved, resolved_root


def parse_contract(
    path: Path, root: Path | None = None
) -> tuple[ParsedContract, Path | None]:
    resolved, resolved_root = resolve_contract(path, root)
    text = resolved.read_text(encoding="utf-8")
    lines = text.splitlines()
    metadata, closing = parse_frontmatter(lines)
    required_headings = REQUIRED_HEADINGS_BY_TEMPLATE.get(
        metadata.get("template_version", ""), REQUIRED_HEADINGS_V1
    )
    sections = parse_sections(lines, closing + 1, required_headings)
    return ParsedContract(resolved, metadata, sections, text), resolved_root


def field_value(section: str, label: str) -> str | None:
    prefix = f"{label}:"
    matches = [
        line.removeprefix(prefix).strip()
        for line in section.splitlines()
        if line.startswith(prefix)
    ]
    if len(matches) != 1 or not matches[0]:
        return None
    return matches[0]


def count_placeholders(text: str) -> int:
    count = 0
    for line in text.splitlines():
        # Only command fields can use "app < input.txt > output.txt".
        content = (
            REDIRECTION.sub(" ", line.partition(":")[2])
            if line.startswith(COMMAND_PREFIXES)
            else line
        )
        count += len(PLACEHOLDER.findall(content))
    return count


def is_concrete(value: str | None, *, allow_none: bool = False) -> bool:
    if value is None:
        return False
    normalized = value.strip().casefold()
    if normalized in {"", "pending"}:
        return False
    if normalized == "none":
        return allow_none
    return True


def safe_successor(value: str, root: Path | None, current: Path) -> bool:
    if "://" in value:
        return False
    path = Path(value)
    if path.is_absolute() or path.suffix.lower() != ".md" or ".." in path.parts:
        return False
    try:
        target = ((root or current.parent) / path).resolve()
        if root is None:
            # A rootless inspection can reject local aliases, but it cannot
            # require a repository-relative target to exist beside the file.
            return not target.exists() or not target.samefile(current)
        target.relative_to(root)
        return target.is_file() and not target.samefile(current)
    except (OSError, RuntimeError, ValueError):
        return False


def validate_metadata(
    contract: ParsedContract, root: Path | None, errors: list[str]
) -> None:
    metadata = contract.metadata
    missing = sorted(REQUIRED_METADATA - set(metadata))
    unknown = sorted(set(metadata) - SUPPORTED_METADATA)
    if missing:
        errors.append(f"missing frontmatter keys: {missing}")
    if unknown:
        errors.append(f"unsupported frontmatter keys: {unknown}")
    if missing:
        return

    if metadata["schema_version"] != "1":
        errors.append("schema_version must be 1")
    if metadata["template_version"] not in REQUIRED_HEADINGS_BY_TEMPLATE:
        errors.append("template_version must be 1 or 2")
    if CONTRACT_ID.fullmatch(metadata["contract_id"]) is None:
        errors.append("contract_id must use lowercase stable-ID syntax")

    status = metadata["status"]
    if status not in VALID_STATUSES:
        errors.append(f"unsupported status {status!r}")
        return

    confirmation = metadata["owner_confirmation"]
    if status == "draft" and confirmation != "pending":
        errors.append("a draft owner_confirmation must be pending")
    if status != "draft" and (
        not is_concrete(confirmation) or PLACEHOLDER.search(confirmation)
    ):
        errors.append("a non-draft contract requires a durable owner_confirmation")

    successor = metadata["superseded_by"]
    if status == "superseded":
        if not safe_successor(successor, root, contract.path):
            errors.append(
                "a superseded contract requires a safe repository-relative locator "
                "for a different existing Markdown file"
            )
    elif successor != "none":
        errors.append("superseded_by must be none unless status is superseded")


def validate_applicability(contract: ParsedContract, errors: list[str]) -> None:
    section = contract.sections["## Applicability"]
    decision = field_value(section, "Decision")
    rationale = field_value(section, "Rationale")
    expected = (
        "not-applicable"
        if contract.metadata.get("status") == "not-applicable"
        else "applies"
    )
    if decision != expected:
        errors.append(f"Applicability Decision must be {expected!r}")
    if rationale is None:
        errors.append("Applicability requires exactly one non-empty Rationale")
    elif contract.metadata.get("status") != "draft" and not is_concrete(rationale):
        errors.append(
            "a non-draft contract requires a concrete Applicability Rationale"
        )


def validate_completion_proof(contract: ParsedContract, errors: list[str]) -> None:
    if contract.metadata.get("status") in {"draft", "not-applicable"}:
        return
    section = contract.sections["## Completion proof"]
    for label in COMPLETION_PROOF_FIELDS:
        value = field_value(section, label)
        if not is_concrete(value):
            errors.append(f"non-draft completion proof requires a concrete {label}")
    owner_gated = field_value(section, "Owner-gated")
    authority = field_value(section, "Owner-gated authority")
    if owner_gated not in {"yes", "no"}:
        errors.append("Completion proof Owner-gated must be yes or no")
    if owner_gated == "yes" and not is_concrete(authority):
        errors.append("an owner-gated completion proof requires an authority locator")
    if owner_gated == "no" and authority != "none":
        errors.append("a non-owner-gated completion proof must use authority none")


def parse_runtime_input_records(
    section: str, errors: list[str]
) -> tuple[tuple[str, str], ...]:
    lines = section.splitlines()
    headings: list[tuple[str, int]] = []
    for index, line in enumerate(lines):
        if not line.startswith("### "):
            continue
        match = RUNTIME_INPUT_HEADING.fullmatch(line)
        if match is None:
            errors.append(f"invalid Runtime input heading {line!r}")
            continue
        headings.append((match.group("identifier"), index))

    identifiers = [identifier for identifier, _ in headings]
    if len(identifiers) != len(set(identifiers)):
        errors.append("Runtime input IDs must be unique")

    records: list[tuple[str, str]] = []
    for offset, (identifier, position) in enumerate(headings):
        end = headings[offset + 1][1] if offset + 1 < len(headings) else len(lines)
        records.append((identifier, "\n".join(lines[position + 1 : end]).strip()))
    return tuple(records)


def validate_runtime_source(
    value: str,
    root: Path | None,
    require_repo_file: bool,
    errors: list[str],
) -> None:
    scheme, separator, locator = value.partition(":")
    if separator != ":" or scheme not in RUNTIME_SOURCE_SCHEMES or not locator:
        errors.append(
            "Runtime input Canonical source must use repo:, generated:, "
            "environment:, interface:, or external:"
        )
        return
    if scheme not in {"repo", "generated"}:
        return

    path = Path(locator)
    if path.is_absolute() or path == Path(".") or ".." in path.parts:
        errors.append(f"Runtime input {scheme}: source must be a safe relative path")
        return
    if root is None:
        return

    candidate = root / path
    if candidate.is_symlink():
        errors.append(f"Runtime input {scheme}: source must not be a symbolic link")
        return
    try:
        resolved = candidate.resolve()
        resolved.relative_to(root)
    except ValueError:
        errors.append(f"Runtime input {scheme}: source escapes --root")
        return
    if scheme == "repo" and require_repo_file and not resolved.is_file():
        errors.append(f"Runtime input repo: source is not a regular file: {locator}")


def validate_runtime_record(
    identifier: str,
    record: str,
    contract_status: str | None,
    root: Path | None,
    errors: list[str],
) -> None:
    non_draft = contract_status != "draft"
    current_contract = contract_status in {"draft", "active"}
    values: dict[str, str] = {}
    for label in RUNTIME_INPUT_FIELDS:
        value = field_value(record, label)
        if value is None:
            errors.append(
                f"Runtime input {identifier!r} requires exactly one non-empty {label}"
            )
            continue
        values[label] = value

    status = values.get("Status")
    if status is not None and status not in RUNTIME_INPUT_STATUSES:
        errors.append(f"Runtime input {identifier!r} has unsupported Status {status!r}")
    if non_draft and status != "present":
        errors.append(f"non-draft Runtime input {identifier!r} must be present")

    if non_draft:
        for label, value in values.items():
            if not is_concrete(value, allow_none=label == "Secret handling"):
                errors.append(
                    f"non-draft Runtime input {identifier!r} requires a concrete {label}"
                )

    source = values.get("Canonical source")
    if source is not None and PLACEHOLDER.search(source) is None and source != "none":
        require_repo_file = current_contract and status == "present"
        validate_runtime_source(source, root, require_repo_file, errors)


def validate_runtime_inputs(
    contract: ParsedContract, root: Path | None, errors: list[str]
) -> None:
    if contract.metadata.get("template_version") != "2":
        return

    section = contract.sections["## Runtime input closure"]
    decision = field_value(section, "Decision")
    rationale = field_value(section, "Checked-none rationale")
    records = parse_runtime_input_records(section, errors)

    if decision not in {"required", "checked-none"}:
        errors.append("Runtime input closure Decision must be required or checked-none")
        return
    if rationale is None:
        errors.append("Runtime input closure requires one Checked-none rationale")

    if decision == "checked-none":
        if records:
            errors.append(
                "a checked-none Runtime input closure must not contain input records"
            )
        if contract.metadata.get("status") != "draft" and not is_concrete(rationale):
            errors.append(
                "a checked-none Runtime input closure requires a concrete rationale"
            )
        return

    if rationale != "none":
        errors.append(
            "a required Runtime input closure must use Checked-none rationale none"
        )
    if not records:
        errors.append(
            "a required Runtime input closure needs at least one input record"
        )
        return

    contract_status = contract.metadata.get("status")
    for identifier, record in records:
        validate_runtime_record(identifier, record, contract_status, root, errors)


def validate_achievement(contract: ParsedContract, errors: list[str]) -> None:
    if contract.metadata.get("status") != "achieved":
        return
    section = contract.sections["## Achievement record"]
    for label in ACHIEVEMENT_FIELDS:
        value = field_value(section, label)
        if not is_concrete(value, allow_none=label in OPTIONAL_ACHIEVEMENT_FIELDS):
            errors.append(f"achieved contract requires a concrete {label}")


def validate_contract(path: Path, root: Path | None = None) -> ValidationResult:
    try:
        contract, resolved_root = parse_contract(path, root)
    except (OSError, UnicodeError, ValueError) as exc:
        return ValidationResult(None, (str(exc),), ())

    errors: list[str] = []
    warnings: list[str] = []
    validate_metadata(contract, resolved_root, errors)
    validate_applicability(contract, errors)

    status = contract.metadata.get("status")
    placeholders = count_placeholders(contract.text)
    if status == "draft" and placeholders:
        warnings.append(f"draft contains {placeholders} unresolved placeholder(s)")
    elif placeholders:
        errors.append(
            f"non-draft contract contains {placeholders} unresolved placeholder(s)"
        )

    validate_completion_proof(contract, errors)
    validate_runtime_inputs(contract, resolved_root, errors)
    validate_achievement(contract, errors)
    return ValidationResult(contract, tuple(errors), tuple(warnings))


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contract", type=Path, help="MVP contract Markdown file")
    parser.add_argument(
        "--root", type=Path, help="optional repository root used for containment checks"
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    result = validate_contract(args.contract, args.root)
    if not result.ok:
        print("MVP contract validation failed:", file=sys.stderr)
        for error in result.errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    contract = cast(ParsedContract, result.contract)
    status = contract.metadata["status"]
    print(f"Valid MVP contract: {contract.path} (status={status})")
    for warning in result.warnings:
        print(f"Warning: {warning}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
