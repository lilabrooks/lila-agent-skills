---
schema_version: 1
template_version: 2
contract_id: mvp-v1
status: draft
owner_confirmation: pending
superseded_by: none
---

# MVP completion contract

## Applicability

Decision: applies
Rationale: <why this repository needs an MVP completion contract>

## Goal and audience

Goal authority: <repository-relative path or durable locator>
Audience: <primary user or operator>
Problem: <concrete problem the MVP solves>

## MVP outcome

Observable outcome: <what exists and works at the first runnable checkpoint>

## Primary interface and environment

Primary interface: <CLI, API, UI, scheduled job, library surface, or other interface>
Supported environment: <runtime, platform, account, service, or deployment boundary>

## Runtime input closure

Decision: required
Checked-none rationale: none

### Runtime input: runtime-input-1

Behavior controlled: <behavior changed by this input>
Producer or authority: <component, workflow, or owner that supplies it>
Canonical source: <repo:path, generated:path, environment:name, interface:name, or external:locator>
Schema or contract: <version and exact fields, arguments, or value contract>
Lifecycle: <when it is created, reviewed, changed, and retired>
Loader: <component and entry point that reads it>
Consumer: <component whose behavior depends on it>
Environment: <deployment, account, platform, or runtime scope>
Secret handling: <secret locator and handling rule, or none>
Acceptance proof: <check proving this exact input reaches the consumer>
Status: missing

## Representative end-to-end path

Input: <realistic input or initiating event>
Producer and handoffs: <producer through every required load or transport>
Consumer: <component that produces the user-visible or operator-visible result>
Observable result: <expected output or state change>
Failure example: <realistic invalid input or mid-path failure and expected behavior>

## Completion proof

Verification command or check: <exact command or owner-gated check>
Expected result: <observable passing result>
Owner-gated: <yes or no>
Owner-gated authority: <durable decision or evidence locator, or none>

## Quality and safety floor

- <required correctness, security, privacy, data-integrity, release, or runbook condition>

## Dependencies and owner decisions

Hard dependencies:

- <required dependency and current evidence>

Open owner decisions:

- <decision and effect on the MVP path, or none>

## Permitted substitutes

<exact substitutes accepted by the owner, or none>

## Post-MVP boundary

- <useful feature, defect, optimization, alternate interface, or maintenance work outside MVP>

## Current proof and first gap

Current proven state: <fresh evidence for the last satisfied prerequisite>
First unproven prerequisite: <one gap and the cheapest decisive proof>

## Achievement record

Pending.

When the owner authorizes achievement, replace this section with one value for
each validator field: Evidence identity; Product source or candidate; Build
artifact; Environment and configuration; External dependencies; Proof command
or owner-gated check; Fixtures; Result; Owner authorization. Use `none` only for
the build artifact, external dependencies, or fixtures when that field does not
apply.
