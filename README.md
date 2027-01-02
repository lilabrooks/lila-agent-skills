# Personal agent skills

[![Quality](https://github.com/lilabrooks/lila-agent-skills/actions/workflows/quality.yml/badge.svg?branch=main&event=push)](https://github.com/lilabrooks/lila-agent-skills/actions/workflows/quality.yml?query=branch%3Amain+event%3Apush)
[![Coverage gate](https://img.shields.io/badge/coverage-%E2%89%A595%25-brightgreen)](QUALITY.md#tests-and-coverage)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache_2.0-blue)](LICENSE)

Guide Claude Code and OpenAI Codex with the questions you ask, the
trade-offs you weigh, and the checks you run in your own engineering work.

Use the [architecture interview](skills/architecture-decision-interview/SKILL.md)
to compare design alternatives against your project’s constraints, record
why you chose one, and decide when to revisit it.
With [first-use testing](skills/first-use-test/SKILL.md), see where
simulated users get stuck on real interfaces and whether they understand
the results of their actions.

[Browse the skill catalog](https://lilabrooks.github.io/lila-agent-skills/)
or [install a skill](#install-a-skill). Each folder in [`skills/`](skills/)
is an independent package. Its `SKILL.md` contains the instructions and
may point to supporting references, scripts, or assets.

## Skill inventory

<a href="docs/diagrams/skills-map.svg">
  <picture>
    <source media="(max-width: 600px)" srcset="docs/diagrams/skills-map-mobile.svg">
    <img src="docs/diagrams/skills-map.svg" width="100%" alt="Open the full-size map of all 12 skills grouped by task, from planning and research to building, testing and Git workflows.">
  </picture>
</a>

The [catalog](https://lilabrooks.github.io/lila-agent-skills/) follows `main`.
For a fixed version, see the [tagged releases](https://github.com/lilabrooks/lila-agent-skills/releases).
Each release contains the skills available at its tag.

### Research and discovery

| Skill | Purpose | Notes |
| --- | --- | --- |
| `agent-browser-research-triage` | Decide when public web research needs a browser. | Use `agent-browser` in an isolated, read-only session to screen sources or inspect interactive pages. Verify claims with sources you can cite. |
| `project-goal-interview` | Define or refine a project goal you can test. | Use concrete examples to agree on what to build first, how to measure success, and what’s out of scope. |

### Architecture and planning

| Skill | Purpose | Notes |
| --- | --- | --- |
| `architecture-decision-interview` | Choose a design that fits your project’s constraints and record why. | An architecture decision record (ADR) captures the alternatives, trade-offs, and reasons to revisit the choice. Implementation needs separate approval. |
| `manage-mvp-contract` | Agree on a lasting definition of MVP completion and check the evidence. | Trace runtime inputs and verify any phase-tracked backlog before recording achievement. Use the goal interview for a first milestone alone. |

### Repository preparation

| Skill | Purpose | Notes |
| --- | --- | --- |
| `prepare-agent-compatible-repository` | Keep project rules consistent across Codex and Claude Code. | Share rules in `AGENTS.md`. Check how each tool loads them before adding a Claude-specific file. |
| `write-repository-readme` | Help new users understand your project and get it running. | Write or revise the README, verify the setup commands and links, and check how the page renders on desktop and mobile. |

### Testing and verification

| Skill | Purpose | Notes |
| --- | --- | --- |
| `first-use-test` | Find where simulated first-time users get stuck on real interfaces. | Compare expectations with outcomes during retries and handoffs. Optional [offline replays](skills/first-use-test/references/replays.md) show one session or compare two revisions. |
| `verify-repository` | Check whether agents can work in a repository and what could block a commit or release. | Run the project’s checks and look for gaps in test coverage. Use the read-only audit script to spot setup problems. |

### Git and GitHub

| Skill | Purpose | Notes |
| --- | --- | --- |
| `github-publish-changes` | Verify what’s staged and push only the changes you mean to share. | The skill flags suspicious filenames across outgoing commits, even if a later commit deletes the file. Pull requests, releases, and history rewrites require separate approval. |
| `github-stacked-pull-requests` | Plan and recover dependent pull requests. | Identify native stacks and manual chains. Verify the child’s changes and get explicit permission before rewriting a remote branch. |
| `github-merge-pull-request` | Merge only the version of a pull request you reviewed. | Check approvals and CI, then stop if the latest commit changes. Queuing, bypassing checks, and deleting branches require separate approval. |
| `clean-git-branches` | See which local and remote branches are safe to delete, even after a squash merge. | Check for unmerged work and open pull requests. Remote deletion stops if someone pushes new work after your review. Verify deletions and confirm the default branch matches its remote. |

## Agent compatibility

Claude Code and Codex read the same `SKILL.md` instructions. Optional
`agents/openai.yaml` files add Codex interface metadata and can be ignored by
other Agent Skills-compatible hosts. A skill may still name a specific host
when it depends on that host's tools or conventions.

`write-repository-readme` keeps its workflow host-neutral and uses only the
shared Agent Skills `name` and `description` frontmatter. Invoke it as
`$write-repository-readme` in Codex or `/write-repository-readme` in Claude
Code. Its `agents/openai.yaml` file changes Codex presentation only.

`project-goal-interview` and `architecture-decision-interview` use the same
shared package shape. Invoke them with `$project-goal-interview` and
`$architecture-decision-interview` in Codex, or `/project-goal-interview` and
`/architecture-decision-interview` in Claude Code. Their workflows live entirely
in `SKILL.md`; optional `agents/openai.yaml` files change Codex presentation only.

Invoke `$github-stacked-pull-requests` or `$manage-mvp-contract` explicitly
in Codex. In Claude Code use `/github-stacked-pull-requests` or
`/manage-mvp-contract`. The [stack workflow](skills/github-stacked-pull-requests/SKILL.md)
coordinates separate publishing, merge and cleanup permissions. The
[MVP validator](skills/manage-mvp-contract/scripts/validate_contract.py)
checks a contract file. Verify product behavior, backlog status and owner
approval separately.

Invoke `$first-use-test` in Codex or `/first-use-test` in Claude Code. Keep the
[design](skills/first-use-test/references/design.md),
[session](skills/first-use-test/references/sessions.md), and
[workflow](skills/first-use-test/references/workflows.md) guides with the skill.
Independent sessions require permission and a host that can isolate participants.
A facilitator playing several roles counts as one walkthrough.

The standard report includes selected evidence. If the order of actions
matters, ask for an [offline session or comparison replay](skills/first-use-test/references/replays.md)
before recording.

> Test both versions of the editor with disposable drafts. Does a first-time
> writer see a warning before retrying a submission? Include an offline
> comparison replay.

The [replay generator](skills/first-use-test/scripts/replay.py) uses
Python 3.10+ and its bundled template to embed the evidence in a single
HTML file. Remove sensitive text and pixels before export. Keep the file private.

This repository keeps shared instructions in [AGENTS.md](AGENTS.md).
[Codex](https://developers.openai.com/codex/guides/agents-md/) reads it directly.
[Claude Code 2.1.277 and later](https://code.claude.com/docs/en/memory#agentsmd)
can do the same. By default, a project `CLAUDE.md`, `.claude/CLAUDE.md` or
`CLAUDE.local.md` in the working directory or an ancestor switches off direct
loading. If you need a project `CLAUDE.md` or support an older Claude client,
import `@AGENTS.md` from a root `CLAUDE.md`. On Claude Code 2.1.280 or later,
check for the `AGENTS.md` path in `/memory` in a fresh session.

## Install a skill

From the repository root, run the command for your host. Replace
`github-publish-changes` with any name in the [inventory](#skill-inventory).

```sh
# Codex
sh scripts/link-skill.sh codex github-publish-changes

# Claude Code
sh scripts/link-skill.sh claude github-publish-changes
```

The [link script](scripts/link-skill.sh) creates a symlink in
`~/.agents/skills/` for Codex or `~/.claude/skills/` for Claude Code.
Running it again for the same checkout leaves the link in place. If another
file, directory, or broken link occupies that name, the script stops.
Inspect the existing installation and preserve any unique work before
replacing it. Standalone copies in `~/.codex/skills/` can drift from this clone.

The link follows your checkout, including uncommitted changes. If a skill
is retired, check the link target before removing the obsolete link.

If you installed a skill by copying it, back up your local edits before
upgrading. Extract the source archive for your chosen [release](https://github.com/lilabrooks/lila-agent-skills/releases)
into a fresh directory. Move the old copy aside and copy the complete
`skills/<name>/` directory into its place. This keeps stale files and local
caches out of the installation and includes bundled resources such as the
`first-use-test` replay generator and HTML template.

`agent-browser-research-triage` requires the separate
[`agent-browser`](https://github.com/vercel-labs/agent-browser) CLI. The skill
checks for it and never installs or configures it automatically.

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

That gate scans each changed file as staged for probable credentials and
checks the staged diff for whitespace errors. See
[QUALITY.md](QUALITY.md) for supported Python versions, coverage policy, tool
exceptions, and the full verification design.

Development dependencies are declared in `pyproject.toml` and locked in
`uv.lock`. Each uv-backed Make target prepares its tools on demand. Installed
skill packages do not use the repository's Python environment.

## Maintenance rules

- Keep one skill per directory under `skills/`.
- Keep each directory name equal to the `name` in its `SKILL.md` frontmatter.
- Preserve supporting files and executable modes.
- Update this inventory, the [catalog](docs/index.html), and the matching
  [behavior fixture](tests/fixtures/behavior/) together. Check related
  handoffs and [live evals](evals/) when renaming or retiring a skill.
  Git history preserves retired packages.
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
