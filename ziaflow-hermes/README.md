# Ziaflow Hermes Multi-Agent Framework

A secure, multi-tier agent orchestration system engineered for **Ziaflow**. Optimized for sub-second local speed, 24/7 mobile access, strict security guardrails, and deep partner integrations with **Superhuman**, **Close CRM**, and **Customer.io**.

## Directory Structure

```
ziaflow-hermes/
├── guardrails/
│   ├── safety_rules.yaml          # Permissions matrix & sensitive action locks
│   └── error_circuit_breaker.py   # Python circuit breaker preventing retry loops
├── profiles/
│   ├── triage/                    # Fast Ollama (qwen3.5:4b) frontline router
│   ├── sales-leads/               # Close CRM & Customer.io pipeline manager
│   ├── inbox-superhuman/          # Superhuman Go & Docs executive email triage
│   └── web-engineer/              # ChatGPT Codex + Supabase + Astro manager
├── skills/
│   ├── close-crm-sync/            # Close CRM API skill
│   ├── customer-io-journeys/      # Customer.io behavioral tracking skill
│   ├── superhuman-triage/         # Superhuman email & knowledge search skill
│   ├── ziaflow-web-dev/           # AstroWind + Supabase web engineering skill
│   └── circuit-breaker/           # Universal retry limit & failure escalation rules
└── scripts/
    └── deploy-profiles.ps1        # Safe installation script for ~/.hermes
```

## Security & Anti-Confusion Architecture

### 1. Hard Isolation Between Profiles
Each profile has its own `config.yaml` and `SOUL.md`:
* **No Agent Cross-Contamination:** The `sales-leads` agent cannot edit website code or modify databases. The `triage` agent cannot send emails or mutate CRM records.
* **Distinct System Prompts:** Agents recognize when a request belongs to another domain and explicitly provide a handoff recommendation rather than attempting actions outside their purview.

### 2. Error Circuit Breaker (Infinite Retry Prevention)
* **The Rule of 2:** Any external tool, API call, or script execution is capped at **2 attempts maximum**.
* **Zero-Retry Failures:** Any HTTP 4xx error (invalid token, bad request, schema mismatch) or missing file path halts immediately.
* **Clean Escalation:** When a circuit trips, execution stops gracefully and outputs a structured failure diagnosis block with the root cause, requesting human guidance.

### 3. Human-In-The-Loop Safety Guardrails
* **Email Safety:** Direct sending is disabled. All emails are saved as drafts in Superhuman Go or displayed for user confirmation.
* **Database Safety:** Destructive SQL commands (`DROP`, `TRUNCATE`) are strictly forbidden.
* **Git Safety:** Direct pushes to `main` are blocked. All changes require feature branches or reviewed diffs.

## Quick Start & Usage

### 1. Deploy Profiles to Hermes
```powershell
pwsh -File c:\Users\jerem\Agents\ziaflow-hermes\scripts\deploy-profiles.ps1
```

### 2. Run Fast Local Triage (Sub-Second Response)
```bash
hermes -p triage --tui
```

### 3. Run Web & Data Engineering with ChatGPT Codex
```bash
hermes -p web-engineer chat -q "Audit recent Supabase migrations and run Playwright tests"
```

### 4. Run Sales & Close CRM Pipeline Review
```bash
hermes -p sales-leads chat -q "Show qualified leads from this week and sync with Customer.io"
```

### Local credential configuration

For Hermes v0.23.5, supply `ZIAFLOW_COMPOSIO_CONSUMER_API_KEY` in the
coordinator process environment or its private Hermes profile `.env` before
enabling its Composio MCP. The Orca sync script requires the same variable in
its process environment and writes the header to Orca's local `mcp.json`.
Keep that generated file private.

For the copywriter and SEO bot dashboards, supply
`HERMES_DASHBOARD_BASIC_AUTH_PASSWORD_HASH` and
`HERMES_DASHBOARD_BASIC_AUTH_SECRET` in each profile's private environment.
Provision both before launching the dashboard so the configured login and
stable signing key are available. Keep per-profile values scoped to the
corresponding profile process.
