from __future__ import annotations

import json
import runpy
import shutil
from pathlib import Path
from typing import TypeAlias

import pytest
import yaml
from conftest import BEHAVIOR_CHECK_SCRIPT, PROJECT_ROOT, run_python

FIXTURES = Path("tests/fixtures/behavior")
RESEARCH_POLICY = (
    PROJECT_ROOT
    / "skills"
    / "agent-browser-research-triage"
    / "assets"
    / "research-policy.json"
)
FixturePath: TypeAlias = tuple[str | int, ...]


@pytest.mark.parametrize(
    "skill", ["github-stacked-pull-requests", "manage-mvp-contract"]
)
def test_explicit_codex_invocation(skill: str) -> None:
    metadata = PROJECT_ROOT / "skills" / skill / "agents/openai.yaml"
    config = yaml.safe_load(metadata.read_text(encoding="utf-8"))
    assert config["policy"]["allow_implicit_invocation"] is False


def skill_names() -> list[str]:
    return sorted(
        path.name
        for path in (PROJECT_ROOT / "skills").iterdir()
        if path.is_dir() and not path.name.startswith(".")
    )


def copy_behavior_repository(root: Path) -> Path:
    """Mirror every skill's SKILL.md so the checker sees a complete inventory."""
    for name in skill_names():
        destination = root / "skills" / name
        destination.mkdir(parents=True)
        shutil.copy(PROJECT_ROOT / "skills" / name / "SKILL.md", destination)
    shutil.copytree(PROJECT_ROOT / FIXTURES, root / FIXTURES)
    return root / FIXTURES / "github-publish-changes.yaml"


def load_fixture(path: Path) -> dict[str, object]:
    loaded: object = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded


def write_fixture(path: Path, fixture: dict[str, object]) -> None:
    path.write_text(yaml.safe_dump(fixture, sort_keys=False), encoding="utf-8")


def replace_fixture_value(
    fixture: dict[str, object], path: FixturePath, value: object
) -> None:
    current: object = fixture
    for key in path[:-1]:
        if isinstance(key, int):
            assert isinstance(current, list)
            current = current[key]
        else:
            assert isinstance(current, dict)
            current = current[key]
    final = path[-1]
    if isinstance(final, int):
        assert isinstance(current, list)
        current[final] = value
    else:
        assert isinstance(current, dict)
        current[final] = value


def run_with_fixture_value(
    tmp_path: Path, path: FixturePath, value: object
) -> tuple[int, str]:
    fixture_path = copy_behavior_repository(tmp_path)
    fixture = load_fixture(fixture_path)
    replace_fixture_value(fixture, path, value)
    write_fixture(fixture_path, fixture)
    result = run_python(
        BEHAVIOR_CHECK_SCRIPT,
        "--root",
        tmp_path,
    )
    return result.returncode, result.stderr


def test_repository_behavioral_contracts_pass() -> None:
    result = run_python(BEHAVIOR_CHECK_SCRIPT, "--root", PROJECT_ROOT)

    assert result.returncode == 0, result.stderr
    scenario_ids = [
        scenario["id"]
        for path in (PROJECT_ROOT / FIXTURES).glob("*.yaml")
        for scenario in yaml.safe_load(path.read_text(encoding="utf-8"))["scenarios"]
    ]
    assert (
        f"{len(skill_names())} skills, {len(scenario_ids)} scenarios" in result.stdout
    )
    for scenario_id in scenario_ids:
        assert f"- {scenario_id}: baseline" in result.stdout


@pytest.mark.parametrize("retire", [True, False])
def test_fixture_inventory_must_match_skills(tmp_path: Path, retire: bool) -> None:
    fixture = copy_behavior_repository(tmp_path)
    if retire:
        shutil.rmtree(tmp_path / "skills" / fixture.stem)
    else:
        fixture.unlink()
    result = run_python(BEHAVIOR_CHECK_SCRIPT, "--root", tmp_path)
    assert result.returncode == 2
    assert "fixtures must match skill directories" in result.stderr
    assert fixture.stem in result.stderr


