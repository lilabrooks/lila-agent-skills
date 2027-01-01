---
name: manage-mvp-contract
description: Manage a durable, owner-approved definition of MVP completion. Use when asked to create, audit, validate, activate or close an MVP contract, or to classify backlog items against it. For a project goal or a first milestone alone, use the goal interview.
---

# Manage MVP contract

Define one owner-confirmed, evidence-backed threshold for the first runnable product. Keep that
threshold separate from the long-term goal, work backlog, and implementation slices.

## Decide whether the workflow applies

Run this skill as `$manage-mvp-contract` in Codex or `/manage-mvp-contract` in Claude Code.
Follow host permissions. Codex metadata is optional. Keep shared instructions usable across hosts.

Use this skill when the owner requests a durable threshold or the repository already uses one.
For ordinary scoping, use `project-goal-interview` when available. Leave phase tracking disabled
when the repository has another release authority or needs only a milestone.

For mature products, check historical evidence before proposing anything new. A later major
phase gets its own checkpoint. When MVP does not apply, report the reason and stop unless
the owner requests a lasting decision. For a `not-applicable` record, obtain owner approval
of the rationale, set the applicability decision to `not-applicable` and explain irrelevant
sections briefly. Retain the template's runtime input decision. Never invent proof.

## Load the focused resources

- Use [the contract template](assets/mvp-contract.md) when creating a new contract or replacing an
  invalid draft.
- Read [the backlog phase policy](references/backlog-phase-policy.md) before classifying, moving or
  auditing backlog items and before any achievement decision.
- Run `scripts/validate_contract.py` after creating or changing a contract and before treating a
  non-draft status as authoritative.

## Preserve authority boundaries

- Read every applicable repository instruction before inspecting or editing project files.
- Treat an audit, recommendation, interview, or classification request as read-only. Return drafts
  and proposed classifications unless the user also authorized repository or backlog changes.
- Edit a contract only when the user asked for that file change. Preserve owner-written decisions
  and unrelated work.
- Let the goal define the longer-term destination, the MVP contract define the first runnable
  threshold, the backlog define remaining obligations, and a ledger or implementation plan define
  one work slice. Never copy the backlog item list into the contract.
- Reserve product-threshold changes, activation, MVP-to-post-MVP moves, supersession, and
  achievement for the owner. A separately authorized backlog mutation may still be required after
  the owner confirms a classification.
- Keep implementation, dependency changes, global agent configuration, installation, publishing,
  and remote backlog mutation outside this skill unless the user separately authorizes them.

## Prepare from repository evidence

1. Capture worktree state and locate the goal, product brief, specifications, roadmap, backlog
   authority, run instructions, tests, deployment configuration, and prior completion evidence.
2. Inspect the implemented primary interface and supported environment before asking the owner to
   restate facts already present in the repository.
3. Inventory every behavior-controlling runtime input. Trace its producer or authority, canonical
   source, schema or field contract, lifecycle, loader, consumer, environment, secret handling,
   and acceptance proof.
4. Treat examples, fixtures, and sample configuration as evidence only until the repository
   explicitly designates and loads them as the canonical runtime source.
5. Trace one representative interaction from input through every handoff and consumer to the
   observable result and its verification.
6. Separate checked facts, owner choices, and unresolved questions. State evidence limits.
7. Locate the contract from repository instructions or backlog authority. Use `docs/MVP.md` only
   when no repository convention names another safe repository-relative Markdown path.

## Draft or retrofit the contract

Start from the bundled template and keep `status: draft` while any controlling value is missing,
ambiguous, contradicted, or unconfirmed. Fill the sections in order. Identify the first gap
between the current evidence and the required result, including quality and safety conditions.

Set Runtime input closure to `required` when configuration, environment variables, arguments,
generated data, secrets, or an external authority controls product behavior. Give each input a
stable ID and one complete producer-to-proof record. Prefix its canonical source with
`repo:`, `generated:`, `environment:`, `interface:`, or `external:`. Keep secret values out of the
contract. Record only their locator, owner, and handling rule.

Keep ordinary user and domain inputs in the primary-interface and end-to-end-path sections. Put an
interface value in Runtime input closure only when it selects operational configuration,
deployment scope, credentials, or an external authority.

