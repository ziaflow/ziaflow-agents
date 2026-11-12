# Multi-Agent Domain Filtering Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Establish a modular, domain-filtered capability framework across Hermes, Bionic, Antigravity, and ChatGPT that restricts tool, skill, data, and MCP access to strictly bounded functional domains while enabling zero-copy collaboration.

**Architecture:** A centralized Domain Capability Matrix (`domain_matrix.yaml`) acts as the single source of truth for tool, skill, and repository filtering. Engine adapters project these boundaries into Hermes profile configs, Antigravity subagent configurations, Bionic workflow runners, and ChatGPT context prompts. Asynchronous cross-domain handoffs occur exclusively via typed JSON artifacts in `shared/handoffs/`.

**Tech Stack:** YAML, Python 3.11+ (Pydantic / Cerberus / jsonschema for validation), PowerShell / NTFS Junctions, Hermes Gateway CLI, Composio MCP.

---

## File Structure & Responsibilities

| Path | Responsibility |
| :--- | :--- |
| [`shared/plugins/domain_matrix.yaml`](file:///c:/Users/jerem/Agents/shared/plugins/domain_matrix.yaml) | Declarative specification of all 5 domains, their allowed MCPs, autoloaded skills, target repositories, and safety guardrails. |
| [`shared/handoffs/schemas/task_handoff.schema.json`](file:///c:/Users/jerem/Agents/shared/handoffs/schemas/task_handoff.schema.json) | JSON Schema defining the inter-agent handoff contract (task ID, source domain, target domain, artifacts, acceptance criteria). |
| [`scripts/generate_domain_profiles.py`](file:///c:/Users/jerem/Agents/scripts/generate_domain_profiles.py) | Generator script that parses `domain_matrix.yaml` and updates Hermes profile `config.yaml` files and Antigravity subagent manifests. |
| [`scripts/dispatch_domain_agent.py`](file:///c:/Users/jerem/Agents/scripts/dispatch_domain_agent.py) | CLI utility to invoke any agent within a strict domain scope with exact tools and skills loaded. |
| [`tests/test_domain_matrix.py`](file:///c:/Users/jerem/Agents/tests/test_domain_matrix.py) | Pytest suite validating domain boundaries, preventing unauthorized MCP allocations, and asserting zero credential leakage. |

---

## Tasks

### Task 1: Central Domain Matrix Specification

- [ ] Create [`shared/plugins/domain_matrix.yaml`](file:///c:/Users/jerem/Agents/shared/plugins/domain_matrix.yaml) defining the 5 primary domains:
  - `web_engineering`: `astro-wind-zf-test`, MCPs: `playwright`, `github`, `context7`. Skills: `ziaflow-web-dev`, `ponytail`, `technical-seo-audit`.
  - `growth_seo`: GA4, GSC, GTM, Clarity. MCPs: `openseo`, `microsoft-clarity`. Skills: `analytics-growth-monitor`, `seo-audit`.
  - `revenue_crm`: Close CRM, Customer.io, Supabase. MCPs: `composio`, `supabase`. Skills: `close-crm-sync`, `customer-io-journeys`, `lead-pipeline-auditor`.
  - `exec_comms`: Superhuman Go, Superhuman Docs. MCPs: `composio` (Mail/Calendar), Superhuman Docs. Skills: `superhuman-triage`, `superhuman-mail`.
  - `core_sdk`: M365 Agents SDK, agent-plugins. MCPs: `github`. Skills: `agents-sdk-common`, `agents-for-js`, `agents-for-net`, `agents-for-python`.
- [ ] Ensure every domain specifies: `allowed_engines`, `model_tier`, `safety_rules`, and `deliverable_path`.
- [ ] Verify file syntax with YAML parser.

### Task 2: Domain Schema Validator & Test Suite

- [ ] Create `tests/` directory if not present.
- [ ] Write `tests/test_domain_matrix.py` verifying:
  - No domain exposes both database write tools (`supabase`) and untrusted external communications (`composio` unmonitored sends).
  - Triage and comms domains do not have filesystem execution or DB deletion rights.
  - All referenced skill directory paths exist on disk.
- [ ] Run pytest:
  ```powershell
  python -m unittest tests/test_domain_matrix.py
  ```
- [ ] Ensure all assertions pass.

### Task 3: Automated Domain Profile Generator

- [ ] Create [`scripts/generate_domain_profiles.py`](file:///c:/Users/jerem/Agents/scripts/generate_domain_profiles.py) to:
  - Ingest `domain_matrix.yaml`.
  - Compile domain configurations into profile-specific `config.yaml` files inside `ziaflow-hermes/profiles/<profile_name>/config.yaml`.
  - Automatically calculate `agent.disabled_toolsets` and `skills.auto_load` based on the assigned domain.
  - Inject the Composio MCP endpoint only into profiles with explicit authorization.
- [ ] Run generator and verify generated profile configs.

### Task 4: Standardize Typed Handoff Contracts

- [ ] Create [`shared/handoffs/schemas/task_handoff.schema.json`](file:///c:/Users/jerem/Agents/shared/handoffs/schemas/task_handoff.schema.json) with strict validation:
  - `task_id` (string, UUID or issue number)
  - `source_domain` (enum of the 5 domains)
  - `target_domain` (enum of the 5 domains)
  - `priority` (P0, P1, P2)
  - `context_artifacts` (list of file paths in `shared/reports/` or `shared/plans/`)
  - `acceptance_criteria` (array of verifiable strings)
  - `evidence_required` (e.g. exit code 0, test pass log, screenshot path)
- [ ] Create sample handoff tasks in `shared/handoffs/samples/`.

### Task 5: Antigravity & Bionic Domain Dispatcher

- [ ] Create [`scripts/dispatch_domain_agent.py`](file:///c:/Users/jerem/Agents/scripts/dispatch_domain_agent.py):
  - Provides a CLI interface: `python scripts/dispatch_domain_agent.py --domain web_engineering --engine antigravity --task "Audit 404 redirects"`
  - Validates requested action against `domain_matrix.yaml`.
  - Injects strictly scoped environment variables and tool arguments.
- [ ] Add integration test verifying unauthorized engine/tool dispatch is blocked.

### Task 6: End-to-End Fleet Linking & Verification

- [ ] Execute `python scripts/generate_domain_profiles.py`.
- [ ] Run `powershell -ExecutionPolicy Bypass -File scripts/link_hermes_fleet.ps1` to ensure all generated profiles and shared directories reflect across Hermes and Antigravity.
- [ ] Verify using Hermes profile verification:
  ```powershell
  hermes -p web-engineer config get mcp_servers
  hermes -p inbox-superhuman config get mcp_servers
  ```
- [ ] Document final operating workflow in `shared/plans/DOMAIN_FILTERING_RUNBOOK.md`.