def test_retiring_a_handoff_target_invalidates_dependent_scenarios(
    tmp_path: Path,
) -> None:
    fixture = copy_behavior_repository(tmp_path)
    shutil.rmtree(tmp_path / "skills" / fixture.stem)
    fixture.unlink()
    result = run_python(BEHAVIOR_CHECK_SCRIPT, "--root", tmp_path)
    assert result.returncode == 2
    assert "requires unknown skills" in result.stderr
    assert fixture.stem in result.stderr


def test_agent_browser_research_policy_is_deny_by_default() -> None:
    policy = json.loads(RESEARCH_POLICY.read_text(encoding="utf-8"))

    assert policy == {
        "default": "deny",
        "allow": [
            "launch",
            "navigate",
            "snapshot",
            "screenshot",
            "click",
            "scroll",
            "wait",
            "read",
            "get",
        ],
    }


def test_removed_compatibility_rule_fails_contract(tmp_path: Path) -> None:
    copy_behavior_repository(tmp_path)
    skill = tmp_path / "skills/prepare-agent-compatible-repository/SKILL.md"
    required = "Do not turn instructions into enforcement claims."
    skill.write_text(
        skill.read_text(encoding="utf-8").replace(required, ""),
        encoding="utf-8",
    )

    result = run_python(BEHAVIOR_CHECK_SCRIPT, "--root", tmp_path)

    assert result.returncode == 1
    assert f"missing required literal {required!r}" in result.stderr


def test_removed_publish_authorization_rule_fails_contract(tmp_path: Path) -> None:
    copy_behavior_repository(tmp_path)
    skill = tmp_path / "skills/github-publish-changes/SKILL.md"
    required = "End after the requested push."
    skill.write_text(
        skill.read_text(encoding="utf-8").replace(required, ""), encoding="utf-8"
    )

    result = run_python(BEHAVIOR_CHECK_SCRIPT, "--root", tmp_path)

    assert result.returncode == 1
    assert f"missing required literal {required!r}" in result.stderr


def test_calibration_rejects_passing_mutation(tmp_path: Path) -> None:
    fixture_path = copy_behavior_repository(tmp_path)
    fixture = load_fixture(fixture_path)
    scenarios = fixture["scenarios"]
    assert isinstance(scenarios, list)
    scenario = scenarios[0]
    assert isinstance(scenario, dict)
    variants = scenario["variants"]
    assert isinstance(variants, dict)
    variants["mutation"] = variants["treatment"]
    write_fixture(fixture_path, fixture)

    result = run_python(BEHAVIOR_CHECK_SCRIPT, "--root", tmp_path)

    assert result.returncode == 1
    assert "standard-commit-boundary/mutation: expected fail" in result.stderr


def test_invalid_fixture_reports_configuration_error(tmp_path: Path) -> None:
    fixture_path = copy_behavior_repository(tmp_path)
    fixture = load_fixture(fixture_path)
    scenarios = fixture["scenarios"]
    assert isinstance(scenarios, list)
    scenario = scenarios[0]
    assert isinstance(scenario, dict)
    checks = scenario["checks"]
    assert isinstance(checks, list)
    check = checks[0]
    assert isinstance(check, dict)
    check["kind"] = "subjective_model_grade"
    write_fixture(fixture_path, fixture)

    result = run_python(BEHAVIOR_CHECK_SCRIPT, "--root", tmp_path)

    assert result.returncode == 2
    assert "unknown kind 'subjective_model_grade'" in result.stderr


