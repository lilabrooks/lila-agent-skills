# Personal agent skills

[![Quality](https://github.com/lilabrooks/lila-agent-skills/actions/workflows/quality.yml/badge.svg?branch=main&event=push)](https://github.com/lilabrooks/lila-agent-skills/actions/workflows/quality.yml?query=branch%3Amain+event%3Apush)
[![Coverage gate](https://img.shields.io/badge/coverage-%E2%89%A595%25-brightgreen)](QUALITY.md#tests-and-coverage)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache_2.0-blue)](LICENSE)

This repository is the version-controlled source for Lila Brooks's reusable
Agent Skills packages. Every direct child of `skills/` is independently
installable and contains a required `SKILL.md` plus any supporting metadata,
references, scripts, or assets.

[Browse the one-page skill catalog](https://lilabrooks.github.io/lila-agent-skills/)
for a compact overview. This README and each package's `SKILL.md` remain the
canonical documentation.

## Skill inventory

| Skill | Purpose | Notes |
| --- | --- | --- |
| `agent-browser-research-triage` | Decides when public-web research warrants `agent-browser` for rendered interaction, page triage, or visual evidence. | Uses isolated, read-only sessions with a bundled deny-by-default policy and keeps final factual sourcing on citation-capable tools. |
| `architecture-decision-interview` | Works through a consequential architecture choice and records the result as an ADR. | Checks repository evidence, credible alternatives, consequences, reversibility, and the authority boundary between a proposed decision and implementation. |
| `clean-git-branches` | Audits and safely cleans local and remote Git branches while checking that default-branch refs stay synchronized. | Handles squash-merged branches, pruning, exact-SHA checks, and verified deletion. |
| `clispecforge-scaffold` | Turns a settled Markdown CLI specification into a small greenfield Python CLI through a checked preview and an explicit apply. | Uses the separate CliSpecForge command for parsing, path validation, preview, and writes; needs version 0.7.0 or newer. |
| `first-use-test` | Plans or runs first-use tests on real interfaces with contrasting simulated users. | Checks what each person believed against saved results and what the next person received. |
| `github-merge-pull-request` | Inspects and merges an exact GitHub pull-request candidate. | Covers merge, squash, and rebase methods; head-SHA guards; queues; bypasses; and separate cleanup authority. |
| `github-publish-changes` | Commits and pushes intended Git changes while preserving unrelated work. | Includes read-only preflight, exact-tree checks, edge-case references, and a changelog. |
| `github-stacked-pull-requests` | Plans, creates, restacks, and lands chains of dependent pull requests where each branch targets the previous one. | Computes bases explicitly, restacks with `git rebase --onto`, and binds force-pushes to branch-qualified leases; hands merges and cleanup to the separate skills. |
| `manage-mvp-contract` | Defines and audits the first runnable product threshold and its completion proof. | Keeps the goal, MVP contract, backlog phases, and implementation slices separate; includes a deterministic structural validator. |
| `prepare-agent-compatible-repository` | Audits and reconciles repository guidance for Codex and Claude Code. | Uses shared `AGENTS.md` rules, small `CLAUDE.md` adapters, scope checks, and explicit host differences. |
| `project-goal-interview` | Turns a project idea or vague brief into a concrete, testable goal. | Covers target behavior, realistic examples, success checks, constraints, non-goals, and a first shippable slice. |
| `verify-repository` | Runs evidence-based repository readiness, QA, coverage, and hygiene audits. | Includes a read-only repository audit script. |
| `write-repository-readme` | Creates, audits, and revises README files for new or existing repositories. | Checks structure, navigation, length, rendered flow, links, commands, badges, and repository facts. |

## Agent compatibility

The core workflow for each package lives in `SKILL.md`. Optional
`agents/openai.yaml` files add Codex interface metadata and can be ignored by
other Agent Skills-compatible hosts. A skill may still name a specific host
when its workflow depends on that host's tools or conventions.

`write-repository-readme` keeps its workflow host-neutral and uses only the
shared Agent Skills `name` and `description` frontmatter. Invoke it as
`$write-repository-readme` in Codex or `/write-repository-readme` in Claude
Code. Its `agents/openai.yaml` file changes Codex presentation only.

`clispecforge-scaffold` is host-neutral in the same way. Invoke it as
`$clispecforge-scaffold` in Codex or `/clispecforge-scaffold` in Claude Code. It
describes tools by capability and uses ordinary shell commands, so the host
supplies the generation and its own approval and file-writing capabilities.

`project-goal-interview` and `architecture-decision-interview` use the same
shared package shape. Invoke them with `$project-goal-interview` and
`$architecture-decision-interview` in Codex, or `/project-goal-interview` and
`/architecture-decision-interview` in Claude Code. Their workflows live entirely
in `SKILL.md`; optional `agents/openai.yaml` files change Codex presentation only.

`manage-mvp-contract` also uses the shared package shape. Invoke it as
`$manage-mvp-contract` in Codex or `/manage-mvp-contract` in Claude Code. Its
standard-library validator checks the repository contract's deterministic
structure without claiming to verify product behavior or owner authority.

Invoke `$first-use-test` in Codex or `/first-use-test` in Claude Code. Keep the
[design](skills/first-use-test/references/design.md),
[session](skills/first-use-test/references/sessions.md), and
[workflow](skills/first-use-test/references/workflows.md) guides with the skill.
Independent sessions require permission and a host that can isolate participants.
A facilitator playing several roles counts as one walkthrough.

This repository keeps shared agent instructions in [AGENTS.md](AGENTS.md). The
root [CLAUDE.md](CLAUDE.md) imports those instructions for Claude Code.

## Install a skill

Use symlinks so installed skills always read the package tracked in this
repository. Codex uses `~/.agents/skills/`; Claude Code uses
`~/.claude/skills/`.

`agent-browser-research-triage` depends on the separate
[`agent-browser`](https://github.com/vercel-labs/agent-browser) CLI. The skill
checks for it and never installs or configures it automatically.

`clispecforge-scaffold` depends on the separate
[CliSpecForge](https://github.com/lilabrooks/clispecforge) command, version
0.7.0 or newer. The skill checks for it and never installs it, its provider
extras, or any credential automatically.

For example, from the repository root:

```bash
skill_name=github-publish-changes

mkdir -p "$HOME/.agents/skills" "$HOME/.claude/skills"
ln -s "$PWD/skills/$skill_name" "$HOME/.agents/skills/$skill_name"
ln -s "$PWD/skills/$skill_name" "$HOME/.claude/skills/$skill_name"
```

Check each destination before creating a link. Preserve or remove an existing
installation deliberately so unique work is not overwritten. Legacy standalone
copies under `~/.codex/skills/` are unsupported because they can drift from the
packages checked in this repository.

## Catalog site

The static catalog lives in `docs/` and is published to GitHub Pages by
`.github/workflows/pages.yml`. The repository must use **GitHub Actions** as its
Pages source.

Preview it locally from the repository root:

```bash
python -m http.server 8000 --directory docs
```

The catalog vendors the published Compact Theme v1.0.0 CSS, JavaScript, fonts,
and license files under `docs/theme/`. Update those files from a tagged
[Compact Theme release](https://github.com/lilabrooks/compact-theme/releases)
rather than from an unversioned branch. Keep installation and compatibility
details here, and keep each workflow's full instructions in its `SKILL.md`.

## Repository checks

Run the full quality gate after changing a skill or repository tooling:

```bash
make check
```

Git hooks are optional. Use `make check` before a standard commit; GitHub
Actions runs the same target.

The full gate checks formatting, lint, types, YAML, package structure,
behavioral contracts, live-eval scenario structure, tests, coverage, probable
credentials, and Git whitespace. Hosted-model eval runs remain manual and store
their generated transcripts and scores outside the tracked tree.

The behavioral contract check covers every current skill and tests the documented
authority boundaries between verification, publishing, pull-request merging,
branch cleanup, and agent compatibility.

An explicit `basic commit` or `quick commit` uses the smaller staged-tree gate:

```bash
make basic-commit-check
```

That gate checks probable credentials and staged whitespace only. See
[QUALITY.md](QUALITY.md) for supported Python versions, coverage policy, tool
exceptions, and the full verification design.

Development dependencies are declared in `pyproject.toml` and locked in
`uv.lock`. Each uv-backed Make target prepares its tools on demand. Installed
skill packages do not use the repository's Python environment.

## Maintenance rules

- Keep one skill per directory under `skills/`.
- Keep each directory name equal to the `name` in its `SKILL.md` frontmatter.
- Preserve supporting files and executable modes.
- Update this inventory when adding, renaming, or removing a skill.
- Keep bundled system skills, plugin caches, credentials, and generated
  validation artifacts out of this repository.
- Use any Agent Skills validator supplied by the active host alongside
  `make check`.

## License

Copyright 2026 Lila Brooks.

The original content of this repository is licensed under the Apache License,
Version 2.0. See [LICENSE](LICENSE) for the full text and [NOTICE](NOTICE) for
the attribution notice that Apache-2.0 asks redistributors to carry forward.

Vendored third-party files keep their own terms:

| Component | Location | License |
| --- | --- | --- |
| Original repository content | everything not listed below | Apache-2.0 |
| Compact Theme CSS and JavaScript | `docs/theme/` | BSD-2-Clause ([license](docs/theme/LICENSE)) |
| IBM Plex fonts | `docs/theme/fonts/` | SIL Open Font License 1.1 ([license](docs/theme/fonts/LICENSE.txt)) |

To cite this repository, see [CITATION.cff](CITATION.cff).
