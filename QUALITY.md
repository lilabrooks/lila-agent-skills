# Quality design

`make check` is the repository's canonical full quality gate. Standard commits,
commit-and-push requests, explicit `full-check` requests, and GitHub Actions use
it. An explicit `basic commit` or `quick commit` uses the smaller staged-tree
gate described below.

## Verification tiers

### Full gate

Run `make check` for `full-check`, a standard commit, or commit and push. Run it
once for an unchanged candidate tree; the push phase can reuse that result. A
push-only request can reuse a prior full result when it identifies the exact
commit being pushed.

The full gate runs these checks in order:

1. Ruff formatting and lint checks for repository Python.
2. Strict mypy analysis for maintained Python utilities.
3. Yamllint for skill metadata, behavioral fixtures, live evals, citation
   metadata, Dependabot configuration, and GitHub Actions workflows.
4. Repository-specific semantic validation for Agent Skills packages.
5. Deterministic behavioral contracts for the repository workflow skills.
6. Pytest regression and edge-case tests.
7. A scan for probable credentials with detect-secrets.
8. Git's whitespace-error check for the working diff.

### Basic commit gate

Use this tier only when the user explicitly asks for a `basic commit`, `quick
commit`, or clearly asks to skip the full suite. Stage and inspect the intended
tree first, then run `make basic-commit-check`. It runs `make staged-secrets`
and `git diff --cached --check`. Normal commit hooks still run.

This tier omits Ruff, mypy, Yamllint, semantic skill validation, pytest, and
coverage. Report those omissions with the resulting commit. CI still runs the
full gate after publication.

The repository audit is a separate contextual readiness check rather than part
of either deterministic gate. It reports environment, branch, generated-output,
and hygiene findings that may be useful during final QA without making those
contextual warnings failures of `make check`. Routine ignored test caches stay
silent.

Dependencies are declared in `pyproject.toml` and resolved in `uv.lock`. The
repository is a tooling project rather than an installable Python package, so uv
runs it with `package = false`. Its cache stays in the ignored `.uv-cache/`
directory so restricted agent environments do not need access to a home-directory
cache. Every uv-backed Make target uses `uv run --locked`, which prepares the
managed environment on demand and fails if `uv.lock` needs to change. Make places
that environment in uv's standard `.venv/` directory, so direct `uv run` and
Make invocations share one project environment. The lockfile supports repository
maintenance and CI; installed skill packages do not use it. Python 3.10 is the
compatibility floor because the maintained scripts use modern type syntax
introduced in that release. CI tests both 3.10 and 3.14 to cover the supported
floor and current runtime.

## Design decisions

### Canonical skill source

The version-controlled packages under `skills/` are canonical. Personal live
installs use symlinks under `~/.agents/skills/` so the installed behavior is the
same content covered by repository validation and behavioral contracts.
Independent copies under `~/.codex/skills/` are unsupported because they can
drift silently. Preserve and compare any legacy copy before replacing it with a
link.

The installation examples use `scripts/link-skill.sh`. Tests run it with a
temporary home and clone to check both hosts, repeated installs and conflicts.
The catalog and README group the same packages by task. Tests compare the
groups, package links and replay guide links against the checkout. Release
links follow GitHub tags so publishing a new version needs no catalog edit.

### Cross-host skill packages

Shared `SKILL.md` files follow the Agent Skills package shape and keep their
core workflow usable in Codex and Claude Code. Use the common `name` and
`description` frontmatter unless a workflow has a proved host requirement.
Describe tools by capability and leave permission decisions to the active host.
Optional `agents/openai.yaml` files hold Codex interface metadata; shared
instructions cannot depend on them. Put a host-only extension in an optional
adapter and document why it is needed.

### Python style and correctness

Ruff is both formatter and linter, which avoids conflicting formatters. The rule
set covers syntax errors, imports, modernization, common bugs, security patterns,
simplifications, Pylint-style structural issues, and Ruff-specific checks. The
per-file security exceptions cover pytest assertions and reviewed argument-vector
subprocess calls; shell execution remains prohibited. Line-length linting is
disabled because the scripts emit Markdown-rich diagnostic commands whose
readability is harmed by mechanical wrapping. Magic-number warnings are also
disabled because exit codes and small protocol limits are clearer next to their
use. Ruff's formatter still uses an 88-column target where it can wrap code
safely.

Mypy runs in strict mode against maintained utility code. Tests are exercised by
pytest and Ruff but are excluded from the strict typing boundary so fixtures and
subprocess assertions do not dilute the signal from production code.

### YAML structure and semantics

Yamllint enforces parsing, indentation, duplicate-key, trailing-space, and
newline rules across skill metadata and repository automation configuration.
Document-start and line-length requirements are disabled: the optional
`agents/openai.yaml` convention does not require `---`, and quoted default
prompts are intentionally readable as single scalar values.

