---
name: repograph
description: Route code-graph questions between repoq (committed governance artifact, drift gate, doc/config reference edges) and CodeGraph (live multi-language exploration, MCP, cross-file resolution). Use when both tools are wired, when asked about code structure or governance, before committing, or when reviewing PRs.
---

# repograph

Route every graph question to exactly one tool. repoq owns the committed
artifact and drift gate. CodeGraph owns live exploration and multi-language
coverage. Pick one lane per question.

## Routing table

| Question type | Tool | How |
|---|---|---|
| "Does the artifact match the code?" | repoq | `repoq check` |
| "What symbols changed in this commit?" | repoq | `git diff -- repo-graph/nodes.csv` |
| "Where is this symbol defined?" | repoq | `repoq defines <name>` |
| "What does this file import?" | repoq | `repoq imports <file>` |
| "What's the transitive dependency tree?" | repoq | `repoq deps <file>` |
| "Who calls this symbol?" | repoq | `repoq callers <name>` (cross-file and static `mod.Class.method` chains; use qualified names for methods) |
| "What configs/docs reference this module?" | repoq | `repoq references <file>` or read `repo-graph/edges.csv` |
| "Who owns this file/symbol?" | repoq | `repoq governs <file>` (returns the service that governs it) |
| "Which services satisfy a policy?" | repoq | `repoq amends <policy>` (returns the service that amends it) |
| "Show me every structurally-similar pattern" | repoq | `repoq live "<pattern>"` (ast-grep, same file set as `build`) |
| "How does the auth flow work?" | CodeGraph | MCP `codegraph_explore` |
| "Instance chains, dynamic dispatch, multi-language" | CodeGraph | MCP `codegraph_callers` |
| "What's the blast radius of this change?" | CodeGraph | MCP `codegraph_impact` |
| "What tests are affected by this diff?" | CodeGraph | `codegraph affected --stdin` |
| "What Terraform/JS/Go/Rust symbols exist?" | CodeGraph | `codegraph query` (repoq does not cover these languages) |
| "What framework routes bind to this handler?" | CodeGraph | `codegraph_explore` (repoq does not extract routes) |

## Commit workflow

1. After modifying files in repoq's scope (Python sources plus
   Markdown/YAML/JSON documents that produce reference edges): run
   `repoq build`, then `repoq check`. Only commit after `repoq check`
   passes. If it fails, inspect `git diff -- repo-graph/` to verify the
   artifact change is intentional. After modifying the `governance` block in
   `repoq.yaml` (adding a policy or changing the team label), run `repoq
   build`, then `repoq check` — the implicit service and its edges change.
2. After modifying files that CodeGraph indexes but repoq doesn't cover
   (HCL, JS/TS, Go, Rust, etc.): run `codegraph status`. If `Pending sync`
   names changed files, run `codegraph sync` or wait for the next auto-sync.

## Routing principles

Three rules.

- **Python call structure goes to repoq.** repoq resolves callers, import
  trees, and static chains (`mod.Class.method`) within its Python scope. It
  answers from the committed artifact — deterministic, diffable, CI-gated.

- **Everything else goes to CodeGraph.** Multi-language symbols, dynamic
  dispatch, instance chains, framework routes, and live source-code
  exploration. If the question is not answered by the routing table's repoq
  rows, it is a CodeGraph question.

- **Governance and doc/config questions go to repoq.** Proving the graph is
  current, seeing what symbols moved, checking which configs reference a
  module, auditing policy relationships. If a question could be answered by
  either tool and the answer does not need the committed artifact, use
  CodeGraph.

## Missing tools

- Without CodeGraph: use repoq for Python structure and grep/Read/glob for
  everything else. repoq's artifact works standalone.
- Without repoq: use CodeGraph for live queries. The drift gate and
  doc/config reference edges are absent. Report this gap when the session
  ends.
