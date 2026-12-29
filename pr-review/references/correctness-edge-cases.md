# Correctness and Edge Cases

## Requirements and behavior

Compare the implementation with the issue, specification, API contract, and existing behavior. Check intended success paths and unintended changes.

Look for incorrect conditions, calculations, defaults, ordering, state transitions, partial writes, broken invariants, and changed API or event contracts.

## Inputs and boundaries

Consider relevant cases such as:

- Missing, null, empty, whitespace-only, malformed, or unexpected values.
- Minimum, maximum, zero, negative, and oversized values.
- Duplicate, conflicting, stale, expired, or revoked records.
- Unicode, normalization, case sensitivity, and encoding.
- Empty results, pagination boundaries, and large collections.
- Repeated requests, invalid transitions, and delayed dependencies.

Select cases based on the affected domain; do not mechanically require every case.

## State and lifecycle

Trace creation, updates, deletion, expiration, revocation, retries, and restoration. Check consistency across related records, files, caches, indexes, and jobs.

Verify ownership, allowed transitions, idempotency, and cleanup after failure or cancellation.

## Errors and compatibility

Check that failures are detected and propagated correctly, user-facing errors are safe, logs avoid sensitive data, and resources are cleaned up.

Consider API contracts, schemas and migrations, events, configuration, runtime versions, and rolling deployments. Flag unintended breaking changes or unsafe migration order.
