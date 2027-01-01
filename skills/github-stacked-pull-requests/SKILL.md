---
name: github-stacked-pull-requests
description: Plan or audit dependent GitHub pull requests, distinguish native stacks from manual chains, and recover children after a parent changes or merges. Use when choosing between stacked and independent branches, creating a chain, checking PR bases, restacking a named child, or coordinating bottom-up merges. Require explicit scope for each remote rewrite, merge, and cleanup.
---

# GitHub stacked pull requests

Keep each review focused on its own changes. Coordinate the branches and pull request bases,
then verify what GitHub and Git actually did before moving to the next slice.

## Authority

- Treat questions, plans and audits as read-only. A request to create a stack covers branch and
  PR creation for the named slices. Hand separately authorized commits and pushes to
  `$github-publish-changes`.
- A restack request covers local rebases of the specified children only. Report inferred
  descendants without changing them. Require explicit force-push approval for each named
  remote branch. Honor existing approval within its scope. A request to fix a stack alone
  grants no permission to rewrite a remote, edit PRs, merge, or delete branches.
- Do not merge any pull request in the stack. Hand each authorized merge to
  `$github-merge-pull-request`. Do not delete branches. Hand authorized cleanup to
  `$clean-git-branches`. If a required workflow is unavailable, report the proposed handoff
  and stop before its write.
- Protect frozen review artifacts, active ledgers and immutable candidates. If a rewrite would
  invalidate a review receipt or manifest, stop and report the conflict. Surface other review
  activity and the effect on comments and approvals before changing a base or rewriting.
- Never rewrite a default or protected branch, a branch outside the authorized stack, one
  checked out in another worktree, or a fork you do not control. Preserve unrelated refs,
  worktrees, index changes, files, configuration, settings and credentials. Stop on dirty
  state or an operation in progress before switching branches or rebasing. Never weaken
  protections or change repository settings to admit a push or base change.

## Choose and inspect the topology

1. Independent branches are the default. Check whether a slice can land and work without
   its predecessor. A client may need a new API even when they touch disjoint files.
   Recommend a stack for real dependencies with separately reviewable increments. State
   how many descendants need attention if the bottom changes. Suggest a shallower split
   for more than three or four levels. Ask before creating an unrequested stack.
2. Read repository guidance, protection, rulesets, queue policy and permitted bases. Verify
   the remote, repository and default branch. Check Git transport and GitHub access
   separately. Never expose credentials or credential-bearing URLs.
3. Check GitHub's stack metadata. Distinguish a [native stack](https://docs.github.com/en/pull-requests/reference/stacked-pull-requests)
   from ordinary PRs targeting one another. Never infer a stack from branch names alone.
   Ancestry, a repair parent or a content ancestor alone cannot establish a PR base.
   Stop before writes when stack type, membership, ownership or intended order is unclear.
4. Record the trunk, the base branch of the bottom PR. It may be a release branch.
   For a new stack use the default branch unless another trunk is specified. Confirm its
   remote SHA. Show a table of each slice, branch, planned base, PR and dependency. Each
   child targets the preceding branch. Check whether required workflows run on those bases.
5. For existing PRs, check the actual state, repositories, branches, SHAs, reviews, checks
   and diff against the plan. Use explicit repository and PR identifiers.

```text
gh pr view <number> --repo <owner/repository> --json url,state,baseRefName,baseRefOid,headRepositoryOwner,headRepository,headRefName,headRefOid,reviewDecision,mergeStateStatus
gh pr diff <number> --repo <owner/repository>
git merge-base --is-ancestor <parent-tip-sha> <child-tip-sha>
```

Report mismatches and their effect on the review. A child targeting the trunk too soon can
show the parent's changes. A moved parent can break ancestry even when the base name is right.

## Create the chain

Use the requested mode. For a native stack use GitHub's supported stack workflow and verify
membership and trunk. Do not silently fall back to manual PRs or install tooling. For a
manual chain, start each branch at the verified remote tip of its computed base, publish the
authorized work, then open the PR with an explicit base, including the first slice.

```text
git switch --create <slice-branch> <verified-base-sha>
gh pr create --repo <owner/repository> --base <base-branch> --head <slice-branch> --title <title> --body-file <markdown-file>
```

Use the verified PR helper when the host or repository requires it. Include scope, parent
and the complete ordered stack with this PR's position marked.
Preserve unrelated body content in authorized updates. Read back the body and verify PR
number, URL, head repository, branch, SHA and base after each write. Report stale stack
listings and update only within authorized scope.