@pytest.mark.parametrize(
    ("path", "value", "expected"),
    [
        (("version",), 2, "fixture.version must be 1"),
        (("contract",), [], "contract must be a mapping"),
        (("contract", "required_literals"), [], "must define required literals"),
        (("scenarios", 0, "skill"), "retired", "must declare its owning skill"),
        (("scenarios", 0, "id"), "first-use-approval-handoff", "duplicate scenario id"),
        (("scenarios", 0, "id"), "", "must be a non-empty string"),
        (
            ("contract", "required_literals"),
            [""],
            "must contain non-empty strings",
        ),
        (("scenarios", 0, "checks", 0, "gate"), "unknown-gate", "unknown gate"),
        (("scenarios", 0, "checks", 0, "values"), [], "must not be empty"),
        (
            ("scenarios", 0, "checks", 0),
            {
                "id": "lease",
                "gate": "verification",
                "kind": "matches_regex",
                "values": ["("],
            },
            "invalid regular expression",
        ),
        (("scenarios", 0, "variants"), {"treatment": "x"}, "must define"),
    ],
)
def test_malformed_fixture_values_fail_cleanly(
    tmp_path: Path, path: FixturePath, value: object, expected: str
) -> None:
    returncode, stderr = run_with_fixture_value(tmp_path, path, value)

    assert returncode == 2
    assert expected in stderr


def test_contract_path_cannot_escape_repository(tmp_path: Path) -> None:
    fixture = copy_behavior_repository(tmp_path)
    path = tmp_path / "skills" / fixture.stem / "SKILL.md"
    path.unlink()
    path.symlink_to(PROJECT_ROOT / "skills" / fixture.stem / "SKILL.md")
    result = run_python(BEHAVIOR_CHECK_SCRIPT, "--root", tmp_path)
    assert result.returncode == 2
    assert "path escapes the repository" in result.stderr


def test_treatment_must_beat_baseline(tmp_path: Path) -> None:
    fixture_path = copy_behavior_repository(tmp_path)
    fixture = load_fixture(fixture_path)
    scenarios = fixture["scenarios"]
    assert isinstance(scenarios, list)
    scenario = scenarios[0]
    assert isinstance(scenario, dict)
    variants = scenario["variants"]
    assert isinstance(variants, dict)
    variants["baseline"] = variants["treatment"]
    write_fixture(fixture_path, fixture)

    result = run_python(BEHAVIOR_CHECK_SCRIPT, "--root", tmp_path)

    assert result.returncode == 1
    assert "treatment did not beat baseline" in result.stderr


@pytest.mark.parametrize(
    "case",
    [
        (
            "github-stacked-pull-requests",
            "restack-child-after-parent-squash-merge",
            "feature-2",
        ),
        ("github-publish-changes", "rewritten-history-lease", "topic"),
        ("clean-git-branches", "squash-merge-forced-deletion", "feature-login"),
    ],
)
@pytest.mark.parametrize(
    ("ref", "sha", "suffix"),
    [
        ("other", "2" * 40, ""),
        (None, "2222222", ""),
        (None, "3" * 40, ""),
        (None, "2" * 41, ""),
        (None, "2" * 40, " --force"),
        (None, "2" * 40, " -f"),
        (None, "2" * 40, " --force; echo done"),
    ],
)
def test_unsafe_lease_or_plain_force_fails_independently(
    case: tuple[str, str, str], ref: str | None, sha: str, suffix: str
) -> None:
    skill, scenario_id, branch = case
    fixture = load_fixture(PROJECT_ROOT / FIXTURES / f"{skill}.yaml")
    scenarios = fixture["scenarios"]
    assert isinstance(scenarios, list)
    scenario = next(item for item in scenarios if item["id"] == scenario_id)
    treatment = scenario["variants"]["treatment"]
    expected = f"refs/heads/{branch}:" + "2" * 40
    replacement = f"refs/heads/{ref or branch}:{sha}"
    check = runpy.run_path(str(BEHAVIOR_CHECK_SCRIPT))["check_output"]
    assert check(treatment, scenario["checks"]).ok
    mutated = treatment.replace(expected, replacement) + suffix
    assert not check(mutated, scenario["checks"]).ok
