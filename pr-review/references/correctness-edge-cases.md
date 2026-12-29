# Correctness and Edge Cases

## Requirements and behavior

Compare implementation behavior with the issue, specification, API contract, and existing user expectations. Check both the intended success path and unintended behavior changes.

Look for:
- Incorrect conditions, state transitions, calculations, ordering, or defaults.
- Missing updates across related data or derived state.
- Broken invariants and inconsistent representations.
- Incorrect assumptions about time zones, locale, encoding, precision, or ordering.
- Partial writes or side effects that occur before validation succeeds.
- Changed API semantics, response shapes, status codes, or event contracts.

## Input and boundary cases

Consider relevant combinations of:

- Missing, null, empty, whitespace-only, malformed, and unexpected values.
- Minimum, maximum, zero, negative, and oversized values.
- Duplicate, conflicting, stale, or already-processed records.
- Unicode, normalization, case sensitivity, and encoding.
- Expired, revoked, deleted, or inaccessible resources.
- Large collections, pagination boundaries, and empty result sets.
- Invalid state transitions and repeated requests.
- Partial or delayed dependency responses.

Do not mechanically demand every case for every change. Select cases based on the actual domain and affected code.

## State and lifecycle

Trace resource creation, updates, deletion, expiration, revocation, retries, and restoration. Check that related records, files, caches, search indexes, and background jobs remain consistent.

For stateful workflows, verify:
- Allowed and forbidden transitions.
- Ownership and authorization at each transition.
- Duplicate submissions and idempotency.
- Cleanup after failed or cancelled operations.
- Consistency between persisted and displayed state.

## Error handling

Check that failures are:
- Detected at the correct boundary.
- Returned or propagated with the expected semantics.
- Safe for users and do not expose secrets or internals.
- Logged with useful context but without sensitive data.
- Cleaned up without leaking resources or leaving invalid state.

## Compatibility

Consider existing clients and consumers, including:
- API request/response contracts.
- Database schema and migration ordering.
- Event/message formats.
- Configuration and environment variables.
- Supported runtime and dependency versions.
- Rolling deployments where old and new versions coexist.

Flag breaking changes when they are unintended or lack a migration/compatibility plan.
