# Target Companies

Product companies with backend, API, platform, infrastructure, or SaaS engineering work. `/job-search companies` checks every row; a normal `/job-search` run checks them as one source.

This is a research shortlist, not a claim that a company has an opening or hires from Bangladesh. Every opening must still pass the Location Rule and the open check.

## How to check each type

- `ashby`: `https://api.ashbyhq.com/posting-api/job-board/[slug]?includeCompensation=true`
- `lever`: `https://api.lever.co/v0/postings/[slug]?mode=json`
- `greenhouse`: `https://boards-api.greenhouse.io/v1/boards/[slug]/jobs?content=true`
- `page`: no public job API found. Read the careers URL (WebFetch, then browser) and follow links to individual postings.
- `unconfirmed`: careers page not found yet. Run one web search `"[company]" careers backend engineer`. If an official page turns up, tell the user so this file can be updated. Otherwise skip.

To find a slug, open a job link on the careers page: `jobs.ashbyhq.com/[slug]`, `jobs.lever.co/[slug]`, `boards.greenhouse.io/[slug]` or `job-boards.greenhouse.io/[slug]`.

## Target roles

- Backend Engineer / Backend Software Engineer
- PHP / Laravel Engineer
- Product Engineer (backend-focused)
- Full-Stack Engineer only when the role is strongly backend-focused

## Primary

| Company | Product | Type | Slug / Careers |
|---|---|---|---|
| Hostinger | Hosting and web products | ashby | hostinger |
| Resend | Email APIs | ashby | resend |
| Trigger.dev | Background jobs and workflows | ashby | triggerdev |
| PostHog | Product analytics | ashby | posthog |
| Supabase | Postgres developer platform | ashby | supabase |
| Sentry | Error tracking and monitoring | ashby | sentry |
| n8n | Workflow automation | ashby | n8n |
| Inngest | Durable background jobs | ashby | inngest |
| Appwrite | Backend platform and APIs | page | https://appwrite.careers |
| Strapi | Headless CMS | page | https://strapi.io/careers |
| Directus | Data platform and APIs | page | https://directus.io/careers/ |
| Medusa | Commerce infrastructure | page | https://medusajs.com/careers |
| Cal.com | Scheduling and integrations | page | https://cal.com/jobs |
| Meilisearch | Search engine and APIs | page | https://www.meilisearch.com/careers |
| Pipedream | API integrations and workflows | page | https://pipedream.com/careers |

## Secondary

| Company | Product | Type | Slug / Careers |
|---|---|---|---|
| Clerk | Authentication | ashby | clerk |
| WorkOS | Enterprise auth APIs | ashby | workos |
| Infisical | Secrets management | ashby | infisical |
| Twenty | Open-source CRM | ashby | twenty |
| Railway | Cloud app deployment | ashby | railway |
| Render | Cloud hosting | ashby | render |
| Neon | Serverless Postgres | ashby | neon |
| Temporal | Durable workflows | ashby | temporal |
| lemlist | Sales engagement SaaS | ashby | lemlist |
| Socket | Supply-chain security | ashby | socket |
| Oneleet | Security and compliance | ashby | oneleet |
| ClickHouse | Analytics database | ashby | clickhouse |
| VRChat | Social VR platform | lever | vrchat |
| Omnisend | Email marketing SaaS | lever | omnisend |
| Grafana Labs | Observability | greenhouse | grafanalabs |
| Algolia | Search APIs | greenhouse | algolia |
| Fivetran | Data integration | greenhouse | fivetran |
| Prisma | TypeScript ORM | page | https://www.prisma.io/careers |
| Fly.io | App hosting | page | https://fly.io/jobs/ |
| Better Stack | Observability and incidents | page | https://betterstack.com/careers |
| CloudTalk | Business calling software | page | https://www.cloudtalk.io/careers/ |
| beehiiv | Newsletter platform | unconfirmed | - |
| Flagright | AML and fraud APIs | unconfirmed | - |
| OpenReplay | Session replay | unconfirmed | - |
| EmailOctopus | Email marketing SaaS | unconfirmed | - |
| Vacation Tracker | Leave management | unconfirmed | - |

## Bangladesh-based (onsite or local remote)

| Company | Product | Type | Slug / Careers |
|---|---|---|---|
| Pathao | Consumer tech and logistics | page | https://careers.pathao.com/ |
| Bikroy | Classifieds marketplace | page | https://www.facebook.com/BikroyCareers/ |
| Therap (BD) | Case management software | page | https://therapbd.com/ |
| REVE Systems | VoIP and telecom software | page | https://www.revesoft.com/career |

## Screening rule

Apply only when the opening is full-time, matches the backend role scope, does not require a degree, and explicitly accepts applicants in Bangladesh (or is onsite in Bangladesh). A careers page alone does not establish eligibility.
