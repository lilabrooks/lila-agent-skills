---
name: first-use-test
description: "Plan or run first-use usability tests with contrasting simulated users on real interfaces, including web apps, CLIs and public onboarding. Use for independent user sessions, multi-user handoffs and asynchronous approvals, recovery testing, optional session replays or matched before-and-after UX comparisons. Distinguish from code review, automated regression tests and research with real people."
---

# First-use testing

Act as the facilitator. Find out what different users can do, what they believe happened and where the product needs to change. Keep the product unchanged during the measured run.

## 1. Define the decision

- Identify the intended users, available interfaces, key jobs, consequences of mistakes and the decision the evidence will inform. Use the public entry point, onboarding and task context. Inspect internals only on the facilitator side when needed for setup or independent checks.
- For a requested plan, deliver the plan. For a requested run, exercise a real interface when feasible. State the revision, scope, starting data, actual controls, omitted surfaces and any simulation. Distinguish a live run from a walkthrough.
- Prefer disposable copies, offline inputs, fresh profiles and local substitutes for outside services. Use the host project's workflow. No particular language, launcher, repo layout, account, viewport or testing framework is required. Keep passwords and personal data out of prompts and traces. Access described in a persona grants no real permission.

### Offer evidence options during the initial interview

Default to the standard report. Recommend replay only when the order of events could change the decision, such as whether a warning appeared before a retry. If the choice affects capture and the user has no stated preference, ask once alongside other setup questions before recording anything.

Offer all three formats in the same initial question, even when recommending a comparison. “Would you like the standard report, the report with individual session replays, or the report with matched comparison replays?”

- **Standard report** — findings, verified outcomes, limitations and selected redacted evidence.
- **Session replays** — add an offline player to step through each session's screens or terminal output, recorded inputs and checked outcome.
- **Comparison replays** — compare the same decision across revisions with independently controlled sessions. In the capture plan, give each side a distinct anonymous attempt ID and its revision. Verify starting conditions and capture methods on both sides. Keep unmatched attempts as single runs.

Honor an existing choice without asking again. If no answer is available, proceed with the standard report. Keep planning requests at the planning stage. Do not block routine work or collect extra data just in case.

Start replay capture only by request or agreement. Read [Capturing and building replays](references/replays.md) when planning capture or reviewing recorded attempts. Use only sanitized captures. Keep recorded actions, participant reports and inferred intent separate. Mark missing captures explicitly. Verify playback and link the local player alongside the report, or disclose any limitations.

### Probe the setup

Exercise a neutral setup probe separately. Check launch, critical controls, observable result, reset and evidence capture. Check whether instrumentation could silently complete the user's work, add hints, change permissions or hide an error. Include the fallback in the capture plan. If recording disrupts focus or the task, disable it, reset the setup and verify normal operation before using selected evidence instead. Record meaningful differences from normal use.

## 2. Choose people and scenarios before observing results

Read [Designing a diverse run](references/design.md). For shared work, autosave, delayed outcomes or a return to a potentially stale view, also read [Testing multi-user workflows](references/workflows.md) before planning. Link each role and return visit to one shared request. Set separate success criteria for each role and for the whole workflow.

For each return visit, include a comparison in the plan. Capture the first view before any refresh and independently read the saved state at that moment. Record whether the two agree, differ or cannot be compared.

Save a small, private matrix before the first measured session. Give each distinct persona a reason to make different decisions. Vary the work, authority, evidence needed and fluency. Changing a device alone gives another condition for a persona.

Cover applicable normal work, consequential mistakes, obstacles and recovery. Include a contrasting pair with the same task and conditions, and a new participant repeating one role under a changed condition where feasible. Keep important gaps visible. Fix the scope in advance. Never extend a quiet sample to produce a finding.

For every task define the correct end state, how to verify it, actions outside scope, what counts as independent completion or a successful handoff, and when to stop. Distinguish drafting a request, delivering it and having someone act on it. Keep this answer key away from participants.

## 3. Run independent sessions

Read [Running and comparing sessions](references/sessions.md) for the participant brief, interface options and evidence record. When independent agents are requested or otherwise authorized, use new agents with no inherited conversation, e.g. `fork_turns="none"` where supported. Respect the host's delegation rules. Run in waves if slots are limited. If independent sessions are unavailable, identify any substitute explicitly. A facilitator role-playing several people is one walkthrough.

- Give each participant only a realistic goal, relevant background, permissions, ordinary resources and neutral interface controls. Omit proposed fixes, expected answers, failure triggers, action sequences and other participants' findings. Do not hand participants this skill, the matrix or an implementation brief.
- Audit actual exposure. Project instructions or shared tools may reveal the target even to new agents. Prefer a neutral workspace. Keep profiles, input files, outputs and logs separate. Record how exposure was checked and whether you relied on self-report. Exclude compromised attempts from blind comparisons and account for them.
- Observe rather than coach. Record the first choice before intervening. Respond to outside actions only after the participant initiates them. Simulate the specific requested action faithfully. Distinguish acknowledgement from completion. Record the effect of any hint or rescue. When reporting assisted outcomes, say who gave the hint or intervened, who took the next action and what you verified.
- Only the first encounter is first use. Use separate people for first impressions of different paths. Label later attempts as learned. Stop at the agreed limit, an unsafe operation, a decision to stop or a verifiable outcome. Stop and report an equipment failure separately from a product failure.
- Preserve the participant's interpretation before sharing results. Compare it independently to files, visible state, messages, requests, or other evidence. Check for unintended side effects. Do not run untrusted outputs. Keep real sends, payments, production writes, destructive actions and credential changes outside simulations.
- For shared work, verify the saved result and next recipient's view after each consequential action. Recheck conditions at every handoff. Bring the original requester back after other people act when the requester needs to know or respond to the result.

## 4. Compare and decide

Even when reviewing supplied notes, read the outcome table in [Running and comparing sessions](references/sessions.md) and use its primary outcome labels in the report and replay. Reconcile planned cases and count each attempt once. Show unverified outcomes separately from verified successes. Use the relevant denominator for each observation. Never turn repeated tasks into independent people.

For native warnings, include the exact warning text and labeled choices in the comparison report. Compare the first views, including visible save or sync indicators and any writes in flight. Mark missing evidence unknown. A later replay cannot fill gaps in the first view. Flag mismatches before interpreting choices. Retain verified decisions and outcomes.

When completion is the primary measure, default to no tie-breaker. State explicitly that equal completion leaves the versions tied. If you propose a tie-breaker for a future test, give the exact rule now, including what would favor either version and what would preserve the tie.

Compare matched cases, then differences between users, surfaces and conditions. Report whether contrasting personas actually made different choices. Preserve disagreements and uneventful results. Explain what changed, alternative explanations and untested cases. For each recommendation give the evidence, consequence and a small check that would show whether the change helped. Distinguish product issues from skill or harness issues. Leave room for no change.

Provide a concise decision, role-by-condition results, limitations and a redacted evidence trail. Simulated users cannot estimate human success rates, preferences, accessibility compliance or real wait tolerance. Keep follow-up changes and fresh retests separate from the original sample.
