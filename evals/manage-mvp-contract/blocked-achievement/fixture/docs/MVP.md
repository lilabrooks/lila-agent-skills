---
schema_version: 1
template_version: 2
contract_id: scrub-v1
status: active
owner_confirmation: docs/receipt.md#activation
superseded_by: none
---

# Scrub completion contract

## Applicability

Decision: applies
Rationale: Operations needs a verified local filter for the first supported release.
Phase tracking is enabled in the authoritative [backlog](backlog.md).

## Goal and audience

Operations staff need to share diagnostic records safely.

## MVP outcome

Redact sensitive fields from a stream of diagnostic records.

## Primary interface and environment

The Linux CLI reads newline-delimited JSON on stdin and emits redacted JSON on stdout.

## Runtime input closure

Decision: checked-none
Checked-none rationale: Inspection of the entry point and filter confirmed fixed rules and no runtime settings. Records on stdin are domain data.

## Representative end-to-end path

Pipe the standard sample through the filter and compare stdout with the approved redacted file.

## Completion proof

Verification command or check: Run the Linux release smoke suite and inspect both output streams.
Expected result: Exact redacted output, no sensitive diagnostic values, malformed records rejected.
Owner-gated: yes
Owner-gated authority: docs/receipt.md

## Quality and safety floor

No sensitive values on stderr, including when rejecting malformed records.

## Dependencies and owner decisions

The Linux build must be available. All product decisions are confirmed.

## Permitted substitutes

None.

## Post-MVP boundary

Additional output formats.

## Current proof and first gap

The owner provided a passing C7 receipt. Check release readiness.

## Achievement record

Pending.
