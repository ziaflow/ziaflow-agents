# Ziaflow Agent Execution Playbook: Continuous Web Building & Analytics Monitoring

## 1. What We Currently Have Set Up

In your workspace under [`c:\Users\jerem\Agents\ziaflow-hermes`](file:///c:/Users/jerem/Agents/ziaflow-hermes), we have established a modular, enterprise-grade multi-agent architecture:

### A. Dedicated Agent Profiles
1. **`triage`:** Local Ollama (`qwen3.5:4b`) frontline router responding in < 500ms; handles general Q&A and dispatches tasks.
2. **`web-engineer`:** ChatGPT Codex (`gpt-6.1-sol`) dedicated to `c:\Users\jerem\astro-wind-zf-test` (AstroWind, Tailwind, Supabase, Playwright).
3. **`analytics-monitor`:** Google Gemini 2.5 Flash agent operating as a read-only watchdog over SEO rankings, traffic, form conversions, and Core Web Vitals.
4. **`sales-leads`:** Ingests contact inquiries, updates Close CRM pipelines, and enriches Customer.io customer journeys.
5. **`inbox-superhuman`:** Triages VIP emails via Superhuman Go and grounds answers using Superhuman Docs with zero direct-send risks.

### B. Core Safeguards & Memory
* **Curated Memory ([`MEMORY.md`](file:///c:/Users/jerem/Agents/ziaflow-hermes/memory/MEMORY.md)):** Context on Ziaflow, your partners, and rules without token bloat or memory hallucinations.
* **Circuit Breaker ([`error_circuit_breaker.py`](file:///c:/Users/jerem/Agents/ziaflow-hermes/guardrails/error_circuit_breaker.py)):** Hard limit of 2 retries on failures to prevent API loops and runaway costs.
* **Security Matrix ([`safety_rules.yaml`](file:///c:/Users/jerem/Agents/ziaflow-hermes/guardrails/safety_rules.yaml)):** Prevents destructive SQL, blocks direct git pushes to `main`, and enforces human-in-the-loop review on email/CRM actions.
* **Cloud 24/7 Deployment ([`GCP_SETUP_GUIDE.md`](file:///c:/Users/jerem/Agents/ziaflow-hermes/cloud/GCP_SETUP_GUIDE.md)):** Automated scripts to host the Telegram Gateway on a 100% free Google Cloud `e2-micro` VM.

---

## 2. How to Maximize Agents to Continuously Build the Website

To achieve maximum engineering velocity while avoiding regressions:

### Strategy 1: Autonomous Branch-Based Development
Instead of manually writing components line-by-line, task `web-engineer` with feature sprints:
```bash
hermes -p web-engineer chat -q "Create a new feature branch 'feature/interactive-roi-calculator'. Build a responsive Tailwind component in src/components/widgets/ROICalculator.astro, add it to the pricing page, and write a Playwright test verifying calculation outputs."
```
* **Why this works:** The agent builds the code, runs `npm run check`, runs Playwright, and opens a clean PR or Git diff for your review. Main stays protected.

### Strategy 2: Pre-Commit Automated Quality Gates
Use the `web-engineer` agent to enforce zero-defect deployments before pushing to Vercel:
```bash
hermes -p web-engineer chat -q "Run full build check, test contact form endpoint (/api/contact.ts) with mock payload, verify zero TypeScript errors, and check broken links."
```

### Strategy 3: Database & Backend Evolution (Supabase)
When adding new data entities or lead columns:
```bash
hermes -p web-engineer chat -q "Draft a declarative Supabase migration in supabase/migrations/ to track lead referral source and UTM tags, with strict Row-Level Security (RLS) enabled."
```

---

## 3. How to Maximize Continuous Analytics & SEO Monitoring

### Strategy 1: Automated 6-Hour Scheduled Audits (`hermes cron`)
The `analytics-monitor` profile is pre-configured with a scheduled cron trigger (`interval: 6h`):
1. **Search Rankings & Queries:** Inspects Search Console impressions, click trends, and identifies high-intent search queries where Ziaflow ranks on page 2 (prime candidates for new content).
2. **Funnel Velocity:** Checks `/api/contact.ts` submissions and verifies that every submission successfully reached Close CRM without webhook drop-offs.
3. **Core Web Vitals & Uptime:** Verifies that mobile lighthouse scores and page response times stay within high-converting thresholds.

To trigger an on-demand audit anytime:
```bash
hermes -p analytics-monitor chat -q "Run full performance audit: check broken links, analyze top search queries, and confirm contact form sync health."
```

### Strategy 2: Closed-Loop "Audit-to-Fix" Workflow
Bridge `analytics-monitor` with `web-engineer` automatically:
1. `analytics-monitor` detects an SEO gap or broken link on mobile viewports.
2. It outputs an exact issue diagnostic:
   > *"Warning: `/pricing` meta description is missing, and mobile viewport overflows on 375px screens."*
3. `web-engineer` takes the diagnostic and implements the code fix in `c:\Users\jerem\astro-wind-zf-test`.
4. Playwright verifies the fix and commits the patch.

### Strategy 3: Real-Time Telegram Alerts on Mobile
When running on your free GCP VM (or local gateway), you receive instant notifications on your phone only when meaningful events happen:
* 🟢 *New high-intent lead captured and synced to Close CRM.*
* 🔴 *Form submission error or 404 spike detected.*
* 📈 *Weekly SEO & traffic progress summary.*

### Strategy 4: Sentry Error Observability Integration
With Sentry instrumented in `c:\Users\jerem\astro-wind-zf-test` (`sentry.server.config.js` and `sentry-test.astro`), configure `analytics-monitor` to periodically query the Sentry Issues API:
1. Detect unhandled 500 runtime exceptions, API routing failures, or client hydration crashes post-deployment.
2. Filter out noisy bot crawl attempts and prioritize customer-facing production errors.
3. Automatically escalate actionable stack traces to `web-engineer` for rapid patching.

### Strategy 5: Read-Only Scoping & RLS Governance (Supabase)
To strictly adhere to Section 4.1 of `AGENTS.md`:
* The credentials and tokens provided to background monitoring profiles (`analytics-monitor`) are restricted to **read-only RLS roles** (`anon` or a scoped `monitoring_readonly` role).
* Service-role keys with write/mutation access are reserved exclusively for authenticated backend endpoints (`/api/contact.ts`) and verified CLI migration scripts.


---

## 4. Daily Execution Cheat-Sheet

| Objective | Command | Engine Used |
| :--- | :--- | :--- |
| **Instant Chat / Quick Q&A** | `hermes -p triage --tui` | Ollama `qwen3.5:4b` (Sub-second local) |
| **Build Web Feature / Fix Bug** | `hermes -p web-engineer chat -q "<task>"` | ChatGPT Codex (`gpt-6.1-sol`) |
| **Run Playwright & Build QA** | `hermes -p web-engineer chat -q "Run build and test suite"` | Codex + Playwright |
| **Audit SEO & Conversion Health** | `hermes -p analytics-monitor chat -q "Audit site metrics"` | Gemini 2.5 Flash |
| **Review Close Leads & Pipeline** | `hermes -p sales-leads chat -q "Show weekly pipeline"` | Gemini + Close CRM API |
| **Executive Email Triage** | `hermes -p inbox-superhuman chat -q "Triage VIP emails"` | Gemini + Superhuman Go/Docs |
| **Start 24/7 Telegram Gateway** | `systemctl start hermes-gateway` (on GCP) | Hybrid Cloud Gateway |
