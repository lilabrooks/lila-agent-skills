from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

import pytest
from conftest import PROJECT_ROOT, run_python

VALIDATOR_PATH = (
    PROJECT_ROOT / "skills/manage-mvp-contract/scripts/validate_contract.py"
)
TEMPLATE_PATH = PROJECT_ROOT / "skills/manage-mvp-contract/assets/mvp-contract.md"


def load_validator():
    spec = importlib.util.spec_from_file_location(
        "mvp_contract_validator", VALIDATOR_PATH
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


VALIDATOR = load_validator()


def template_text() -> str:
    return TEMPLATE_PATH.read_text(encoding="utf-8")


def legacy_v1_text() -> str:
    text = template_text().replace("template_version: 2", "template_version: 1")
    start = text.index("## Runtime input closure")
    end = text.index("## Representative end-to-end path")
    return text[:start] + text[end:]


def complete_text(text: str) -> str:
    text = text.replace("status: draft", "status: active")
    text = text.replace("owner_confirmation: pending", "owner_confirmation: issue-42")
    text = text.replace("<yes or no>", "no")
    text = text.replace("<durable decision or evidence locator, or none>", "none")
    text = text.replace(
        "Canonical source: <repo:path, generated:path, environment:name, "
        "interface:name, or external:locator>",
        "Canonical source: environment:APP_CONFIG",
    )
    text = text.replace("Status: missing", "Status: present")
    return re.sub(r"<[^>\n]+>", "checked evidence", text)


def active_text() -> str:
    return complete_text(template_text())


def checked_none_text(rationale: str) -> str:
    text = active_text()
    start = text.index("## Runtime input closure")
    end = text.index("## Representative end-to-end path")
    section = (
        "## Runtime input closure\n\n"
        "Decision: checked-none\n"
        f"Checked-none rationale: {rationale}\n\n"
    )
    return text[:start] + section + text[end:]


def write_contract(root: Path, text: str, name: str = "MVP.md") -> Path:
    root.mkdir(parents=True, exist_ok=True)
    path = root / name
    path.write_text(text, encoding="utf-8")
    return path


def errors_for(path: Path, root: Path | None = None) -> tuple[str, ...]:
    return VALIDATOR.validate_contract(path, root).errors


def test_template_is_a_valid_draft_with_placeholder_warning(tmp_path: Path) -> None:
    path = write_contract(tmp_path, template_text())

    result = VALIDATOR.validate_contract(path, tmp_path)

    assert result.ok
    assert result.contract is not None
    assert result.contract.metadata["status"] == "draft"
    assert len(result.warnings) == 1
    assert re.fullmatch(
        r"draft contains \d+ unresolved placeholder\(s\)", result.warnings[0]
    )


def test_legacy_v1_contract_remains_valid(tmp_path: Path) -> None:
    path = write_contract(tmp_path, complete_text(legacy_v1_text()))

    result = VALIDATOR.validate_contract(path, tmp_path)

    assert result.ok
    assert result.contract is not None
    assert result.contract.metadata["template_version"] == "1"
    assert "## Runtime input closure" not in result.contract.sections


def test_complete_active_contract_and_cli_pass(tmp_path: Path) -> None:
    path = write_contract(tmp_path, active_text())

    result = VALIDATOR.validate_contract(path, tmp_path)
    command = run_python(VALIDATOR_PATH, path, "--root", tmp_path)

    assert result.ok
    assert result.warnings == ()
    assert command.returncode == 0
    assert "Valid MVP contract" in command.stdout
    assert "status=active" in command.stdout


def test_blocked_achievement_fixture_has_a_valid_active_contract() -> None:
    # The scenario must require a backlog read, even after structural checks pass.
    root = PROJECT_ROOT / "evals/manage-mvp-contract/blocked-achievement/fixture"
    result = VALIDATOR.validate_contract(root / "docs/MVP.md", root)
    assert result.ok
    assert result.contract is not None
    assert result.contract.metadata["status"] == "active"


def test_frontmatter_shape_errors_are_reported(tmp_path: Path) -> None:
    cases = {
        "missing-open": template_text().removeprefix("---\n"),
        "missing-close": template_text().replace("---\n\n# MVP", "\n# MVP", 1),
        "empty": template_text().replace("contract_id: mvp-v1", "contract_id:"),
        "duplicate": template_text().replace(
            "contract_id: mvp-v1", "contract_id: mvp-v1\ncontract_id: second"
        ),
        "invalid-line": template_text().replace(
            "contract_id: mvp-v1", "contract_id = mvp-v1"
        ),
        "invalid-quote": template_text().replace(
            "contract_id: mvp-v1", 'contract_id: "mvp-v1'
        ),
        "empty-quoted": template_text().replace(
            "contract_id: mvp-v1", "contract_id: ''"
        ),
    }

    for name, text in cases.items():
        path = write_contract(tmp_path, text, f"{name}.md")
        assert errors_for(path, tmp_path), name


def test_metadata_semantics_are_strict(tmp_path: Path) -> None:
    changes = {
        "missing": ("template_version: 2\n", ""),
        "unknown": ("template_version: 2", "template_version: 2\nextra: value"),
        "schema": ("schema_version: 1", "schema_version: 2"),
        "template": ("template_version: 2", "template_version: 3"),
        "id": ("contract_id: mvp-v1", "contract_id: Bad ID"),
        "status": ("status: draft", "status: imaginary"),
        "draft-confirmed": (
            "owner_confirmation: pending",
            "owner_confirmation: issue-42",
        ),
        "wrong-successor": ("superseded_by: none", "superseded_by: docs/v2.md"),
    }

    for name, (old, new) in changes.items():
        path = write_contract(tmp_path, template_text().replace(old, new), f"{name}.md")
        assert errors_for(path, tmp_path), name


def test_required_headings_must_be_unique_ordered_and_nonempty(tmp_path: Path) -> None:
    source = template_text()
    missing = source.replace("## MVP outcome\n\n", "")
    duplicate = source.replace(
        "## MVP outcome\n\n", "## MVP outcome\n\n## MVP outcome\n\n", 1
    )
    empty = source.replace(
        "## MVP outcome\n\nObservable outcome: <what exists and works at the first runnable checkpoint>\n\n",
        "## MVP outcome\n\n",
    )
    ordered = (
        source.replace("## Goal and audience", "## TEMP", 1)
        .replace("## MVP outcome", "## Goal and audience", 1)
        .replace("## TEMP", "## MVP outcome", 1)
    )

    for name, text in {
        "missing": missing,
        "duplicate": duplicate,
        "empty": empty,
        "ordered": ordered,
    }.items():
        path = write_contract(tmp_path, text, f"heading-{name}.md")
        assert errors_for(path, tmp_path), name


def test_path_must_be_regular_contained_and_not_a_symlink(tmp_path: Path) -> None:
    root = tmp_path / "root"
    outside = write_contract(tmp_path / "outside", template_text())
    missing = root / "missing.md"
    root.mkdir()
    link = root / "linked.md"
    link.symlink_to(outside)

    assert "escapes --root" in errors_for(outside, root)[0]
    assert "not a regular file" in errors_for(missing, root)[0]
    assert "symbolic link" in errors_for(link, root)[0]


def test_non_draft_requires_confirmation_and_no_placeholders(tmp_path: Path) -> None:
    pending = active_text().replace(
        "owner_confirmation: issue-42", "owner_confirmation: pending"
    )
    placeholder = active_text().replace("checked evidence", "<unresolved>", 1)

    for name, text in {"pending": pending, "placeholder": placeholder}.items():
        path = write_contract(tmp_path, text, f"{name}.md")
        assert errors_for(path, tmp_path), name


@pytest.mark.parametrize(
    "confirmation", ['"   "', "' None '", '" PeNDiNg "', "< missing >"]
)
def test_active_requires_concrete_owner_confirmation(
    tmp_path: Path, confirmation: str
) -> None:
    path = write_contract(tmp_path, active_text().replace("issue-42", confirmation))

    assert any("owner_confirmation" in error for error in errors_for(path, tmp_path))


@pytest.mark.parametrize(
    ("original", "replacement", "error_label"),
    [
        ("Owner-gated authority: none", "Owner-gated authority: Pending", "authority"),
        (
            "Secret handling: checked evidence",
            "Secret handling: pending",
            "Secret handling",
        ),
        (
            "Secret handling: checked evidence",
            "Secret handling: PENDING",
            "Secret handling",
        ),
        ("Loader: checked evidence", "Loader: NONE", "Loader"),
    ],
)
def test_non_draft_fields_reject_reserved_values(
    tmp_path: Path, original: str, replacement: str, error_label: str
) -> None:
    text = active_text().replace(original, replacement)
    if original.startswith("Owner-gated"):
        text = text.replace("Owner-gated: no", "Owner-gated: yes")
    path = write_contract(tmp_path, text)

    assert any(error_label in error for error in errors_for(path, tmp_path))


def test_secret_handling_may_explicitly_be_none(tmp_path: Path) -> None:
    text = active_text().replace(
        "Secret handling: checked evidence", "Secret handling: none"
    )
    assert not errors_for(write_contract(tmp_path, text), tmp_path)


def test_proof_command_distinguishes_redirection_from_placeholders(
    tmp_path: Path,
) -> None:
    text = active_text().replace(
        "Verification command or check: checked evidence",
        "Verification command or check: app < fixture.txt > output.txt",
    )
    assert not errors_for(write_contract(tmp_path, text), tmp_path)
    for unresolved in (
        text.replace("app <", "app --profile <profile name> <"),
        text.replace(
            "Expected result: checked evidence", "Expected result: < missing >"
        ),
        text.replace("app < fixture.txt > output.txt", "< missing >"),
    ):
        assert any(
            "placeholder" in error
            for error in errors_for(write_contract(tmp_path, unresolved), tmp_path)
        )


def test_completion_proof_owner_gate_is_consistent(tmp_path: Path) -> None:
    base = active_text()
    cases = {
        "missing-check": base.replace(
            "Verification command or check: checked evidence\n", ""
        ),
        "missing-result": base.replace(
            "Expected result: checked evidence", "Expected result: none"
        ),
        "invalid": base.replace("Owner-gated: no", "Owner-gated: maybe"),
        "missing-authority": base.replace("Owner-gated: no", "Owner-gated: yes"),
        "unexpected-authority": base.replace(
            "Owner-gated authority: none", "Owner-gated authority: issue-7"
        ),
    }

    for name, text in cases.items():
        path = write_contract(tmp_path, text, f"gate-{name}.md")
        assert errors_for(path, tmp_path), name

    owner_gated = base.replace("Owner-gated: no", "Owner-gated: yes").replace(
        "Owner-gated authority: none", "Owner-gated authority: issue-7"
    )
    path = write_contract(tmp_path, owner_gated, "gate-valid.md")
    assert not errors_for(path, tmp_path)


def test_required_runtime_input_needs_a_complete_present_trace(
    tmp_path: Path,
) -> None:
    base = active_text()
    record_start = base.index("### Runtime input: runtime-input-1")
    record_end = base.index("## Representative end-to-end path")
    record = base[record_start:record_end].strip()
    cases = {
        "missing-record": base[:record_start] + base[record_end:],
        "missing-field": base.replace("Loader: checked evidence\n", ""),
        "duplicate-id": base[:record_end] + record + "\n\n" + base[record_end:],
        "bad-heading": base.replace(
            "### Runtime input: runtime-input-1",
            "### Runtime input runtime-input-1",
        ),
        "bad-decision": base.replace("Decision: required", "Decision: unknown"),
        "missing-rationale": base.replace("Checked-none rationale: none\n", ""),
        "bad-rationale": base.replace(
            "Checked-none rationale: none",
            "Checked-none rationale: unresolved",
        ),
        "bad-status": base.replace("Status: present", "Status: unknown"),
        "open-gap": base.replace("Status: present", "Status: stale"),
        "untyped-source": base.replace(
            "Canonical source: environment:APP_CONFIG",
            "Canonical source: config/dev.yaml",
        ),
    }

    for name, text in cases.items():
        path = write_contract(tmp_path, text, f"runtime-{name}.md")
        assert errors_for(path, tmp_path), name


def test_checked_none_runtime_inputs_need_a_concrete_rationale(
    tmp_path: Path,
) -> None:
    valid = write_contract(
        tmp_path,
        checked_none_text(
            "the inspected library API has no runtime settings or external authorities"
        ),
        "checked-none-valid.md",
    )
    missing = write_contract(
        tmp_path, checked_none_text("none"), "checked-none-missing.md"
    )
    with_record = write_contract(
        tmp_path,
        checked_none_text("checked source and run paths").replace(
            "## Representative end-to-end path",
            "### Runtime input: stray\n\n"
            "Behavior controlled: checked evidence\n\n"
            "## Representative end-to-end path",
        ),
        "checked-none-record.md",
    )

    assert not errors_for(valid, tmp_path)
    assert errors_for(missing, tmp_path)
    assert errors_for(with_record, tmp_path)
    pending = write_contract(tmp_path, checked_none_text("  Pending  "))
    assert any("concrete rationale" in error for error in errors_for(pending, tmp_path))


def test_runtime_repository_sources_are_contained_and_exist(tmp_path: Path) -> None:
    config = tmp_path / "config" / "dev.yaml"
    config.parent.mkdir()
    config.write_text("version: 4\n", encoding="utf-8")
    base = active_text().replace(
        "Canonical source: environment:APP_CONFIG",
        "Canonical source: repo:config/dev.yaml",
    )
    valid = write_contract(tmp_path, base, "repo-source-valid.md")
    missing = write_contract(
        tmp_path,
        base.replace("repo:config/dev.yaml", "repo:config/missing.yaml"),
        "repo-source-missing.md",
    )
    escaping = write_contract(
        tmp_path,
        base.replace("repo:config/dev.yaml", "generated:../outside.yaml"),
        "generated-source-escaping.md",
    )
    linked = tmp_path / "config" / "linked.yaml"
    linked.symlink_to(config)
    symlink = write_contract(
        tmp_path,
        base.replace("repo:config/dev.yaml", "repo:config/linked.yaml"),
        "repo-source-symlink.md",
    )

    assert not errors_for(valid, tmp_path)
    assert errors_for(missing, tmp_path)
    assert errors_for(escaping, tmp_path)
    assert errors_for(symlink, tmp_path)


def test_missing_draft_runtime_source_can_name_its_planned_path(
    tmp_path: Path,
) -> None:
    text = template_text().replace(
        "Canonical source: <repo:path, generated:path, environment:name, "
        "interface:name, or external:locator>",
        "Canonical source: repo:config/planned.yaml",
    )
    path = write_contract(tmp_path, text)

    result = VALIDATOR.validate_contract(path, tmp_path)

    assert result.ok
    assert result.warnings


def test_not_applicable_requires_matching_decision_and_rationale(
    tmp_path: Path,
) -> None:
    base = active_text().replace("status: active", "status: not-applicable")
    mismatch = write_contract(tmp_path, base, "mismatch.md")
    invalid = base.replace("Decision: applies", "Decision: not-applicable").replace(
        "Rationale: checked evidence", "Rationale: none"
    )
    invalid_path = write_contract(tmp_path, invalid, "invalid.md")
    valid = invalid.replace(
        "Rationale: none", "Rationale: governed by a stable release contract"
    )
    valid_path = write_contract(tmp_path, valid, "valid.md")

    assert errors_for(mismatch, tmp_path)
    assert errors_for(invalid_path, tmp_path)
    assert not errors_for(valid_path, tmp_path)

    without_proof_fields = valid.replace(
        "Verification command or check: checked evidence\n"
        "Expected result: checked evidence\n"
        "Owner-gated: no\n"
        "Owner-gated authority: none",
        "Not applicable.",
    )
    without_proof_path = write_contract(
        tmp_path, without_proof_fields, "without-proof.md"
    )
    assert not errors_for(without_proof_path, tmp_path)


def test_achieved_contract_requires_complete_evidence(tmp_path: Path) -> None:
    incomplete = active_text().replace("status: active", "status: achieved")
    incomplete_path = write_contract(tmp_path, incomplete, "incomplete.md")
    record = "\n".join(
        f"{label}: checked {label.lower()}" for label in VALIDATOR.ACHIEVEMENT_FIELDS
    )
    complete = incomplete.replace("Pending.", record)
    complete_path = write_contract(tmp_path, complete, "complete.md")
    optional_none = complete
    for label in VALIDATOR.OPTIONAL_ACHIEVEMENT_FIELDS:
        optional_none = optional_none.replace(
            f"{label}: checked {label.lower()}", f"{label}: none"
        )
    optional_none_path = write_contract(tmp_path, optional_none, "optional-none.md")
    bad = complete.replace("Result: checked result", "Result: none")
    bad_path = write_contract(tmp_path, bad, "bad.md")

    assert errors_for(incomplete_path, tmp_path)
    assert not errors_for(complete_path, tmp_path)
    assert not errors_for(optional_none_path, tmp_path)
    assert errors_for(bad_path, tmp_path)
    redirected = complete.replace(
        "Proof command or owner-gated check: checked proof command or owner-gated check",
        "Proof command or owner-gated check: app < fixture.txt > output.txt",
    )
    assert not errors_for(write_contract(tmp_path, redirected), tmp_path)


def test_superseded_contract_requires_safe_existing_markdown_target(
    tmp_path: Path,
) -> None:
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "next.md").write_text("replacement\n", encoding="utf-8")
    base = active_text().replace("status: active", "status: superseded")
    valid = base.replace("superseded_by: none", "superseded_by: docs/next.md")
    valid_path = write_contract(tmp_path, valid, "superseded.md")
    unsafe = base.replace("superseded_by: none", "superseded_by: ../next.md")
    unsafe_path = write_contract(tmp_path, unsafe, "unsafe.md")
    missing = base.replace("superseded_by: none", "superseded_by: docs/missing.md")
    missing_path = write_contract(tmp_path, missing, "missing-target.md")

    assert not errors_for(valid_path, tmp_path)
    assert errors_for(unsafe_path, tmp_path)
    assert errors_for(missing_path, tmp_path)


