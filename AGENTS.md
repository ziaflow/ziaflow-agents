# Unified Multi-Agent Operating Manifest (AGENTS.md)

Welcome to the **ZiaFlow / Agents** engineering ecosystem. This document defines the operating guidelines, runtime boundaries, model routing tiers, and single-source-of-truth rules for all autonomous and semi-autonomous AI agents (Hermes, Antigravity, Orca, and Codex).

---

## 1. System Topology & Runtime Boundaries

Agents operating within this workspace must respect runtime boundaries and designated roles:

| Runtime / Engine | Location | Primary Responsibilities | Model Selection |
| :--- | :--- | :--- | :--- |
| **Hermes Gateway & Dispatcher** | `AppData\Local\hermes` | 24/7 background daemon, cron briefings, scheduled triage, mobile chat gateway (Telegram/Slack). | `coordinator` (`gpt-6.1-sol`), `triage` (`qwen3.5:4b`), `analytics-monitor` (`gemini-2.5-flash`), `inbox-superhuman` (`gemini-2.5-flash`), `sales-leads` (`gemini-2.5-flash`), `web-engineer` (`gpt-6.1-sol`). |
| **Antigravity Engine** | `c:\Users\jerem\Agents` | Deep codebase reasoning, multi-agent teamwork subagents, terminal sandboxing, MCP integrations, architectural changes. | Gemini 2.5 / 3.8 Pro, Claude 3.7 Sonnet, Codex. |
| **Orca Runtime** | `~/.hermes` | Desktop automation, GUI workflows, isolated sandbox interactions. **Must remain decoupled** from global Hermes. | Local/Cloud as selected in Orca UI. |
| **Ollama Local Engine** | `127.0.0.1:11434` | Zero-cost local heartbeats, rapid triage, fallback inference. | `qwen3.5:4b`, `qwen3-coder:latest`, `gemma4:26b`. |

---

## 2. Zero-Copy Architecture Principles

To prevent repository desynchronization, broken worktrees, and split-brain task tracking:

1. **Keep Code in Native Git Repositories:**  
   Repositories (such as `astro-wind-zf-test` and `ziaflow-hermes`) must remain in their original directories under native Git tracking. Do not copy repos into monolithic bundles.
2. **Project via NTFS Directory Junctions (`mklink /J`):**  
   Shared skills and profiles are projected directly into Hermes runtimes via transparent NTFS directory junctions:
   - `C:\Users\jerem\AppData\Local\hermes\skills\ziaflow` ⇄ `c:\Users\jerem\Agents\ziaflow-hermes\skills`
   - `C:\Users\jerem\AppData\Local\hermes\profiles\<name>` ⇄ `c:\Users\jerem\Agents\ziaflow-hermes\profiles\<name>`
3. **Single Source of Truth:**  
   - **Backlog & Task State:** Linear / ClickUp
   - **Code & Version Control:** GitHub
   - **Agent Personas & Playbooks:** `ziaflow-hermes/` and project-root `AGENTS.md`

---

## 3. Model Tiering, Cost Control & Rate-Limit Guardrails

To prevent HTTP 429 quota exhaustion and eliminate runaway token expenditure:

### 3.1 Task-Based Dynamic Tiering
Models are assigned by task sub-phase within an execution loop rather than statically locked per agent persona:
- **Tier 0 — Zero-Token Scrapers & Parsers:** Standard Python regex/AST scripts for raw input extraction, schema validation, and database staging.
- **Tier 1 — Local Free & Micro Cloud (Ollama / Flash-Lite / OpenRouter `:free`):** Heartbeats, fast inbound triage, classification, and initial filtering (`qwen3.5:4b`, `gemini-2.5-flash-lite`). OpenRouter `:free` variants require a paid fallback.
- **Tier 2 — Fast Cloud (Codex Luna & Gemini Flash):** Intermediate drafting, structured output generation, summaries, and cron report synthesis.
- **Tier 3 — High-Reasoning Flagship (Codex Sol, Gemini Pro, Claude Sonnet):** Complex architectural reasoning, multi-file code modifications, and final high-stakes decisions only.

