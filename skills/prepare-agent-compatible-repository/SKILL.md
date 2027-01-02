---
name: prepare-agent-compatible-repository
description: Audit, create, and reconcile repository instructions and agent-facing configuration so a project works consistently with Codex and Claude Code. Use when asked to add or review AGENTS.md, AGENTS.override.md, CLAUDE.md, CLAUDE.local.md, .claude rules or settings, .codex project configuration, shared Agent Skills packages, nested instruction scope, setup and verification commands, or cross-agent repository readiness. Keep shared rules in one place, preserve intentional host differences, and distinguish behavioral guidance from enforced controls.
---

# Prepare an agent-compatible repository

Keep shared guidance in one file. Check how Codex and Claude Code load it in the directories
where people work. Preserve intentional differences between hosts.

## Boundaries

- Treat an audit or compatibility question as read-only. Report findings without editing files.
- Treat an explicit setup, repair, or reconciliation request as authority to change only the
  repository instruction and agent-configuration files within the requested scope.
- Preserve unrelated work, local preferences, personal memory, credentials, generated state,
  global configuration, and files outside the repository.
- Inspect existing instruction files before editing. Ask for direction when conflicting rules
  require a product, policy, or workflow choice that repository evidence cannot resolve.
- Do not install either agent, sign in, change global settings, enable network access, or add an
  external integration unless the user requests that separate action.
- Consult current official Codex and Claude Code documentation before encoding host-specific
  loading, settings, hook, permission, or skill behavior when documentation access is available.
  Mark an unverified host assumption instead of presenting it as current fact.

## 1. Establish the repository baseline

1. Locate the repository root and capture the branch and worktree state.
2. Read every instruction file that applies to the current scope before acting, including root and
   nested `AGENTS.md`, `AGENTS.override.md`, `CLAUDE.md`, and `CLAUDE.local.md` files.
3. Inspect `.claude/rules/`, `.claude/settings.json`, `.claude/settings.local.json`, project
   `.codex/config.toml`, repository skills, hooks, MCP configuration, CI workflows, contribution
   guides, task runners, manifests, and lockfiles when present.
4. Discover imports, symlinks, nested scopes, ignored local files, and instruction files that are
   accidentally untracked or excluded.
5. Identify the repository's actual setup, lint, format, typecheck, test, build, and handoff commands
   from executable configuration and CI. Record contradictions with prose documentation.
6. Classify each rule as shared repository guidance, Codex-specific behavior, Claude-specific
   behavior, personal local preference, or mechanically enforced policy.

Do not infer that a missing file is defective before checking whether the repository intentionally
supports only one host or stores equivalent guidance elsewhere.

## 2. Use one shared instruction source

Keep `AGENTS.md` as the shared repository instruction source. Prefer direct loading.
A missing `CLAUDE.md` alone is not a defect. Check the supported versions, launch directory,
settings, enabled plugins and invocation flags for each intended session, including automation.

