# Ziaflow Ecosystem Core Memory & Operating Manifest

## 1. Organization & Leadership
- **Principal:** Jeremy
- **Company:** Ziaflow (Digital engineering, automation, custom websites, and operational systems).

## 2. Preferred Technology Stack & Toolchain (Single Source of Truth)
- **CRM:** Close
- **Data & Backend:** Supabase (PostgreSQL, Declarative Migrations, Row-Level Security)
- **Hosting & Deployments:** Vercel
- **Project Tracking & Backlog:** Linear
- **Code & Version Control:** GitHub
- **Accounting & Bookkeeping:** QuickBooks
- **Payments & Processing:** Square
- **Website Framework:** Astro (AstroWind, Tailwind CSS, TypeScript)
- **Writing & Copy:** Grammarly
- **Documents & Knowledge Base:** Superhuman Docs
- **Email Clients & Protocols:** Superhuman Mail, Outlook, Thunderbird
- **Team Messaging:** Slack
- **Agents & Runtimes:** Superhuman Go, Orca, Hermes, Antigravity
- **Editors & Browsers:** VS Code, Sublime Text, Chrome, Firefox

## 3. Communication & Operational Preferences
- **Tone:** Direct, concise, technical, professional, zero conversational fluff.
- **Format:** GitHub-style markdown, structured code blocks, clear file links.
- **Security Guardrails:**
  - STRICT: Never auto-send external emails or dispatch live invoices without explicit confirmation.
  - STRICT: Never execute destructive database queries (`DROP TABLE`, `TRUNCATE`, bulk deletes).
  - STRICT: Never push directly to `main` on GitHub; use atomic feature branches and pull requests.
- **Circuit Breaker:** Maximum 2 retries on failed tool/API calls. Halt immediately on hard errors (HTTP 4xx, file missing) and report root cause.

## 4. Multi-Agent Domain Matrix
- `triage`: Fast frontline router, daily chat, sub-second responses (Local Ollama `qwen3.5:4b`).
- `web-engineer` / `antigravity`: Full-stack engineering in `astro-wind-zf-test` (Astro, Tailwind, Supabase, Vercel, Playwright, GitHub).
- `project-manager`: Sprint tracking, roadmaps, backlog prioritization (Linear, GitHub).
- `sales-leads`: Inbound lead qualification, deal pipeline, and contact syncing (Close CRM).
- `inbox-superhuman`: Executive email triage, drafting, and company knowledge retrieval (Superhuman Mail, Superhuman Docs, Outlook).
- `finance-billing`: Invoices, bookkeeping, revenue tracking, and payment requests (Square, QuickBooks).
- `analytics-monitor`: Continuous website traffic, SEO positions, and conversion telemetry (Vercel, GA4, GSC, OpenSEO).

## 5. Unified Shared Knowledge & Data Repository (`ziaflow-hermes/data/`)
All agents must query and cite this central repository rather than guessing:
- **SEO & Search Console Data:** `data/seo/gsc-daily-2026-08-04_2026-11-03.csv`, `data/seo/gsc-summary-2026-08-04_2026-11-03.json`, `data/seo/gsc-top-queries-2026-10-07_2026-11-03.json`, `data/seo/clarity-telemetry-audit.md`
- **Marketing Intelligence:** `data/marketing/marketing-intelligence.md` (Striking distance targets, regional Phoenix/Arizona priorities, content roadmap)
- **Sales Playbook:** `data/sales/sales-pipeline-playbook.md` (Close CRM stages, deal sizing, lead progression rules)
- **Measurement & Governance:** `data/analytics/measurement-model.md` (GTM container `GTM-5Q2JZPVG`, QA mode filtering, conversion triggers)

## 6. Context Management & Session Handoff Protocol
- **Permanent Rule:** Whenever concluding long sessions, preparing for `/new`, or when context grows heavy, always compact state and discoveries into `SESSION_HANDOFF.md` at the project root (`c:\Users\jerem\Agents\SESSION_HANDOFF.md`).
- **Standard 4-Part Structure (`session-handoff` skill):**
  1. **Accomplished & Discovered:** Programmatic verification of all work done, data found, and issues resolved.
  2. **Current Architecture & Configuration:** Active topology, configuration settings, and data sources.
  3. **Immediate Next Steps:** Ordered, concrete priorities with file pointers.
  4. **Quick-Resume Prompt:** Copy-pasteable prompt to kick off the next session seamlessly.
- **Session Startup Rule:** On new sessions or context resets, immediately read `SESSION_HANDOFF.md` to resume continuous execution.


