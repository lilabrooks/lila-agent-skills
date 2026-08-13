---
name: github-stacked-pull-requests
description: Plan, create, restack, and land a chain of dependent GitHub pull requests where each branch targets the previous one. Use when asked to split work into stacked or dependent pull requests, choose between stacking and independent branches, base a pull request on another pull request's branch, restack children after a parent is amended or rebased, recover a stack after a parent merges or squash-merges, retarget bases down a chain, or audit whether an existing set of branches forms a consistent stack. Preserve every branch that cannot be proved safe to rewrite, and require distinct authority for force-pushes, merges, and cleanup.
---

# GitHub stacked pull requests

Keep a chain of dependent pull requests internally consistent: each branch built on the previous
one, each pull request targeting its parent's branch, and every history rewrite bound to an exact
observed SHA.

## Boundaries

- A question about whether to stack authorizes inspection and a recommendation only.
- A request to create a stack authorizes branch creation and pull-request creation for the named
  slices, against the bases this skill computes.
- A request to restack authorizes rebasing and force-pushing only the descendant branches that the
  user named or that inspection proves are descendants of the changed parent.
- Do not merge any pull request in the stack. Hand each merge to `$github-merge-pull-request`, one
  pull request at a time, with its own authority.
- Do not delete branches. Hand cleanup to `$clean-git-branches` after the relevant merge is verified.
- Do not commit or push ordinary work through this skill. Hand that to `$github-publish-changes`.
  This skill owns the branch topology and the pull-request bases: it decides which branches must be
  rewritten and onto what. Hand each resulting force-push back to `$github-publish-changes` as a
  push-only request with explicit rewritten-history authorization, so the repository's push
  preflight still runs.
- Never rewrite a branch that carries commits you did not observe, that is checked out in another
  worktree, or whose remote tip differs from the tip your lease expects.
- Defer to an active ledger, frozen boundary, or open review. Do not restack a branch whose content
  a review receipt or candidate manifest is verifying: the force-push changes the reviewed artifact
  and stales the baseline, manifest, and digest that workflow checks. Report the collision and let
  the governing workflow choose. A successor branched from the original merge baseline is the usual
  answer there, not a stack.
- Read a named repair parent, immutable candidate, or content ancestor as history, not as a base
  branch. Those name the commit a successor's content descends from; targeting a pull request at one
  because it is called a parent is how an unintended stack gets built.

Use `gh` for pull-request metadata and writes. Keep `gh` authentication and Git transport
authentication as separate facts, and never print credentials or credential-bearing URLs.

## 1. Decide whether the work should stack

Stacking buys reviewable increments and costs a rebase obligation on every parent change. Establish
that the trade is worth taking before creating anything.

Recommend a stack when the slices have a real dependency order, each slice is independently
reviewable, and the parent is expected to merge before the child is finished. Recommend independent
branches off the default branch when the slices only share a theme, when they touch disjoint files,
or when they can merge in any order. Independent branches are the default; ask for explicit intent
before building a stack the user did not request.

State the recommendation with its cost in plain language:

```text
Recommendation: <stack of N | N independent branches>
Dependency evidence: <what forces the order, or what shows the slices are independent>
Restack cost: <how many branches must be rewritten when slice 1 changes>
Confirmation: Shall I create <the named branches> with these bases?
```

Cap the depth. Beyond roughly three or four levels the restack cost compounds faster than the review
benefit; say so and propose a shallower split rather than building the deeper stack silently.

## 2. Plan the stack before touching any branch

1. Read repository guidance, contribution rules, and branch-protection or ruleset policy. Confirm
   the repository permits pull requests between non-default branches.
2. Identify the remote by name rather than assuming `origin`, and discover its default branch from
   repository metadata or `refs/remotes/<remote>/HEAD` rather than assuming `main`. Record the
   default branch's full remote tip SHA.
3. Name each slice and assign an order. Use a naming scheme that makes position visible, and keep
   one scheme across the stack.
4. Compute the base for each slice: the default branch for the first, the previous slice's branch
   for every other.
5. Record the plan as an explicit table of branch, base, and slice description, and show it before
   creating anything. This table is the contract the rest of the workflow verifies against.

Ask when the slice boundaries, the order, or the intended base of an existing branch is unclear.
Never infer a stack from branch names alone; names that sort in order do not prove a parent
relationship.

## 2a. Audit an existing set of branches

When the user points at branches that already exist, prove the topology rather than trusting the
plan they describe.

For each candidate child and its claimed parent, confirm the parent's tip is an ancestor of the
child:

```text
git merge-base --is-ancestor <parent-branch> <child-branch>
```

Report each pull request's actual base with `gh pr view <number> --json baseRefName,headRefName,headRefOid`
and compare it against the claimed parent. A pull request whose base is the default branch while its
commits sit on top of a sibling is the common broken case: its diff will show the parent's changes as
its own. Report that mismatch and its consequence for review before proposing any repair.

## 3. Create the stack

Create each branch from its computed base, not from the default branch. This is the step where a
stack is most often built wrong.

```text
git fetch <remote>
git switch --create <slice-branch> <base-branch>
```

Hand the implementation and its commits to `$github-publish-changes`. Return here when the branch is
pushed.

Open each pull request against its computed base:

```text
gh pr create --repo <owner/repository> --base <base-branch> --head <slice-branch> --title <title> --body <body>
```

Pass `--base` explicitly on every pull request in the stack, including the first. The default base is
the repository's default branch, so omitting the flag silently produces an unstacked pull request
that still looks correct in the branch list.