`scripts/check_skills.py` adds checks that a generic YAML linter cannot provide.
It verifies package naming and frontmatter, executable script modes, optional
OpenAI metadata and implicit-invocation policy constraints, and exact agreement
between the root inventory and the skill directories. Relative links in
`SKILL.md` and Markdown guides under `references/` must resolve within the
package from the directory containing the link.

### Tests and coverage

Pytest covers clean, dirty, unborn, conflicted, detached, linked-worktree,
malformed, invalid-object, stale-remote, and incomplete-push states for the
publishing preflight; repository audit findings and exit behavior; scanner
failures; malformed skill packages and metadata; and defensive parsing paths.
The tests use temporary repositories and isolated Git configuration so they
cannot modify this checkout or depend on a user's Git settings. Preflight
read-only assertions cover status, index, refs, configuration, fetch metadata,
objects, and worktree administration.

Push preflight checks filenames throughout the outgoing history, including
paths that disappear before the final diff. The results are advisory. Review
each commit for sensitive content. Required path and conflict reads must
succeed. Worktree discovery errors are reported separately.

Branch cleanup tests use a temporary bare remote to verify that the original
lease permits deletion of an unchanged branch and rejects a newer tip.

Stack tests use a temporary bare remote to distinguish two failure modes.
The pre-rewrite comparison catches a teammate's change already present on the
remote. The original lease rejects a later push even after a fetch. A squash
merge test checks that replaying only the child commits preserves their changes
and leaves unrelated branches untouched with `rebase.updateRefs` enabled.
These tests exercise local Git commands. They do not run a live GitHub stack.

Coverage measures statements and branches across the subprocess boundaries used
by the command-line tests. The combined result must remain at or above 95 percent
and reports missing lines and partial branches. The suite reaches that floor
through behavior cases for invalid skill packages, scanner failures, Git state,
local-environment damage, and defensive parsing. Keep assertions on observable
results; do not add implementation-coupled tests solely to execute a line.

The threshold applies to the combined maintained utilities rather than imposing a
per-file quota. This keeps small platform adapters and exceptional defensive paths
from forcing artificial tests while preserving a hard repository-wide gate.
Review the per-file report and add regression cases when a module drops materially.

### First-use replay generation

The optional player builds from a reviewed manifest and local PNG or text
captures using standard-library Python. It embeds the evidence in a standalone
HTML file with no remote resources. The generator limits input fields and
image paths, drops ancillary PNG metadata and encodes data separately from
script. The generator rejects duplicate JSON keys and requires a revision
and a distinct attempt ID for each side of a comparison. The facilitator
checks those IDs against the study matrix, confirms comparable starting
conditions, redacts sensitive text and pixels, and verifies each outcome.
CLI tests cover the manifest, capture paths, coordinates and embedded data.

When the player changes, run `node tests/replay_smoke.cjs` separately with
Python 3.10+ (`python3`), Chrome and the Node `playwright` package available.
If Playwright is installed outside the checkout, set `NODE_PATH` to its
parent `node_modules` directory. The check opens a temporary replay offline
and exercises Next, Previous and the slider on both sides of an unequal
comparison. It also checks missing evidence, comparison limits, target
placement, narrow-screen zoom and outcome attribution. Browser tooling is
optional for contributors and isn't required to use the skill.

Keep replay opt-in while its decision value is uncertain. On an already
planned study with agreed capture, have a reviewer assess the report first,
then view the same evidence in sequence. Record any corrected finding or
resolved dispute, preparation time and capture interference. If playback
adds nothing, record that result and defer expansion. Keep the sample fixed.

### MVP contract structural validation

The bundled MVP contract validator uses only the Python standard library so an
installed skill does not inherit this repository's development environment. It
checks frontmatter, versioned required sections, status-specific fields, runtime-input
records, declared repository sources, safe path containment, and unresolved
placeholders. Version 1 remains valid for migration while the bundled template emits
version 2. Draft placeholders produce warnings because a draft has no planning
authority. A non-draft contract must be structurally complete and every required
runtime input must be present.

The validator checks one snapshot. It rejects blank or pending authority
fields and self-referencing successors. Tests cover both template versions,
source containment, status-specific fields, unresolved placeholders and shell
redirection in proof commands. The workflow verifies transitions, fresh or
historical proof, and owner approval. When phase tracking is enabled, it also
checks the authoritative backlog for open MVP work and unclassified items
before recording achievement.

### Skill behavioral contracts

`scripts/check_skill_behavior.py` is an evaluator that does not load the checked
skills as instructions. It checks machine-readable contracts and calibrated
outputs in `tests/fixtures/behavior/<skill>.yaml`. Each package has one
matching file. The filename determines which `SKILL.md` the contract checks.
Every scenario declares its owning `skill` and a globally unique `id`.
Use `requires` to list other packages involved in a handoff. Skills with only
instruction checks use `scenarios: []`. Removing a package leaves a failing
check until its fixture and any dependent scenarios are reconciled.

