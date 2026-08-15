---
name: manage-mvp-contract
description: Create, retrofit, audit, validate, and close a repository-local MVP completion contract, and classify backlog items as MVP or post-MVP from that contract. Use when defining an MVP, checking whether a product can run end to end, preparing or auditing a phase-classified backlog, deciding whether a defect or maintenance item blocks MVP, migrating an existing pre-MVP repository, or recording MVP achievement.
---

# Manage MVP contract

Define one owner-confirmed, evidence-backed threshold for the first runnable product. Keep that
threshold separate from the long-term goal, work backlog, and implementation slices.

## Host compatibility

- Run this skill as `$manage-mvp-contract` in Codex or `/manage-mvp-contract` in Claude Code.
- Keep the shared workflow in this `SKILL.md` using common Agent Skills frontmatter.
- Treat `agents/openai.yaml` as optional Codex interface metadata. The core workflow does not
  depend on it.
- Use filesystem, search, shell, and conversation tools by capability. Follow the active host's
  permission, sandbox, network, and user-confirmation rules.
- Keep host-specific directives and tool-call syntax out of the shared workflow.

## Load the focused resources

- Use [the contract template](assets/mvp-contract.md) when creating a new contract or replacing an
  invalid draft.
- Read [the backlog phase policy](references/backlog-phase-policy.md) before classifying, moving, or
  auditing backlog items.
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

## Decide whether the workflow applies

Use an MVP contract for a new or existing product that has not yet proved its first supported,
end-to-end path. Do not invent an MVP for a mature maintenance-only repository, an infrastructure
component with another release authority, or a library whose governing contract is already
established.

For a mature product, record `achieved` only when exact historical proof is available. Use
`not-applicable` when a durable applicability decision will prevent repeated ceremony. Leave a
generic backlog's MVP phase feature disabled when the workflow does not apply. A later major
product phase gets a new delivery checkpoint; it does not rewrite MVP history.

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
ambiguous, contradicted, or unconfirmed. Fill every section from evidence and owner direction:

1. applicability and authority;
2. goal, audience, and problem;
3. observable MVP outcome;
4. primary interface and environment;
5. runtime input closure;
6. representative end-to-end path;
7. exact completion proof;
8. required quality and safety floor;
9. hard dependencies and owner decisions;
10. permitted substitutes or checked `none`;
11. explicit post-MVP boundary;
12. current proof and first gap;
13. achievement record.

Set Runtime input closure to `required` when configuration, environment variables, arguments,
generated data, secrets, or an external authority controls product behavior. Give each input a
stable ID and one complete producer-to-proof record. Use these canonical-source prefixes:
`repo:`, `generated:`, `environment:`, `interface:`, or `external:`. Keep secret values out of the
contract; record only their locator, owner, and handling rule.

Keep ordinary user and domain inputs in the primary-interface and end-to-end-path sections. Put an
interface value in Runtime input closure only when it selects operational configuration,
deployment scope, credentials, or an external authority.

Set the decision to `checked-none` only after inspecting the run path and recording a concrete
rationale. A non-draft contract requires every required runtime input to be `present`. Keep the
contract at `draft` when an input is missing, stale, fixture-only, or unproved through its loader
and consumer.

Preserve a version 1 contract for read-only validation. Upgrade it to version 2 before materially
changing its threshold, environment, completion proof, dependencies, or phase authority.
Never downgrade a version 2 contract.

Link governing sources instead of copying their contracts. Keep backlog IDs out of the contract;
the current planning trace maps contract criteria to evidence and work.

Run the structural validator from the repository root:

```text
python3 <skill-path>/scripts/validate_contract.py <contract-path> --root .
```

The validator checks structure, metadata, status-specific fields, runtime-input records, declared
repository sources, path containment, and unresolved placeholders. It accepts version 1 contracts
during migration; the bundled template creates version 2 contracts.
A draft can pass with placeholder warnings because it has no selection authority.
The validator cannot prove that a loader consumes a declared source, product behavior works,
evidence is fresh, or an owner supplied authority.

## Classify the backlog

Read the phase policy and inspect the full open cohort during initial migration. Mark an item
`mvp` only when the active contract depends on its behavior, hard dependency, proof, or required
quality floor. Mark useful work outside that threshold `post-mvp`.

Treat phase as contract membership, not priority. Preserve kind, state, dependencies, triggers,
decision owner, and evidence. A post-MVP incident or security defect can outrank an MVP feature
under a governing response policy.

Propose ambiguous classifications for owner confirmation. Moving an MVP item later requires owner
authority and a causal reason. Moving an item into MVP requires a checked contract link and
separate backlog-mutation authority. After the initial migration, reconsider only changed,
triggered, dependency-affected, or owner-directed items.

## Confirm status transitions

- Keep an agent-authored or incomplete contract at `draft`.
- Set `active` only after the owner confirms the exact contract and its durable decision locator.
- Return an edited active contract to `draft` whenever a material threshold, proof, environment,
  substitute, quality floor, or exclusion changes; reactivate only after owner confirmation.
- Set `achieved` only after fresh end-to-end proof satisfies the active contract and the owner
  authorizes the evidence-bound status change.
- Set `superseded` only with owner authority and a safe replacement locator.
- Set `not-applicable` only with owner authority and a concrete rationale.

Bind achievement proof to the source or candidate, build artifact when applicable, environment,
configuration, external dependencies, command or owner-gated check, fixtures, result, and evidence
locator. `achieved` records a historical claim about that identity. A later regression creates
post-MVP work and can invalidate claims about the current branch without erasing the record.

## Finish at the authorized boundary

Report applicability, contract path and status, source identity, structural validation, checked
evidence, first unproven prerequisite, proposed phase counts or classifications, unresolved owner
decisions, and files changed. End after the requested draft, audit, validation, classification, or
status update. Wait for separate authority before implementation, backlog application,
installation, publication, or another workflow phase.