- [Codex](https://developers.openai.com/codex/guides/agents-md/) checks directories from
  the project root to the launch directory. A nonempty `AGENTS.override.md` takes precedence
  over `AGENTS.md` in that directory. Check overrides for shared rules they may hide.
- [Claude Code](https://code.claude.com/docs/en/memory#agentsmd) supports native `AGENTS.md`
  discovery from v2.1.277. Check the launch directory and its ancestors for project
  `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` files.
  These files disable direct discovery under the default setting.
  User-level `~/.claude/CLAUDE.md` and `.claude/rules/` alone do not.
- Check nested scopes separately. For example, start Codex in `services/payments` to test
  that directory's rules. In native mode Claude can also load nested `AGENTS.md` when it
  reads a file there. Check for Claude files in that directory before assuming it does.

Choose the smallest change supported by the evidence.

- If both hosts load the shared rules directly, keep `AGENTS.md` alone for shared guidance.
  Preserve Claude-specific instructions and personal files. Before removing an import-only
  file, confirm cleanup is authorized and supported sessions can load the shared rules
  without it. Check that no other file imports it.
- If a supported session reads only Claude files, use a relative `@AGENTS.md` import in
  the same directory's `CLAUDE.md` for each affected scope. For example, an older client
  may need this fallback. If a project Claude file already exists, add the import there
  using the correct relative path, such as `@../AGENTS.md` in `.claude/CLAUDE.md`.
  Preserve existing Claude-specific guidance and reject missing targets or import cycles.
  Do not copy shared instructions into both files.
- If project instructions are excluded, report the loading gap. Adding an import cannot
  fix a session that ignores both files. Leave settings unchanged. When discovery is
  uncertain, report what remains unverified before recommending a file change.

## 3. Write useful shared guidance

Include only information an agent cannot safely or quickly infer from the repository. Prefer exact
commands and paths over general advice.

Cover the applicable parts of this checklist:

- repository purpose, important directories, and architectural boundaries;
- supported runtimes, package manager, dependency setup, and lockfile policy;
- authoritative focused and full verification commands;
- formatting, linting, typing, testing, build, and generated-file expectations;
- allowed scope inference, user-owned changes, secrets, network, and destructive-action rules;
- branch, commit, push, pull-request, release, and deployment authority boundaries;
- platform constraints, unavailable services, and known environment quirks;
- nested instruction locations and when they apply.

Keep instructions concise, concrete, current, and internally consistent. Remove discovered facts
that merely restate obvious source code. Move lengthy task procedures into skills or repository
documentation, then link them from the instruction file when agents need them.

## 4. Preserve host-specific controls

Keep host adapters explicit:

- Store Codex project settings and hooks in their documented Codex surfaces.
- Store Claude Code settings, permissions, hooks, subagents, and path-scoped rules in their
  documented Claude surfaces.
- Keep the core `SKILL.md` of a shared Agent Skills package useful without optional host metadata.
- Preserve host-specific metadata in optional adapter files rather than embedding it into the
  shared workflow unless the workflow truly depends on that host.
- Record a compatibility gap when one host has no equivalent feature. Do not fabricate a mapping.

Instructions guide agent behavior; they are not an enforcement guarantee. Use repository tests,
CI, hooks, sandbox or permission settings, and branch policy for controls that must execute or block
an action. Do not turn instructions into enforcement claims.

## 5. Audit compatibility

Check and report:

1. **Discovery:** each host can discover its root and nested instruction files in the intended
   working directories.
2. **Shared content:** each host receives the applicable rules directly or through a verified
   import, with no stale duplicated rules.
3. **Scope:** nested rules reach the same files, and host-specific overrides do not silently change
   shared policy.
4. **Commands:** documented setup and verification commands exist, are non-interactive where
   automation requires it, and agree with CI and lockfiles.
5. **References:** imported files, paths, scripts, skills, hooks, and configuration references
   resolve inside the intended scope.
6. **Controls:** permissions, hooks, sandbox rules, and CI are described according to what they
   actually enforce.
7. **Hygiene:** local instruction files, caches, credentials, and agent state are ignored when they
   should remain personal; shared guidance and configuration remain trackable.
8. **Portability:** platform-specific commands, symlinks, shells, and required network phases are
   disclosed and have a supported path for each target environment.

Classify each result as compatible, blocking gap, warning, intentional host difference, or
unverified current-host behavior. A static file audit cannot prove that a future model will follow
every instruction.

## 6. Reconcile safely

1. Make the smallest edits that establish the shared-source pattern and preserve existing meaning.
2. Keep repository-wide rules in the root `AGENTS.md`. Keep host-only content in the
   appropriate host file without widening its scope. If a new `CLAUDE.md` would prevent
   direct discovery, import the shared instructions it would hide.
3. Recheck affected scopes after adding or removing a Claude file. A change at the root can
   change which nested files Claude reads.
4. Preserve comments, local conventions, and valid settings. Do not replace an entire instruction
   file merely to normalize formatting.
5. Leave hooks, permission rules, CI, dependency files, and global configuration unchanged unless
   the user included them in the repair request.
6. Reinspect the complete diff and verify that no shared rule was lost or weakened.

## 7. Validate and report

Validate relative imports, symlink targets, nested scope, configuration syntax, referenced commands,
and ignore behavior. Run the repository's documented checks when the request includes repair or
readiness verification. Request authorization before checks that need network access, credentials,
external writes, or destructive cleanup.

Verify discovery in a fresh session for each supported launch mode when authorized.
Check a distinctive repository rule at the root and in an affected subdirectory. In interactive
Claude Code v2.1.280 or later, look for the `AGENTS.md` path in `/memory`. Earlier versions
can omit directly loaded files from that list. A prompt containing the rule cannot prove
automatic loading. When a check would require unavailable tools, configuration changes or
unapproved external resources, report static verification only.

Report the files inspected and changed, the shared-source arrangement, host-specific differences,
commands verified, remaining gaps, documentation freshness, and final worktree state. Hand a final
repository-readiness request to `$verify-repository` when available; keep staging, commits, pushes,
and pull requests in their publication workflow.
