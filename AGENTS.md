# Unified Multi-Agent Operating Manifest (AGENTS.md)

Welcome to the **ZiaFlow / Agents** engineering ecosystem. This document defines the operating guidelines, runtime boundaries, model routing tiers, and single-source-of-truth rules for all autonomous and semi-autonomous AI agents (Hermes, Antigravity, Orca, and Codex).

---

## 1. System Topology & Runtime Boundaries

Agents operating within this workspace must respect runtime boundaries and designated roles:

| Runtime / Engine | Location | Primary Responsibilities | Model Selection |
| :--- | :--- | :--- | :--- |
| **Cloud Hermes Gateway (Production)** | GCP `hermes-gateway` (`34.70.205.142`, `/root/.hermes`) | 24/7 background daemon, cron briefings, scheduled triage, mobile chat gateway (Telegram/Slack). Multiplexes 10 live profiles: `coordinator` (Lead Orchestrator), `web-engineer`, `copywriter`, `finance-billing`, `project-manager`, `seo-bot`, `sales-leads`, `inbox-superhuman`, `analytics-monitor`, `triage`. | Tier 1-3 models (Codex Sol/Luna, Gemini 3.8 Flash/Pro, Ollama). |
| **Hermes Gateway (Local Daemon)** | `AppData\Local\hermes` | Interactive daytime assistant at the laptop, real-time command dispatch, profile staging. | Mirror of `ziaflow-agents\ziaflow-hermes\profiles\` via NTFS Directory Junctions. |
| **Antigravity Engine** | `c:\Users\jerem\Agents` | Deep codebase reasoning, multi-agent teamwork subagents, terminal sandboxing, MCP integrations (`hermes-fleet`), architectural changes. | Gemini 3.8 Pro, Claude 3.7 Sonnet, Codex. |
| **Orca Runtime** | `~/.hermes` | Desktop automation, GUI workflows, isolated sandbox interactions. **Must remain decoupled** from global Hermes. | Local/Cloud as selected in Orca UI. |
| **Ollama Local Engine** | `127.0.0.1:11434` | Zero-cost local heartbeats, rapid triage, fallback inference. | `qwen3.5:4b`, `qwen3-coder:latest`, `gemma4:26b`. |

---

## 2. Zero-Copy Architecture Principles

To prevent repository desynchronization, broken worktrees, and split-brain task tracking:

1. **Keep Code in Native Git Repositories:**  
   Repositories (such as `astro-wind-zf-test` and `ziaflow-hermes`) must remain in their original directories under native Git tracking. Do not copy repos into monolithic bundles.
   - **Canonical Upstream Repository:** `C:\Users\jerem\ziaflow-agents` is the single authoritative source of truth for all Ziaflow agent profiles, skills, knowledge data, and playbooks.
   - **Secondary Engineering Workspace:** `C:\Users\jerem\Agents` serves as an active engineering integration, tool-testing, and subagent reference workspace.
2. **Project via NTFS Directory Junctions (`mklink /J`):**  
   Shared skills and profiles are projected directly into runtimes via transparent NTFS directory junctions:
   - `C:\Users\jerem\AppData\Local\hermes\skills\ziaflow` ⇄ `C:\Users\jerem\ziaflow-agents\ziaflow-hermes\skills`
   - `C:\Users\jerem\AppData\Local\hermes\profiles\<name>` ⇄ `C:\Users\jerem\ziaflow-agents\ziaflow-hermes\profiles\<name>`
   - `C:\Users\jerem\Agents\.agents\skills` ⇄ `C:\Users\jerem\ziaflow-agents\ziaflow-hermes\skills`
3. **Single Source of Truth:**  
   - **Backlog & Task State:**  
     - **Linear (Primary Engineering Backlog):** Git-linked sprint cycles, PR references, bug fixes, and Vercel deploy tasks.  
     - **ClickUp (Business Ops & Roadmap):** Client deliverables, launch milestones, strategy, and executive roadmaps. (Sync is strictly unidirectional: Linear $\rightarrow$ ClickUp).
   - **Code & Version Control:** GitHub
   - **Agent Personas & Playbooks:** `ziaflow-agents/ziaflow-hermes/` and project-root `AGENTS.md`
   - **Shared Knowledge & Intelligence:** `ziaflow-agents/ziaflow-hermes/data/` (SEO, marketing, sales, and analytics benchmarks)

---

## 3. Model Tiering & Rate-Limit Guardrails

To prevent HTTP 429 quota exhaustion on OpenAI Codex:

- **Tier 1 — Local Free (Ollama):**  
  Used by default for daemon heartbeats, status checks, and the `triage` profile (`qwen3.5:4b`). Zero token cost and immune to cloud rate limits.
- **Tier 2 — Fast Cloud (Codex Luna & Gemini Flash):**  
  Used for scheduled crons (Morning Briefing, Workday Reminder, Evening Wind-Down) and auxiliary operations (compression, title generation, memory flushes, web extraction).
- **Tier 3 — High-Reasoning Flagship (Codex Sol & Gemini Pro):**  
  Reserved exclusively for complex planning, multi-file code refactoring, and senior architectural review.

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
