# Testing multi-user workflows

Use this alongside the [session outcomes](sessions.md) when several people share a request, its result arrives later or the system saves work automatically.

## Plan around the request

Give each scenario a stable study ID. Link the product's object, workflow and revision IDs as they appear. Keep separate scenarios isolated. Within a scenario, give each role a separate account and browser profile or equivalent, sharing the actual work through the product. Keep the facilitator's plan, other participants' accounts and private instructions out of their briefs.

Before starting, specify each role's endpoint, the intended team outcome and the event that makes the next step possible. Include legitimate holds or refusals. Decide when to check again and where to stop if nobody acts. A reviewer may be done when their decision is saved. A sender responsible for delivery also needs evidence that the right recipient got the right version. Ordinary downstream work does not count as a facilitator hint or rescue.

## Follow each transition

Keep one short record per consequential action, including retries. Use only the fields that matter.

| What to link | What to establish |
|---|---|
| Study ID, person, visit and stage | First encounter or return, assignment, actual permissions, current owner and starting version |
| Choice and belief | What they tried, what feedback they saw, what they believe changed and what they still cannot tell |
| Durable result | Independently re-read the saved object, decision and version after processing. Check failures and duplicate effects even when the UI reports success. |
| Receipt and effect | Confirm what the next role can actually see, who can act, and what the end user sees. Distinguish notification creation, delivery, acknowledgment and completion. |

A click, a redirect or an internal event may precede a rollback. Verify from a separate read or recipient session. For delayed processing, check at the agreed event or deadline. Keep intended waiting, a known block and missing verification distinct. If a check is unavailable, state which conclusion is unsupported.

**When autosave matters**, compare the relevant saved values and author after each consequential write, including intermediate autosaves. One revision ID can hold different values over time. Record the order and distinguish automatic writes from explicit saves. Compare the last local edit with the saved result after pending writes settle and with what the next person receives. Mark any unobserved intermediate state unknown.

At **every handoff**, compare the received state with the planned state and any matched case. Check identity, permissions, version, comments, attachments, prior decisions, timing and remaining work as relevant. Preserve unexpected differences. Flag affected comparisons and avoid attributing a difference to a single condition when others changed. If a prerequisite fails, record downstream tasks as not run. Label any facilitated restart separately.

When work comes back for correction, preserve the reason, link the replacement to the returned version and track which decisions still apply. Verify where resubmission actually goes and which version eventually takes effect. A saved correction alone does not establish delivery. Check for duplicate requests or stale approvals.

## Revisit and score

**Compare the first view with the saved state.** Include this check in the facilitator's return step, even in a short plan.

1. Before anyone reloads, navigates, reopens the item or changes focus, capture the original view, including unsaved work.
2. At the same moment, independently read the saved state outside the participant's session. It may have changed since the last handoff.
3. Record **match**, **mismatch** or **unknown** for the version, decision or next step as relevant. For example, a screen showing “Pending” while the saved decision is “Approved” is a mismatch. If either observation is missing, retain the other and mark the comparison unknown. Keep this check out of the participant's brief.

Record what changed the view, when and who initiated it (participant, application or facilitator). Include automatic updates, refreshes, reopening and cases where nothing changed. Retain the resulting view and check what happened to local edits. Distinguish independent recovery from a facilitator intervention. If setup already refreshed the view, exclude that observation from claims about unaided discovery of stale information.

Resume the original requester in the same context when the next decision or agreed deadline arrives. Ask what they can establish now, what remains uncertain, who should act and what they would do next. Avoid disclosing the decision, location or expected action. Capture their interpretation before revealing the independent check. If they need to respond, observe what they do and verify the resulting transition. Record a follow-up as a learned visit. If the original person cannot return, report the gap and identify any replacement separately.

Score each declared job once. Report first-use participants, later visits, and whole workflows separately. Use task-specific denominators such as decisions required, deliveries expected and releases due. A correct escalation can accompany a blocked release. A deliberate hold can satisfy the team's goal. Preserve earlier errors and uncertainty even after recovery. Show where the system succeeded but a participant could not tell.