Give each pull request a body that states its own scope, names its parent pull request, and lists the
full stack in order with the current position marked. A reviewer reaching one pull request in the
chain should be able to see where it sits without opening the others. Update the stack listing in
every open pull request when the stack gains or loses a slice.

Verify after creation rather than trusting the command's exit status. For each pull request, confirm
the base recorded by GitHub equals the computed base.

## 4. Restack after a parent changes

When a parent branch is amended, rebased, or force-pushed, its descendants still carry the parent's
old commits. `git rebase <parent>` drops a child-side commit only when its patch identity still
matches one already on the parent. A message-only amendment therefore appears to work, while any
change to the parent's content replays the stale commits against their rewritten equivalents and
produces an add/add conflict on files the child never touched.
Do not conclude from one clean run that the plain form is safe.

Use the three-argument form, which moves only the commits the child actually owns:

```text
git rebase --onto <parent-new-tip-sha> <parent-old-tip-sha> <child-branch>
```

Record both SHAs before the parent is rewritten. When the old tip was not recorded, recover it from
the child's reflog or from `git merge-base <child-branch> <parent-branch>` against the pre-rewrite
parent, and say which one you used. Do not guess.

Restack in order, parent to child, so each child rebases onto an already-corrected parent.

Bind every force-push to the exact SHA you expect the remote to hold, and pass that lease through
the publishing workflow rather than pushing from here:

```text
--force-with-lease=refs/heads/<child-branch>:<observed-remote-sha>
```

Record the observed remote SHA before the rewrite and pass that value. A bare `--force-with-lease`
checks the local remote-tracking ref, which a preceding `git fetch` will have already advanced, so
it passes while destroying commits that arrived after your last inspection.
Never substitute `--force`. Perform the push directly with this same qualified lease only when no
publishing workflow is available, and report that the repository's push preflight did not run.

Stop and report when a lease is refused. A refused lease means the remote branch moved; reinspect
before deciding, and do not retry with a weaker guard.

## 5. Land the stack

Merge from the bottom. Each merge is a separate authorization handed to `$github-merge-pull-request`
with its own head-SHA guard; this skill neither performs nor batches them.

Retarget the child **before** the parent merges, not after. A repository that deletes head branches
on merge deletes the parent branch the moment the parent lands, and GitHub closes every open pull
request whose base was that branch. The child is then a closed pull request with its review history
stranded, recoverable only by reopening it or raising a new one. Do not rely on automatic
retargeting to win that race: move the child's base to the parent's base while the parent is still
open, confirm the new base, and only then authorize the parent's merge.

Read the base back rather than trusting any of this:

```text
gh pr view <child-number> --repo <owner/repository> --json baseRefName,mergeStateStatus
```

Retarget explicitly when GitHub has not:

```text
gh pr edit <child-number> --repo <owner/repository> --base <parent-base-branch>
```

Retargeting changes only the comparison base. It does not move the child's commits, so the child
still needs a restack whenever the parent's commits reached the base in a different shape than the
child carries.

Squash and rebase merges change that shape. A squash merge replaces the parent's commits with one
new commit, and a rebase merge replaces them with new SHAs. Patch identity hides the consequence
while the parent carried a single commit, because the squashed commit still matches it and a plain
rebase quietly drops the duplicate. The same plain rebase conflicts as soon as the parent carried
more than one commit, because no single patch matches the combined one. Use the `--onto` form for
both cases rather than deciding per merge, with the parent's pre-merge tip as the old base:

```text
git fetch <remote>
git rebase --onto <remote>/<base-branch> <parent-pre-merge-tip-sha> <child-branch>
```

A merge commit preserves the parent's SHAs, so a child whose commits are unchanged may need only the
retarget. Confirm with `gh pr diff <child-number>` that the child's diff contains its own changes and
nothing from the merged parent before treating the retarget as sufficient.

Do not request cleanup of a parent branch while any child pull request still targets it.
`$clean-git-branches` protects a branch that is the head of an open pull request; a stack parent is
the base of one, and that check does not cover it. Retarget every child, confirm the new bases, and
only then hand the parent branch and its recorded tip SHA to cleanup.

Squashing a parent is the merge method most likely to strand its children, so surface the stack when
`$github-merge-pull-request` weighs methods: its squash rubric already requires confirming that no
dependent pull request relies on the commit identities being collapsed.

Report a stack as landed only when every pull request reports merged. A partially landed stack is a
partial result; name which slices merged and which remain open, with their current bases.

## 6. Verify and report

Query GitHub after each write.

- After creation, record each pull request's number, URL, head branch, head SHA, and base branch, and
  confirm the bases form the planned chain.
- After a restack, record each rewritten branch's new tip and confirm the remote tip matches it.
  Confirm each pull request still reports the intended base; a force-push does not change a base.
- After a merge, record which pull requests remain open and what their bases became.
- Report any branch left untouched because its safety could not be proved, and why.

## Safety rules

- Bind every force-push to a branch-qualified lease carrying an observed SHA.
- Never force-push a branch whose pull request has review activity you have not surfaced to the
  user; a restack invalidates line-anchored review comments.
- Never rewrite a branch outside the stack, a default or protected branch, or a fork you do not
  control.
- Never merge, close, reopen, approve, or delete a pull request as part of a restack.
- Never change repository settings, rulesets, or branch protection to permit a base or a push.
- Preserve unrelated branches, worktrees, the index, untracked files, remotes, Git configuration,
  and credentials.