Set the decision to `checked-none` only after inspecting the run path and recording a concrete
rationale. A non-draft contract requires every required runtime input to be `present`. Keep the
contract at `draft` when an input is missing, stale, fixture-only, or unproved through its loader
and consumer.

A draft can identify prerequisites without authorizing work. Propose the smallest missing
step and its acceptance check. The owner can separately authorize that work through the
usual implementation workflow. Keep phase selection disabled for the draft. For example,
if a service reads only a test fixture, propose wiring the reviewed deployment source to its
loader. Once the source, loader, consumer and result are verified, present the updated
contract for owner confirmation before activation.

Preserve a version 1 contract for read-only validation. Upgrade it to version 2 before materially
changing its threshold, environment, completion proof, dependencies, or phase authority.
Never downgrade a version 2 contract.

Link governing sources instead of copying their contracts. Keep backlog IDs out of the contract.
Map contract criteria to evidence and work in the current plan.

Run the structural validator from the repository root:

```text
python3 <skill-path>/scripts/validate_contract.py <contract-path> --root .
```

The validator checks structure, metadata, status-specific fields, runtime-input records, declared
repository sources, path containment, and unresolved placeholders. It accepts version 1 contracts
during migration. The bundled template creates version 2 contracts.
A draft can pass with placeholder warnings because it has no selection authority.
The validator cannot prove that a loader consumes a declared source, product behavior works,
evidence is fresh, or an owner supplied authority. It checks one snapshot. Verify transitions
and backlog state separately.

## Classify the backlog

Read the phase policy and inspect the full open cohort during initial migration. Mark an item
`mvp` only when the active contract depends on its behavior, hard dependency, proof, or required
quality floor. Mark useful work outside that threshold `post-mvp`.

Phase records contract membership. Rank urgency separately. Preserve kind, state, dependencies,
triggers, decision owner and evidence. A post-MVP incident or security defect can outrank an MVP
feature under a governing response policy.

Propose ambiguous classifications for owner confirmation. Moving an MVP item later requires owner
authority and a causal reason. Moving an item into MVP requires a checked contract link and
separate backlog-mutation authority. After the initial migration, reconsider only changed,
triggered, dependency-affected, or owner-directed items.

## Confirm status transitions

- Set `active` only after the owner confirms the exact contract and its durable decision locator.
- Return an edited active contract to `draft` whenever a material threshold, proof, environment,
  substitute, quality floor, or exclusion changes. Obtain owner confirmation before reactivation.
- Set `superseded` only with owner authority and a safe locator for a different replacement.

## Verify achievement

Choose the route that matches the claim.

- **New completion.** Require fresh end-to-end proof against the exact active contract,
  including the quality and safety floor.
- **Historical recognition.** For a mature product, verify the original threshold and
  contemporaneous proof for the exact shipped version. If either is missing, report the gap.
  A passing run today cannot supply historical proof. Historical evidence certifies only
  that release. Assess the current checkout separately.

For either route, bind the evidence locator and result to the source or candidate, build
artifact when applicable, environment, configuration, external dependencies, proof command
or owner-gated check, and fixtures. Require owner authorization for that exact achievement.

Immediately before recording `achieved`, check whether backlog phase tracking is enabled.
If enabled, reread the authoritative backlog and verify its revision and open item counts.
Stop on any open MVP item, unclassified item, or missing or stale evidence. If tracking
status is unknown, stop and ask. Report the blocker and leave the contract unchanged.
Achievement approval never authorizes backlog edits. When tracking is disabled, report
that fact and leave tracking disabled.

Only then record `achieved` if the file edit is authorized. Validate the saved contract
and verify its evidence identity. A later regression can invalidate current behavior
without erasing historical achievement.

## Finish at the authorized boundary

Report applicability, contract path and status, source identity, structural validation, checked
evidence, first unproven prerequisite, proposed phase counts or classifications, unresolved owner
decisions, and files changed. End after the requested draft, audit, validation, classification, or
status update. Wait for separate authority before implementation, backlog application,
installation, publication, or another workflow phase.