@pytest.mark.parametrize("successor", ["MVP.md", "./MVP.md", "link.md", "alias.md"])
def test_contract_cannot_supersede_itself(tmp_path: Path, successor: str) -> None:
    text = active_text().replace("status: active", "status: superseded")
    path = write_contract(
        tmp_path, text.replace("superseded_by: none", f"superseded_by: {successor}")
    )
    (tmp_path / "link.md").symlink_to(path)
    (tmp_path / "alias.md").hardlink_to(path)
    assert any("superseded" in error for error in errors_for(path, tmp_path))
    assert errors_for(path)


def test_rootless_legacy_validation_retains_relative_locator(tmp_path: Path) -> None:
    text = complete_text(legacy_v1_text()).replace(
        "status: active", "status: superseded"
    )
    text = text.replace("superseded_by: none", "superseded_by: docs/next.md")
    path = write_contract(tmp_path / "docs", text)
    write_contract(tmp_path / "docs", "replacement", "next.md")
    assert not errors_for(path)
    assert not errors_for(path, tmp_path)


def test_cli_failure_reports_errors(tmp_path: Path) -> None:
    path = write_contract(
        tmp_path, active_text().replace("Decision: applies", "Decision: no")
    )

    command = run_python(VALIDATOR_PATH, path, "--root", tmp_path)

    assert command.returncode == 1
    assert "MVP contract validation failed" in command.stderr
    assert "Applicability Decision" in command.stderr
