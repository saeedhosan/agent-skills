# Testing, Performance, and Reliability

## Testing

Assess tests by the behavior and risk they prove, not by raw test count or coverage percentage.

Check whether the change has appropriate:
- Unit tests for domain logic and boundary conditions.
- Integration tests for database, framework, queue, storage, and service interactions.
- API/contract tests for externally consumed behavior.
- Regression tests for the reported bug.
- Negative-path tests for rejected input, permission failures, and dependency errors.
- Migration tests or compatibility checks for schema changes.

Tests should assert meaningful outcomes, isolate relevant state, and avoid passing merely because implementation details match. Check whether mocks hide the behavior that needs verification. Avoid requiring brittle tests for private implementation details.

## Performance

Evaluate performance when the changed path or workload makes it material:

- Algorithmic time and space complexity.
- Repeated work, avoidable allocations, and unnecessary serialization.
- N+1 queries, unbounded queries, missing pagination, and inefficient indexes.
- Network round trips, payload size, and synchronous work on latency-sensitive paths.
- Cache correctness, invalidation, stampedes, and stale data.
- Resource leaks and unbounded queues, buffers, or collections.

Do not claim a performance regression without a credible workload, complexity argument, query evidence, or measurement. Avoid micro-optimizations without meaningful impact.

## Reliability and concurrency

Check:
- Race conditions and unsafe shared mutable state.
- Transaction boundaries and atomicity.
- Idempotency for retries, webhooks, jobs, and repeated requests.
- Timeouts, cancellation, retry limits, and backoff.
- Duplicate, delayed, reordered, or lost messages.
- Partial failures across multiple services or storage systems.
- Resource cleanup and graceful shutdown.
- Consistency under concurrent updates.

Retries must not silently duplicate irreversible side effects. Transactions should protect the invariants they are intended to protect.

## Observability and operations

For production-impacting behavior, assess whether failures can be diagnosed safely:
- Useful structured logs and metrics for important outcomes.
- No secrets or sensitive payloads in logs.
- Health/readiness behavior where applicable.
- Configuration validation and safe defaults.
- Deployment sequencing, migration compatibility, rollback, and recovery.

Do not demand telemetry for every small internal change. Focus on behavior that operators need to detect or troubleshoot.
