# Master Resume — Saeed Hosan

Source of truth for `/job-apply`. Every claim in a tailored resume must trace to a line here. This file may run longer than one page. Add new facts here first, then tailor.

## Contact

- Name: Saeed Hosan
- Email: saeedhosansh@gmail.com
- Phone: +8801780861887
- Location: Dhaka, Bangladesh (UTC+6), open to remote
- LinkedIn: linkedin.com/in/saeedhosan
- GitHub: github.com/saeedhosan

## Headline options

- Full-Stack Engineer | PHP, Laravel, Node.js, React
- Backend Engineer | PHP, Laravel, Node.js
- Software Engineer | SaaS, AI & Backend Systems
- [job title] | [Job core skills matches]

## Summary facts

- 5+ years building SaaS, e-commerce, and multi-tenant applications
- Strengths: authentication and authorization, tenant data isolation, asynchronous processing, database performance, external integration, production troubleshooting
- Integrates AI workflows (OpenAI Realtime, LLMs, voice AI)
- Owns features from design through production.
- Works directly with CTOs, stakeholders, and clients
- Has mentored junior developers

## Skills inventory

- Languages: PHP, SQL, JavaScript, TypeScript
- Backend: Laravel, Node.js, Fastify, Express, REST APIs, GraphQL, Queues/Jobs, WebSockets
- Frontend: React.js, Next.js, Livewire, Tailwind CSS
- Databases: MySQL, PostgreSQL, Redis, schema design, indexing, query optimization (EXPLAIN, composite indexes)
- Architecture: multi-tenancy, event-driven architecture, caching, API design, system design
- Security & Auth: authentication, RBAC, MFA, JWT, Firebase Auth, secure file access, signed URLs, API security
- Cloud & DevOps: AWS (EC2, S3), Docker, Linux, GitHub Actions, CI/CD, production deployment
- Testing & Quality: PHPUnit, Pest, PHPStan, Vitest, Playwright, unit/integration/E2E testing, code review
- Integrations: OpenAI Realtime API, Twilio, Firebase, NinjaOne, Tabby, Tamara, webhooks
- AI & Dev tools: LLM integration, voice AI, Claude Code, Codex

## Experience

### Software Developer (Contract), Bright — Nov 2024 – Jun 2026 | Remote (USA)

US-based cybersecurity SaaS company.

- Moved AI voice campaign calls to asynchronous queues so users could run multiple campaigns at once (up to 10 concurrent calls) instead of one call at a time; each call takes about 2–3 minutes, so throughput rose up to 10x while APIs stayed responsive with real-time call-status updates.
- Built AI voice automation and hotel management backend workflows with Node.js, Fastify, WebSockets, and OpenAI Realtime, from design to production.
- Integrated NinjaOne APIs for company-scoped ticket management.
- Cut AI campaign query time from ~850ms to ~150ms (MySQL) by analyzing slow queries with EXPLAIN and adding composite indexes.
- Strengthened authentication with a hybrid Firebase + Laravel system using event-driven user sync, MFA, and RBAC.
- Prevented cross-tenant data access with middleware-based tenant isolation and a custom cache driver that scopes cache operations to the active tenant.
- Worked with the CTO and engineering team to clarify requirements, shape backend designs, coordinate integrations, and resolve production issues.
- Wrote automated test suites and supported production troubleshooting with structured logging and monitoring.

### Full-Stack Developer (Contract), Etihadsouq — May 2024 – Oct 2024 | Remote (UAE)

- Contributed to a 30% increase in monthly product sales while building an end-to-end e-commerce platform (Next.js storefront + Laravel backend), with estimated volume growing from ~770 to ~1,000 products per month.
- Integrated UAE payment methods Tabby, Tamara, and Cash on Delivery, with webhook handling, payment verification, and failure recovery.
- Fixed a production order/payment state mismatch by correcting session-based order tracking, webhook handling, and database transactions.
- Prevented duplicate product SKUs and sped up catalog search with attribute-based SKU generation, unique constraints, and indexed filtering.
- Worked with stakeholders from requirements through production delivery.

### Software Developer (Freelance), Fiverr — Jun 2021 – Apr 2024 | Remote

- Designed the backend, schema, and architecture for a watch inventory platform (~80k records) on a client-supplied React UI, shipped through CI/CD.
- Kept catalog browsing fast with indexes on frequently filtered columns, column selection, filtering, and pagination.
- Kept product creation responsive by moving AI description generation and marketplace sync to queued background jobs, with WebSocket status updates and failure logging.
- Cut manual campaign work with a custom Laravel backend that automates marketing campaigns through Twilio APIs and webhooks.
- Mentored three junior developers building platform features such as statistics and dashboards.

## Projects

### Sendocs, Secure Document Collection SaaS — Oct 2026 – Present

Stack: Laravel 13, PHP 8.4, React, TypeScript, PostgreSQL, Docker. Links: github.com/saeedhosan/sendocs | sendocs.saeedhosan.com

- Built an account-free document collection workflow (Laravel API + React UI) that replaces email attachments with secure, trackable upload links.
- Protected documents with hashed, expiring magic-link tokens, validated private uploads, and short-lived signed download URLs.
- Kept data consistent with PostgreSQL constraints and transactions, plus a retryable outbox for failed file deletions.

### Open source

- Published Composer packages `saeedhosan/laravel-tenancy` and `saeedhosan/laravel-useful`.

## Education & Certifications

- Software Design and Architecture Specialization, University of Alberta — Completed Apr 2026
- CS50's Introduction to Databases with SQL, Harvard University — Completed Oct 2026

## Not experienced (never claim)

- Terraform / CDK, crypto transactions, MobX, Rust, C, C++
