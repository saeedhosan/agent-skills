# Engineering Quality, Architecture, and Refactoring

## Codebase fit first

Follow the repository's established conventions when they are coherent and safe. A PR is not an opportunity to redesign unrelated modules. Recommend changing an existing pattern only when there is a concrete correctness, security, performance, or maintainability benefit.

## Clean code

Evaluate whether code is:

- Readable without excessive mental context.
- Named according to domain meaning and existing conventions.
- Focused on one cohesive responsibility.
- Explicit about important side effects and state changes.
- Consistent in error and return-value semantics.
- Free of needless duplication, dead code, hidden coupling, and surprising behavior.

Do not treat personal formatting preferences as defects when formatters or project conventions already decide them.

## Architecture and design

Assess relevant boundaries and dependencies:

- Keep domain rules separate from transport, persistence, and framework details where the project architecture expects that separation.
- Prefer high cohesion and low, intentional coupling.
- Preserve module ownership and avoid circular dependencies.
- Keep public interfaces and contracts deliberate.
- Apply SOLID and design patterns as reasoning tools, not mandatory checkboxes.
- Avoid premature generalization, speculative extensibility, and unnecessary layers.
- Prefer the simplest design that satisfies current requirements and foreseeable constraints.

A pattern is not automatically better because it is familiar or fashionable.

## Refactoring

A refactor should preserve externally observable behavior unless the PR explicitly changes it. Check:

- Whether behavior is covered before restructuring.
- Whether the new abstraction reduces real duplication or complexity.
- Whether the change expands scope beyond the requirement.
- Whether names, ownership, and module boundaries become clearer.
- Whether migration steps preserve compatibility.
- Whether the refactor introduces hidden state, indirection, or new failure modes.

Recommend refactoring only when the benefit is concrete and proportionate to the change.

## Maintainability and complexity

Look for:
- Repeated logic that is likely to drift.
- Functions or modules with too many unrelated responsibilities.
- Deep nesting or control flow that obscures behavior.
- Mutable shared state with unclear ownership.
- Unnecessary configuration or abstractions.
- Hard-coded assumptions that should be explicit or validated.
- Public APIs that expose implementation details unnecessarily.

Do not request a refactor solely because code could be shorter or use a different syntax.

## Documentation

Check documentation when behavior, API contracts, setup, configuration, operational procedures, or user-facing workflows change. Do not require documentation edits for internal changes that do not affect how the system is used or operated.