## Recover a child after a parent changes

Work from parent to child. Fetch the relevant refs when authorized and recheck GitHub before
every step. If the intended base, ancestry and child-only diff already hold, leave the child
alone. For a native stack, let GitHub finish any automatic rebase and inspect all affected
heads again. Never race the server or manually replay a native stack. If native repair is
needed, report every affected ref and require authority and equivalent protections for the
whole operation. Stop when the available tool cannot enforce those boundaries.

For a manual rewrite, use these checks for each child.

1. Require local child tip = observed remote tip = PR head SHA before rebasing. Obtain nonempty
   full commit SHAs independently from the local ref, remote ref and GitHub PR. Record the
   repository and destination ref. Stop on any failed read, invalid SHA or failed comparison.

   ```sh
   test -n "$local_tip" && test "$local_tip" = "$observed_remote" && test "$local_tip" = "$pr_head"
   ```

   A lease can succeed while discarding a teammate's commit already on the remote. On
   mismatch, inspect both histories. Reconcile only with separate authority.
2. Prove the exact parent commit the child inherited from recorded tips, prior history or
   reflogs. A parent rewritten twice may have an intermediate tip the child never contained.
   Require the old base to be an ancestor of the saved child. Inspect
   `git log <verified-old-base-sha>..<saved-child-sha>` and the corresponding diff.
   Require only the intended child's commits. Stop on an ambiguous boundary, merges in
   the replay range or unexpected work. Do not guess.
3. Verify the new parent tip or, after merge, the updated target branch tip. Recheck the
   branch identities, worktrees, local state and review constraints. Move only the verified
   range. Disable automatic updates of unrelated branches even if `rebase.updateRefs` is set.
   Stop if the installed Git cannot enforce this. Never substitute a plain rebase.

```text
git rebase --no-update-refs --onto <new-base-sha> <verified-old-base-sha> <child-branch>
git range-diff <verified-old-base-sha>..<saved-child-sha> <new-base-sha>..<rewritten-child-sha>
```

4. Stop on conflict or unexplained patch changes. Report the recovery state. Verify ancestry,
   child-only diff, unchanged unrelated refs and applicable tests. Record old and new SHAs.
   Stop here for local-only work. Do not proceed down a partially published chain.
5. Hand each resulting force-push back to `$github-publish-changes` as a push-only request.
   Supply the user's explicit rewrite authority, exact source and destination branches, old
   and new tips, and the original lease. The publisher must run its push preflight and
   confirm remote and PR heads still equal the saved tip. Never refresh the lease after a
   fetch. Stop on any unexpected movement of the parent, child or base, or any change to
   the approved scope. Never retry with a weaker guard.

```text
--force-with-lease=refs/heads/<child-branch>:<observed-remote-sha>
```

Stop and report when a lease is refused. Never substitute `--force`. Reinspect before proposing
recovery. After publication verify the remote tip and PR head equal the rewritten SHA, recheck
the intended base and child-only PR diff, and report stale reviews or checks before continuing.

## Land the stack

- Start with the bottom PR. Explain dependencies on commit identities before recommending
  squash or rebase. Bind each merge handoff to its inspected head SHA. Native actions such
  as auto-merge can include lower PRs. Stop if the operation would exceed authorized scope.
- Verify the parent merged. Reinspect every remaining PR's state, current head, actual base,
  reviews and diff. Native stacks can rebase automatically. GitHub can also
  [retarget same-repository children after deleting a merged head](https://docs.github.com/en/pull-requests/how-tos/commit-changes/managing-branches-within-your-repository#deleting-a-branch).
  Report closed or unexpectedly changed PRs and stop before further changes.
- Retarget only if needed and authorized. For manual PRs use
  `gh pr edit <child-number> --repo <owner/repository> --base <parent-base-branch>`
  and verify the new base. Retargeting changes only the comparison base. A merge commit
  may preserve the required ancestry. Squash or rebase can leave stale parent commits.
  Follow the recovery checks above whenever a manual replay is needed.
- Verify no open PR still targets a branch before requesting cleanup. The cleanup workflow
  protects both heads and bases of open PRs. Pass the recorded branch tip and merge evidence.
- Report a stack as landed only when every pull request reports merged. Name each remaining
  or blocked PR, its current base and head SHA, verified changes and next decision.
