# Backlog phase policy

A draft supports proposals only. The owner may authorize a prerequisite independently of
phase selection. Apply phases only against a confirmed active contract. Phase records
whether that contract depends on an item. Preserve state, kind, hard dependencies, triggers,
severity evidence and any operational response policy.

## Decide from a causal link

Classify an item as `mvp` when current evidence establishes at least one link:

- the representative end-to-end path requires its behavior;
- an MVP behavior has a transitive hard dependency on it;
- the completion proof needs its build, run, deployment, configuration, onboarding, or evidence;
- the quality and safety floor requires it;
- it is the cheapest durable evidence needed to decide whether the chosen MVP path is viable;
- its defect prevents, falsifies, or invalidates one of the preceding requirements.

Classify an item as `post-mvp` when it remains useful work and removing it from the active
contract's path leaves the required behavior, proof, dependencies, and quality floor intact.

Do not classify from backlog order, age, estimated effort, severity alone, reviewer preference, or
the convenience of current files. Record `ambiguous` in a draft classification map when evidence
does not settle the product boundary; ask the owner before producing an authoritative target.

## Check dependencies and relations

- Every transitive hard predecessor of an MVP item is also MVP unless current evidence proves the
  relation is not actually hard. Propose a correction and obtain authority before editing.
- A `part-of` relation does not automatically share phase. Check whether each part is required by
  the active completion proof.
- A `triggered-at` relation changes when an item is reconsidered. It does not make the item an MVP
  dependency.
- An owner or external wait does not change phase. It changes executability.
- A proposed missing prerequisite receives a stable backlog ID only through the repository's
  authorized backlog workflow.

## Keep kind and urgency independent

| Kind | MVP examples | Post-MVP examples |
| --- | --- | --- |
| Feature | Required primary-interface behavior or supported error path | Alternative interface, optional export, or enhancement outside the contract |
| Defect | Breaks the representative path, completion proof, or quality floor | Lower-impact defect outside the supported MVP behavior |
| Maintenance | Required packaging, deployment, migration, or runbook work | Cleanup, routine upgrade, or optimization safe after the checkpoint |
| Evidence | Feasibility proof or end-to-end verification needed for the claim | Comparative research or optional measurement for later work |

A post-MVP incident, security defect, or legal obligation can outrank MVP work when a governing
response policy says so. State that override and its effect on MVP progress. Do not relabel the item
solely to express urgency.

## Control movement

- Admit every new durable item with one phase when the feature is enabled.
- Move `mvp` to `post-mvp` only with owner authority and a recorded causal reason. The reason can
  be an approved contract change or evidence that the item never controlled the contract.
- Move `post-mvp` to `mvp` only with a checked contract link and separately authorized backlog
  mutation. Propose this immediately when new evidence exposes a blocking dependency or defect.
- Reclassifying one item requires rechecking its transitive hard predecessors and dependents.
- Preserve every unaffected item by authority identity. Do not reopen the full taxonomy on every
  ledger.

## Migrate an existing backlog

1. Record the exact contract revision, backlog revision, membership and content used for the proposal.
2. Inspect the full open cohort once. Produce a stable-ID-to-phase map plus an ambiguity list.
3. Trace all MVP hard dependencies and repair inconsistent proposals.
4. Resolve ambiguities with the owner. Stop at the proposal until the contract is active.
5. Recheck both revisions and update affected proposals before building the migration target.
   Leave the backlog unchanged during a read-only audit.
6. Apply the target only with separate authority through the repository's backlog workflow.
7. Verify counts, semantic content, and `unclassified: 0` before using phase for ledger selection.

An active frozen implementation ledger keeps its existing boundary. Complete migration separately
and enforce it for the next substantive ledger.

## Time maintenance with its cause

- Put facts established before a new build slice, including an owner-approved planning split or
  initial migration, in separately authorized pre-implementation administration.
- Put closes, advances, splits, phase changes, and evidence updates caused by an accepted merge in
  that merge's closure.
- If merge closure missed an effect, preserve one exact canonical target and recover it as carry-in
  administration before the next ledger freezes. Keep it outside the new build slice.

## Report the cohort

Report totals by phase and kind:

```text
mvp: feature, defect, maintenance, evidence, total
post-mvp: feature, defect, maintenance, evidence, total
unclassified: total
```

## Check closure before achievement

For both new completion and historical recognition, determine whether phase tracking is
enabled. If disabled, record that fact and skip the phase check. If unknown, stop.

When enabled, read the authoritative open items again immediately before changing status.
Verify the source revision and completeness, including all pages. Reconcile totals against
the open items. Require zero open MVP items and `unclassified: 0`. Open post-MVP work
alone does not block achievement. If the source is unavailable, has changed since review,
or conflicts with the completion claim, report the gap and stop until reconciled.

Report unresolved items outside the contract. Closing or reclassifying one requires separate
backlog authority. After an authorized repair, repeat the readback before recording achievement.

After achievement, preserve the evidence-bound historical record. New work is post-MVP. A later
regression can invalidate a current-working claim and require urgent repair without rewriting the
historical achievement identity.