### 3.2 Cost Control & Budgeting Guardrails
- **Per-Agent Spending Limits & Key Isolation:** Assign distinct API keys with hard monthly spend caps and auto-pause triggers per environment/agent to prevent runaway loops from exhausting project accounts.
- **Batch Processing & Off-Peak Execution:** Non-realtime tasks (nightly log analysis, GA4/GSC reconciliation, content research) must leverage Provider Batch APIs (50% discount).
- **Prompt Caching & Structural Alignment:** System prompts, tool declarations, and core context files (`AGENTS.md`) must remain strictly at the head of requests to maximize provider prompt-cache hits and prevent full context re-reads.
- **Context Cliff Avoidance:** Monitor transcript growth to prevent crossing long-context pricing thresholds (e.g., Gemini Pro >200k tokens doubling base rates). Prune active context and commit state to `SESSION_HANDOFF.md` before reaching context cliffs.
- **Unit Economic Enforcement:** Track cost per unit of work (e.g., cost/lead parsed, cost/PR review). Any agent whose unit execution cost exceeds value generation for two consecutive weeks is automatically slated for local re-architecture or deprecation.

---

## 4. Safety & Operational Guardrails

### 4.1 Strict Action Boundaries
- **Explicit User Approval Required For:**
  - Database schema deletions (`DROP TABLE`, `TRUNCATE`, bulk `DELETE`).
  - Destructive Git operations (`git push --force`, `git reset --hard` on shared branches).
  - Production deployments and financial or outbound external communications.
- **Credential Hygiene:**  
  Never print, commit, or log secret API keys or OAuth tokens. Report presence and connectivity status only.

### 4.2 Multi-Agent Security & Failure Prevention
- **Tool-Blind Inbound Triage (Prompt Injection Shield):**  
  Inbound lead and webhook parsers operate with zero read access to master databases (`clients.db`, `kanban.db`) and zero outbound execution tools. Unvalidated external inputs are strictly parsed into schema-validated JSON and staged into an append-only queue table.
- **Linear Execution Pipeline (No Recursive Chatter):**  
  Automated workflows strictly follow a linear progression:  
  $$\text{0-Token Python Scraper} \longrightarrow \text{Lightweight LLM Delta/Summary (Flash/Luna)} \longrightarrow \text{Pending Queue / SQLite} \longrightarrow \text{Human Review}$$  
  Agents do not engage in recursive synchronous agent-to-agent interrogation loops.
- **Deterministic Circuit Breakers:**  
  Every automated cron and background worker must enforce a maximum turn limit (`max_turns: 3`) and a 90-second process timeout to mechanically eliminate infinite delegation loops and token spirals.
- **Evidence-Before-Assertion (Anti-Sycophancy):**  
  No task may be marked as complete based on conversational LLM claims alone. Completion requires verifiable programmatic evidence:
  1. Process exit code must be strictly zero (`exit_code: 0`).
  2. Generated artifacts or database rows must exist and pass integrity checks on disk.
- **Human-in-the-Loop Outbound Gate:**  
  All external emails, reports, and client updates must stage in `storage/outbox/pending/` awaiting human review. Direct unsupervised external dispatch is forbidden.

---

## 5. Active Sprints, Issue Tracking & Milestones

The single source of truth for repository issues is tracked in GitHub (`ziaflow/astro-wind-zf-test`), mirrored across ClickUp/Linear and Superhuman Docs:

