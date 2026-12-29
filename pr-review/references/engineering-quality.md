# Engineering Quality

## Codebase fit

Follow established conventions when they are coherent and safe. Recommend changing them only for a concrete correctness, security, performance, or maintainability benefit.

## Clean code

Assess whether the code is clear, cohesive, appropriately named, and explicit about side effects and state. Look for needless duplication, dead code, hidden coupling, surprising behavior, and excessive complexity.

Do not report harmless formatting or naming preferences as defects.

## Architecture and design

- Preserve clear module boundaries and intentional dependencies.
- Prefer high cohesion and low coupling.
- Keep public contracts deliberate and compatible.
- Use SOLID and design patterns as reasoning tools, not checklists.
- Avoid premature abstraction, speculative extensibility, and unnecessary layers.
- Choose the simplest design that safely meets the requirements.

## Refactoring

A refactor should preserve observable behavior unless the PR explicitly changes it. Check that it reduces real complexity, keeps compatibility, and does not add hidden state or failure modes.

Recommend refactoring only when the benefit is clear and proportionate.

## Documentation

Check docs when public behavior, APIs, setup, configuration, or operations change. Do not require documentation for internal changes with no user or operator impact.
