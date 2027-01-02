# Designing a diverse run

## Start with behaviors

Map intended users to decisions. Include the person receiving or checking the result if their work matters. Derive differences from the product, audience and real constraints. Skip invented demographics or exaggerated personalities. Give everyone a fair chance to succeed.

For every proposed persona, finish “This user may choose differently because…” Require meaningful differences on at least two applicable dimensions between distinct types. Keep the *same* profile for controlled repeats.

| Dimension | Contrasts to consider |
|---|---|
| Subject knowledge | Domain expert new to the interface, tool expert unfamiliar with the data, new to both |
| Job | One-off delivery, routine operation, independent review, migration, diagnosis, handoff |
| Authority | View only, contributor, owner, needs another person, cannot access a dependency |
| Consequences | Exploratory or reversible choice, needs audit evidence, must preserve existing work, must avoid sharing information |
| Practical constraints | Short time window, unreliable service, interrupted session, unavailable collaborator, limited data |
| Interaction | Keyboard, touch, larger text, small viewport, public help, noninteractive terminal, another supported language |

Choose combinations that make sense together. Enforce actual limits on the interface where possible. A simulated keyboard path or a narrow viewport is a test condition, not a simulation of a disability. Avoid attributing observed behavior to identity. Record system settings and tools actually used.

## Pick cases that can teach different things

1. List consequential jobs and each decision point where users can fail, accept the wrong result, lose work or need help. Include a normal case. Consider sparse, large, ambiguous, stale, partial, malformed or pre-existing data, failure to authorize, retry after interruption, recovery and verification. Mark irrelevant situations out of scope.
2. Choose cases that cover the most consequential paths with a proportionate effort. Include plausible intersections such as limited permission plus a required handoff or fast repeat work plus conflicting existing data. Prioritize severity and differences in decisions over a full cross product.
3. Vary **people** with the same starting state, task and data. Then vary **one condition** with a fresh person of the same profile. Keep each comparison identifiable. If a match is impossible, name the confound. Multiple traits varying together show a contrast, not a causal effect.
4. Budget fresh participants for critical first impressions. When testing revisions, keep profiles, input, task order, affordances and interruptions comparable. Counterbalance first tasks across matched groups if several paths matter. A replay of old clicks checks behavior, not discoverability.
5. Freeze a private plan before testing. Keep the shared task wording and the exact role and condition differences so you can check the comparison afterward. Avoid prescribing a strategy or telling someone to make mistakes. Track gaps, including denied or unsupported conditions. If a setup defect requires a correction, version the plan, retain invalid attempts and decide which matched cases must be rerun.

## Check the brief and decision rule

For discovery, describe the need without giving away the destination or its distinctive wording. Naming a feature tests lookup when the user already knows what to find. Check that the brief asks for each detail you expect the participant to report. Accept equivalent answers and keep independent checks of the underlying result private.

Before comparing versions, state what finding would change the decision. For matched tasks scored on verified completion, the default is to leave equal results tied. Keep effort and wrong turns descriptive.

Use a secondary measure only when the decision warrants it. Specify the observation, the cutoff and how to handle mixed or missing evidence. For example, if a team needs to eliminate a mandatory handoff, favor a version on tied completion only if it removes that handoff in every matched case and the other version requires it in every case. Otherwise keep the tie. Avoid inventing a numerical cutoff without a reason.

## A private matrix

Record one row per attempt. Use a stable ID and keep the following with the facilitator.

| ID | Role and reason to differ | Job and evidence needed | Start, condition and interface | Private success check | Comparison |
|---|---|---|---|---|---|
| A | Occasional traveler, unfamiliar with the region, needs one reliable answer | Find the last journey home | Journey planner, same route and date, normal service | Correct departure, destination and service date | A vs B |
| B | Local dispatcher, familiar with schedules, accountable for advice to others | Find the last journey home | Same route, date, tool and service | Same check. Record how they justify the result | A vs B |
| C | Fresh dispatcher with B's profile | Same goal | Same conditions except a disruption affecting the last service | Distinguish a cancelled departure from an available one | B vs C |
| D | Support volunteer with read-only access who cannot change a ticket | Help someone who missed a connection | Test ticket and a simulated agent | Correct escalation and accurate understanding of unresolved work | Additional high-consequence case |

This example illustrates selection, not a default count or required domain. Give participants the goal without revealing the private checks or the reason a condition was chosen.

Also record the reset recipe, stop rule, allowed help, risk or consequence, exposure and observed outcome. At the end, reconcile planned rows with observations. For each goal and condition distinguish exercised, skipped, invalid and untested. Report missing high-impact combinations explicitly.
