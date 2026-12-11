# Reserve Bullets — Saeed Hosan

Extra bullets collected from past tailored resumes. They add details and angles that `master-resume.md` doesn't carry.

## When to use

- Use only when `master-resume.md` has no bullet, or only a weak one, for a `must` keyword or responsibility in the job.
- Prefer a master bullet when both cover the same keyword.
- Rewrite to XYZ and human tone before use. Never paste as-is.
- Bullets under "Verify before use" need the user's confirmation in this session. Without it, skip them.
- Never use two bullets that repeat the same achievement.

## Bright — Software Developer (Contract), Nov 2024 – Jun 2026

### Authentication & security

- Designed a hybrid Firebase and Laravel authentication system with session tracking, email verification, phone OTP, authenticator-app 2FA, and RBAC, with automated tests covering edge cases.
- Handled security fixes and production troubleshooting across the multi-tenant cybersecurity SaaS.

### Multi-tenancy

- Built a custom Redis-backed, tenant-scoped Laravel cache driver that applies the active tenant's key to every cache operation, with global middleware scoping tenant access.

### Backend & integrations

- Built backend services and API integrations for a multi-tenant cybersecurity SaaS using Laravel, PHP, Node.js, and Fastify.
- Built the voice automation as a standalone Node.js (Fastify) microservice in TypeScript on the OpenAI Realtime API, separate from the Laravel app.
- Integrated NinjaOne REST APIs for company-scoped ticket management.
- Cut AI campaign query latency from ~850ms to ~150ms, lowering database load during campaign runs.

### Testing, CI/CD & delivery

- Wrote unit, functional, and integration tests and ran them in GitHub Actions CI/CD.
- Added automated tests for authentication and caching, plus deployment health checks to catch regressions.
- Supported production troubleshooting with structured logs, monitoring, and customer issue support.
- Delivered features in Agile sprints with code reviews and Git-based workflows.
- Handled deployment coordination, frontend integration, and technical/API documentation.

### Collaboration & mentoring

- Turned feature requests into technical designs with the CTO and senior engineers, and coordinated integrations through release.
- Guided 2–3 junior developers through implementation and technical problem-solving, and supported delivery through code reviews.

## Etihadsouq — Full-Stack Developer (Contract), May 2024 – Oct 2024

- Shipped the Laravel + Next.js/React e-commerce platform through automated CI/CD with post-deploy health checks.
- Delivered a responsive storefront and backend REST APIs for product, order, and checkout workflows (MySQL).
- Traced application logs to find the cause of a production payment-state mismatch and deployed a verified fix.
- Added catalog filtering and pagination on indexed queries alongside attribute-based SKU generation.
- Worked directly with the project owner to clarify requirements, deliver features, and coordinate the production launch.
- Wrote technical documentation and handled production releases with stakeholders.

## Fiverr — Software Developer (Freelance), Jun 2021 – Apr 2024

- Built custom Laravel SaaS applications, CRMs, and backend API integrations for clients across multiple industries.
- Built a custom SaaS backend from a starter template with PHP, Laravel, Twilio APIs, and webhooks to automate marketing campaigns.
- Designed REST APIs with Node.js, Express, and MongoDB (Mongoose) for an online courses platform and other client projects, in Agile iterations with direct client feedback.
- Mentored 3 junior developers building statistics dashboards and wishlists.
- Worked directly with clients on requirements, frontend integration, hosting, deployment, technical documentation, and production issues.
- Maintained existing applications through debugging, refactoring, and testing.

## Sendocs — Secure Document Collection SaaS, Oct 2026 – Present

- Built the React + TypeScript app (authentication, owner dashboard, client portal) with routing, auth state, and typed API calls.
- Added owner sign-in with email/password and Google Sign-In, with per-endpoint rate limiting.
- Returned identical API responses for unknown, expired, and revoked links to reduce information leakage.
- Served file downloads through 5-minute signed S3 URLs issued by an API authorization layer.
- Implemented a PostgreSQL-backed deletion queue with scheduled retries and exponential backoff.
- Derived upload progress from actual files instead of a counter, so it stays correct when a file is deleted.
- Enforced integrity with unique tokens, per-position constraints, owner-scoped queries, and single-transaction creation.
- Documented REST endpoints, schemas, auth, and error responses in OpenAPI.
- Set up CI to run linting, static analysis, unit and end-to-end tests, then build Docker images and deploy.

## Career gap — Independent, Jun 2026 – Present

- Focused on system design, cloud, and databases, building portfolio projects including Sendocs.

## Verify before use

These appeared in past resumes but are unconfirmed or conflict with the master. Ask the user before using any of them.

- Fiverr: "Kept catalog browsing 3x faster by indexing frequently filtered columns." (3x metric not in master)
- Etihadsouq: "~40% order growth" (master says over 30%; use 30% unless confirmed)
- Fiverr: event-driven processing with Kafka and asynchronous jobs
- Fiverr: product discovery with MongoDB data modeling and Elasticsearch
- Fiverr: Docker, Kubernetes, and Vue.js on small client projects
- Bright: AI voice automation with OpenAI Realtime and Twilio
- Conflicts, do not use: Bright query on PostgreSQL (it was MySQL); Bright voice service on Express (it was Fastify)
