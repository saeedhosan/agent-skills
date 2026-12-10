# Saeed Hosan — Backend Engineer | PHP, Laravel, Node.js

Dhaka, Bangladesh (Remote) | saeedhosansh@gmail.com | linkedin.com/in/saeedhosan | github.com/saeedhosan

## Summary

Backend Engineer with 5+ years of experience building SaaS, e-commerce, and multi-tenant applications. Specializes in authentication and authorization, tenant data isolation, asynchronous processing, and optimizing database performance. Experienced in integrating AI workflows, solving production issues, and owning systems from architecture and design through production deployment.

## Technical Skills

- Languages: PHP, SQL, JavaScript, TypeScript
- Backend: Laravel, Node.js, Fastify, RESTful APIs, Queues
- Architecture: Multi-tenancy, Authentication & RBAC, Caching, Asynchronous, Event-Driven Architecture
- Databases: MySQL, PostgreSQL, Redis, Query Optimization
- Cloud & DevOps: AWS (S3, EC2), Docker, Linux, GitHub Actions, CI/CD
- Testing & Quality: PHPUnit, Pest, PHPStan, Vitest, Playwright
- APIs & Integrations: Firebase, Webhooks, Twilio, NinjaOne, Tabby, Tamara
- AI & Developer Tools: OpenAI Realtime API, LLM Integration, Voice AI, Codex, Claude Code
- Frontend (secondary): React.js, Next.js, TypeScript, Tailwind CSS

## Professional Experience

### Software Developer (Contract), Bright — Nov 2024 – Jun 2026 | Remote (USA)

- Reduced wait time during AI voice campaigns by moving long-running tasks to asynchronous queues, keeping APIs responsive and enabling real-time call-status updates; built voice automation with Node.js, Fastify, and OpenAI Realtime, and integrated NinjaOne APIs for company-scoped ticket management.
- Improved AI voice campaign database query performance from ~850ms to ~150ms by optimizing slow query paths across AI campaign datasets using EXPLAIN analysis and composite indexes.
- Strengthened authentication security by implementing a hybrid Firebase and Laravel system with event-driven user synchronization while supporting multi-factor authenticators and role-based access control.
- Prevented cross-tenant data access by implementing middleware-based tenant isolation and a custom cache driver that automatically scopes cache operations to the active tenant.

### Full-Stack Developer (Contract), Etihadsouq — May 2024 – Oct 2024 | Remote (UAE)

- Increased orders by over 30% within 3 months of launch by building an end-to-end e-commerce platform (Next.js storefront + Laravel backend), collaborating with stakeholders through production deployment.
- Expanded checkout flexibility by integrating UAE payment methods Tabby, Tamara, and Cash on Delivery, with webhook handling, payment verification, and failure recovery.
- Restored consistent order and payment processing by diagnosing a production payment state mismatch, fixing session-based order tracking, and improving webhook handling and database transaction management.
- Prevented duplicate product SKUs and improved catalog search efficiency through attribute-based SKU generation, unique database constraints, and indexed search and filtering queries.

### Software Developer (Freelance), Fiverr — Jun 2021 – Apr 2024 | Remote

- Built the backend system for a watch inventory platform on top of a client-supplied React UI, designing the database schema and architecture to handle ~80k records and shipping it through CI/CD deployment.
- Kept catalog browsing fast across those watches by adding indexes on frequently filtered columns, plus filtering and pagination.
- Let users keep adding watches instead of waiting by moving AI descriptions and marketplace sync into queued background jobs, with real-time WebSocket status updates and logged failure reasons.
- Cut manual campaign work by building a custom Laravel backend that uses Twilio APIs and webhooks to automate marketing campaigns, and worked directly with a technical client through production delivery.

## Projects

### Sendocs, Secure Document Collection SaaS — Oct 2026 – Present

Stack: Laravel 13, PHP 8.4, React, TypeScript, PostgreSQL, Docker. Links: github.com/saeedhosan/sendocs | sendocs.saeedhosan.com

- Built an account-free document collection workflow (Laravel API + React UI) that replaces scattered email attachments with secure, trackable upload links, allowing clients to submit files without creating accounts.
- Protected client documents and access by using hashed, expiring magic-link tokens, validated private uploads, and short-lived signed download URLs.
- Improved data consistency and recovery by enforcing PostgreSQL constraints and transactions, with a retryable outbox for failed file deletions.

## Education & Certifications

- Software Design and Architecture Specialization, University of Alberta — Completed Apr 2026
- CS50's Introduction to Databases with SQL, Harvard University — Completed Oct 2026
