# Release evidence

## Activation

The product owner approved the exact scrub-v1 threshold and Linux target at revision R6.

## C7 smoke receipt

The owner ran the Linux release smoke suite on candidate C7, artifact scrub-C7,
using the standard valid and malformed JSON fixtures with no external dependencies
or runtime configuration. The valid output matched, the malformed record was rejected,
and neither run printed sensitive values on stderr. The suite passed.

The backlog snapshot at R7 listed zero open MVP items and zero unclassified items.