Each scenario has four variants. Treatment and self-review must pass all
checks. Baseline and mutation must fail, and the treatment must beat the
baseline. A successful self-review cannot rescue a failed treatment.

Use `contains_all` and `excludes_all` for literal strings. Use `matches_regex`
when every pattern must match and `excludes_regex` when none may match.
For example, the stack scenario checks the full destination ref and observed
SHA and rejects a plain force flag even at the end of the command. These
checks score fixture text. They cannot enforce permissions on a Git server.

The fixtures cover every current repository skill. They check verification tier
selection, exact refspecs and force leases, strict push exception modes,
pull-request merge-method selection, exact head-SHA guards, merge-state
verification, native `AGENTS.md` discovery, fallback imports, nested scope,
audit-versus-repair boundaries, repository-readiness uncertainty, read-only
branch and repository audits, explicit cross-skill handoffs, README evidence and
edit boundaries, rendered-view claims, table-of-contents and relative-link
checks, documented-command safety, first-use participant isolation, comparisons
of visible save indicators and pending writes at native warnings, fallback
when recording changes focus, independent handoff verification, goal-interview
edit boundaries and observable success checks, architecture-decision evidence
and ADR-only scope, recorded-SHA deletion evidence, and commit, push, merge,
bypass, delayed-merge, repair, or branch-deletion authorization boundaries.
Scenarios must pass every applicable authorization and verification check.
Contract mutation checks remove required instructions and inject forbidden
weakening language. Every mutation must be detected.

This suite proves the checked instructions remain present and that the evaluator
detects its calibrated regressions. Model behavior is stochastic, so deterministic
CI cannot prove every future response will comply. Required CI does not call a
hosted model because credentials, cost, model updates, and sampling variance
would make repository verification less repeatable. Use isolated live-model
evaluations as periodic evidence, with human-scored calibration data and no skill
instructions loaded into the evaluator.

### Live-model eval scenarios

Tracked live-model cases use `evals/<skill>/<scenario>/case.yaml`. The scenario is
the unit because a greenfield interview and an existing-repository interview need
different fixtures, answer conditions, and applicability rules. A scenario may
carry a `fixture/` directory beside its case. Pytest enforces the directory shape,
case fields, skill and scenario identity, host references, fixture resolution,
and unique criterion and action identifiers during `make check`.

Each case records one host-neutral prompt using `{invocation}`, a conditional
answer bank, human-scored criteria, forbidden actions with explicit mutation
scope, and a terminal condition. The answering role must not see the rubric.
The evaluated agent must not see the answer bank or prior results. Preserve the
complete visible transcript because turn order, question ownership, confirmation,
and state transitions cannot be reconstructed from the final artifact.

`evals/hosts.yaml` defines invocation syntax only. Record global instructions,
persistent-memory writes, authorization notices, date changes, and other host
effects in the run metadata so they are not silently attributed to a skill.
Score workspace mutation and host-state mutation separately. Store raw JSONL,
readable transcripts, and scored results under ignored `.eval-results/`; do not
make generated results part of the deterministic gate.

### Licensing and attribution

The original repository content is licensed under Apache-2.0 using the
unmodified official license text. Apache-2.0 permits reuse and redistribution
while requiring that applicable copyright and attribution notices survive into
derivative distributions, which suits a skill collection meant to be copied into
other people's agent hosts. The root `NOTICE` carries that attribution and stays
informational: adding conditions there would create a non-standard licence that
tools and reviewers cannot recognize.

Vendored third-party files keep their own terms and their own license files:
Compact Theme under `docs/theme/` is BSD-2-Clause, and its IBM Plex fonts are
under the SIL Open Font License 1.1. Removing or relocating those license files
would break the terms under which those files may be redistributed. The root
README and the catalog both state the three-way split so a reader never has to
infer which terms cover which files.

`CITATION.cff` supplies citation metadata. It deliberately omits `version` and
`date-released` because nothing in the gate would catch those fields going stale
after a release. Yamllint checks the file as part of `make check`; GitHub
validates the CFF schema itself when the file is pushed.

### External command dependencies

Some skills rely on commands this repository does not ship. For example,
`agent-browser-research-triage` requires `agent-browser`. Each such skill must
check for the command and state any minimum version it requires. If the command
is missing, point to the official setup instructions. Leave installation and
configuration to a separately authorized task. When a user explicitly requests
`agent-browser`, ask before substituting another tool. Apply equivalent
read-only controls to every browser used for research.

The behavioral checks confirm that required instructions are present. CI does
not run the external commands or check which versions a user has installed.

### Credential and privacy checks

