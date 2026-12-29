# Testing, Performance, and Reliability

## Testing

Judge tests by the behavior and risk they verify—not test count or coverage alone. Check relevant unit, integration, API/contract, regression, negative-path, and migration tests.

Tests should assert meaningful outcomes. Check whether mocks hide the behavior under review or tests depend on private implementation details.

## Performance

Assess performance when material to the changed path:

- Time and space complexity; repeated work and avoidable allocations.
- N+1 queries, unbounded reads, pagination, and indexes.
- Network calls, payload size, serialization, and synchronous work.
- Cache invalidation, resource leaks, and unbounded queues or buffers.

Do not claim a regression without credible workload, code evidence, or measurement. Avoid low-impact micro-optimizations.

## Reliability and concurrency

Check races, shared mutable state, transaction boundaries, idempotency, retries, timeouts, cancellation, ordering, partial failures, and resource cleanup.

Ensure retries cannot silently duplicate irreversible side effects and transactions protect the invariants they are meant to protect.

## Operations

For production-impacting changes, consider safe logs and metrics, health checks, configuration validation, deployment order, migration compatibility, rollback, and recovery. Require only what the change makes necessary.