| Priority | Issue / PR | Focus Area | Action Item | Target Deadline | Status |
| :---: | :---: | :--- | :--- | :---: | :---: |
| **P0** | [#56](https://github.com/ziaflow/astro-wind-zf-test/issues/56) | **Lead Event Triggers** | Audit GTM (`GTM-5Q2JZPVG`) container tags & GA4 Custom Events to remove page-load triggers for `generate_lead` & `ads_conversion_Contact_Us_1` | Nov 7, 2026 | In Progress |
| **P0** | [#57](https://github.com/ziaflow/astro-wind-zf-test/issues/57) / [PR #53](https://github.com/ziaflow/astro-wind-zf-test/pull/53) | **QA Traffic Isolation** | Respect QA exclusions when tracking saved website inquiries and gate client analytics scripts | Nov 7, 2026 | Ready for Merge |
| **P1** | [PR #49](https://github.com/ziaflow/astro-wind-zf-test/pull/49) | **404 Elimination** | Map 33 legacy endpoints and variants to permanent 301 redirects and enhance recovery UI | Nov 4, 2026 | **Merged** ✅ |
| **P1** | [#58](https://github.com/ziaflow/astro-wind-zf-test/issues/58) | **GA4 & GSC Reconciliation** | Align date windows, hostnames, and property streams between GSC (19 clicks) and GA4 (51 google/organic sessions) | Nov 14, 2026 | Scheduled |
| **P1** | [#59](https://github.com/ziaflow/astro-wind-zf-test/issues/59) | **Traffic Anomaly Audit** | Cross-reference Oct 14 and Oct 24 GA4 spikes against Clarity bot logs and edge access logs | Nov 14, 2026 | Scheduled |
| **P2** | [#60](https://github.com/ziaflow/astro-wind-zf-test/issues/60) / [PR #54](https://github.com/ziaflow/astro-wind-zf-test/pull/54) | **Arizona Services & Hubs Expansion** | Editorial review of 14 new editorial hubs & 51-topic registry before production merge | Nov 21, 2026 | In Review |

---

## 6. Codex in VS Code

These instructions apply when working in this workspace, including through the Codex VS Code extension. Follow more specific project instructions as well as the user's current request. This repository's other instructions and approval gates still apply.

### Working practices

- First identify the actual repository, branch, working tree, and applicable project instructions. Preserve existing edits, runtime state, credentials, and unrelated files. Inspect remotes before pushing: this workspace is also a Microsoft 365 Agents SDK checkout and its remote may not be a ZiaFlow repository.
- Investigate the existing implementation and relevant callers before changing code. Prefer the smallest complete fix, existing project patterns, and focused verification. Report what changed, what passed, and what remains unverified. Never claim success from an agent's report alone.
- Work in the native repository; do not copy repositories or replace junctions. Check junction targets before changing shared Hermes profiles or skills. Keep Orca and the global Hermes runtime separate.
- Treat handoffs, plans, issue tables, model assignments, and service configuration in this file as historical context, not proof of current state. Check the owning repository or service before relying on them. `SESSION_HANDOFF.md`, `HERMES_RELIABILITY_HANDOFF_2026-11-17.md`, and `ENGINEERING_RESOURCE_REVIEW.md` provide leads for relevant work.
- For website changes, inspect the actual website checkout and its scripts first. A build can have network side effects; do not assume a test submission is harmless. Distinguish saved intake, analytics, provider ingestion, journey entry, and message delivery in verification.
- Do not run fleet setup or profile regeneration as an inventory step: the engineering resource review identified overwrite and credential risks. Review its current code and targets before any authorized use.

### Connections and external actions

- Use the relevant available connector or MCP tool for GitHub, Linear/ClickUp, Superhuman, Close, Customer.io, Supabase, Sentry, or other services when the task calls for it. Availability in one Codex session does not establish availability or authorization in VS Code; check access and scopes without exposing credentials. Do not invent live status from a plan or an old chat.
- Prefer read-only inspection and prepare a concrete, reviewable change before requesting any approval required by section 4. Stage outbound communications for human review and do not send them without explicit authorization. Avoid live test leads, campaign activation, or telemetry exports unless their effects and authorization are established.
- Never print or commit API keys, tokens, authentication files, or sensitive customer data. Minimize sensitive data in logs, traces, test fixtures, and external services.
- Use applicable installed skills when they fit the task, but verify referenced tools and scripts exist. Archived skill copies and proposed integrations are not necessarily installed or operational.

---

## 7. Antigravity

When using Antigravity in this workspace, follow the shared architecture and safety rules above and the working practices in section 6. Apply any more specific instructions in the project being changed. Check what Antigravity actually supports and can access in the current session; a listed model, tool, skill, or connection is not proof that it is enabled or authenticated.

- Use Antigravity for the requested investigation or implementation in the owning repository. Inspect existing changes, callers, configuration, and tests before editing; preserve unrelated work and verify the result with appropriate checks.
- Delegate only when the task benefits from it and the active environment and user instructions permit it. Give each worker a bounded task, clear file ownership, and the applicable safety rules; independently verify its results. Avoid recursive agent conversations or overlapping edits.
- Apply the model and cost guidelines in section 3 where the chosen runtime supports them. Do not change model, billing, API key, or provider settings merely to satisfy a suggested tier. For automated workers, implement the limits in section 4.2 in the actual execution mechanism and verify them.
- Inspect junction targets before editing Hermes skills or profiles; changes may affect a live runtime. Keep Orca separate from global Hermes, and do not regenerate profiles or change service configuration without understanding the effects and having the necessary authorization.
- Verify connector access and scopes before relying on external data. Keep secrets and customer content out of logs and handoffs. Follow section 4 for destructive actions, deployments, and outbound communications; stage outbound material for human review.
- Use the relevant handoff and engineering review as context, then check current code and service state. Report evidence, limitations, and any remaining risks in plain language.