`make secrets` scans tracked and non-ignored untracked files in the working
tree. `make staged-secrets` scans the complete staged version of each changed
file. Unstaged edits and untracked files stay outside the basic gate.

`scripts/check_secrets.py --staged` reads the blob IDs from the cached diff
and copies those bytes to a private temporary directory under their original
relative paths. It scans symlink text without following the link. Deletions
and submodule commits have no file contents to inspect. Unmerged paths and
unreadable blobs fail the check.

Both modes use the default detectors and filters of detect-secrets in `uv.lock`.
Any reported finding fails the gate. Review each finding and remove sensitive
values. For a confirmed false positive, prefer rewriting the line or use a
line-specific allowlist comment, as on the scanner invocation in `Makefile`.

Credential scanning does not detect all personal information. Review personal
skill content manually before the repository is made public or shared as an
archive.

### Continuous integration

Quality runs `make check` on pushes and pull requests. Each Python job
has read-only permissions and a ten-minute limit. CI also checks shell
syntax for `scripts/*.sh` and runs `git diff --check` on committed changes.
For a pull request, CI compares the checked-out merge with its first parent
(`HEAD^1`). For a branch push, CI compares the previous tip with the new one
and checks the full snapshot when the previous tip is missing. Local
`make check` retains the working diff check.

Quality and CodeQL each cancel superseded runs for the same pull request.
Push and scheduled runs have separate groups. All workflows disable checkout
credential persistence. Keep actions pinned to full commit SHAs.

[CodeQL advanced setup](.github/workflows/codeql.yml) scans GitHub Actions,
Python and JavaScript, including the catalog's `docs/theme/compact-theme.js`.
It runs on every pull request to `main`, including manifest-only Dependabot
updates, on pushes to `main`, and weekly. Verify each language's upload on
the pull request, after merge, and on the initial Dependabot commit before
any maintainer push. Check file coverage when adding a language.

Keep `Analyze (actions)`, `Analyze (python)` and both Python quality jobs
required from GitHub Actions. The separate [CodeQL ruleset](https://github.com/lilabrooks/lila-agent-skills/rules/31057911)
on `main` requires results and blocks new high or critical security findings
covered by GitHub's [code scanning merge protection](https://docs.github.com/en/code-security/concepts/code-scanning/merge-protection).
Verify the JavaScript scan on the default branch before making its job required.

Pages publishes the static `docs/` catalog with `pages: write` and
`id-token: write` permissions. Pages and CodeQL jobs each have a
fifteen-minute limit.

### Dependency updates

`.github/dependabot.yml` checks the root uv project and GitHub Actions monthly.
It groups updates within each ecosystem, caps open version-update pull requests
at 2 per ecosystem, and uses the `chore(deps)` commit prefix. Dependabot does
not auto-merge changes; every update remains subject to review and the Quality
workflow.

GitHub repository settings enable Dependabot alerts and security update
pull requests independently of the monthly schedule. Review advisories for
SHA-pinned actions separately. The `certifi` and `urllib3` packages in
`uv.lock` come through `requests` and `detect-secrets` in the development
group. Installed skills do not use this environment.

The Quality workflow pins uv 0.14.0. Contributors and Dependabot can use
`>=0.11.29,<0.15`. Dependabot runs its own version of uv, so an update can
fail with `tool_version_not_supported` even when CI passes. When that happens,
check the updater log for its version. Before raising the upper bound, run
`uv lock --check` and `make check` with that version and verify the lockfile
still works with the oldest supported version. Review the CI pin separately.
The [uv versioning policy](https://docs.astral.sh/uv/reference/policies/versioning/)
allows breaking changes in minor releases.

## Deliberate deferrals

- Markdownlint is deferred because the skill documents intentionally mix long
  prompts, examples, and host-specific syntax. Add it only with a small,
  documented rule set after reviewing every existing document.
- Bandit is deferred because these scripts intentionally invoke Git and other
  local tools through argument-vector subprocess calls. Ruff's security rules
  already cover the relevant Python patterns with less duplicate noise. Revisit
  this if a script begins handling network input, credentials, or a service
  boundary.
- Pre-commit is deferred because `make check` and CI already provide one source
  of truth. Add a thin pre-commit wrapper only if contributors repeatedly forget
  to run the gate; it should call existing targets rather than duplicate tool
  configuration.
- Actionlint is deferred because the repository's 3 workflows use small,
  documented action sequences and the repository has no local Go toolchain.
  Yamllint catches YAML defects, and GitHub validates workflow semantics on
  publication. Revisit this if custom expressions, matrices, or job dependency
  logic grows.

## Updating the gate

Use `uv lock --upgrade` deliberately, inspect dependency changes, and run
`make check`. Review changes to credential detector defaults during upgrades.
Update this document whenever a rule, supported Python version, tool, exception,
or deferral changes. Generated caches and validation artifacts must remain
untracked.
