# Session Handoff & Discovery Summary

## Priority checkpoint — 2026-11-21: Hermes first

- User direction: preserve unfinished work across branches and bots; focus next on completing the Hermes bot setup, adding other agents later. Do not interpret this as authorization to activate, reconfigure, stop, or delete other agents, or to commit or push their work.
- This is a **handoff, not a backup or Git checkpoint**. Existing staged, unstaged, untracked, ignored, and runtime data remain where they were. No commits, stashes, pushes, or profile changes were made. Scratch worktrees can be pruned; move or back them up only after identifying their contents and obtaining an appropriate scope.
- `C:/Users/jerem/Agents`: `main`, ahead 4/behind 146, dirty; its origin is Microsoft Agents, not Ziaflow. Preserve existing edits and untracked handoffs. Other local branch: `ziaflow-fleet`.
- `C:/Users/jerem/ziaflow-agents`: `main` dirty with agent, profile, dispatcher and documentation changes. Worktrees: `codex/dispatcher-queue-safety` dirty, `codex/privacy-safe-tests` dirty, `codex/observability` clean. Other branches include `fix/team-dispatch-guards` and `sentry-logging-local`. Preserve each independently; do not assume their overlapping edits are interchangeable. See that repository's `SESSION_HANDOFF.md` for detailed earlier checkpoints.
- `C:/Users/jerem/AppData/Local/hermes/hermes-agent`: `codex/hermes-reliability-guards` has staged startup-fix code and tests. Preserve staging. `C:/Users/jerem/astro-wind-zf-test`: `codex/production-recovery` has uncommitted booking/site changes and untracked tests/report; another worktree exists at `C:/Users/jerem/.codex/worktrees/36a1/astro-wind-zf-test` but its status was not inspected. The previously recorded scratch lead-tracking worktree was not present at its recorded path; remote branch history may still exist, but was not checked now.
- `hermes profile list` reports default, analytics-monitor, coordinator, seo-bot and web-engineer gateways running. That listing is not proof their tasks are complete, nor does it establish all bots or external/cloud activity. Orca is separate and its monitoring investigation remains incomplete below.
- Next session: establish the requested definition of a fully set-up Hermes bot; inventory the active default profile and its actual capabilities read-only, then prioritize and verify a minimal setup without activating other agents. Recheck live status and relevant project instructions; older entries below are historical, not current authority. Respect approvals, credential hygiene, outbound review, and the existing runtime boundaries.

## Current handoff — Orca monitoring and project access (2026-11-20)

- **User goal:** make Orca able to see agents and projects and monitor their progress without duplicating other agents' work. This remains **incomplete**. Orca's last project-insights turn exhausted its output-token budget and reported two failed tool calls; their exact errors and effective reasoning settings have not been diagnosed.
- **Verified from this Hermes session, not Orca:** authenticated read-only Linear project listing returned five projects; GitHub returned open pull requests from `ziaflow/astro-wind-zf-test`. The Orca agent's assertion that all 50 connectors were disconnected is unverified, and this session's connections do not establish Orca's access.
- **Investigation leads, not yet independently verified:** Orca is installed at `C:/Users/jerem/AppData/Local/Programs/orca` and its CLI advertises agent, terminal, worktree, project, repository, orchestration and historical search commands. Test their supported read-only usage and actual permissions from an Orca task. Distinguish currently running agents from historical sessions and tracker state. Orca home `C:/Users/jerem/.hermes` and global Hermes home `C:/Users/jerem/AppData/Local/hermes` use separate stores; do not merge them or copy credentials.
- **Next:** inspect the failed Orca turn and its tool errors without exposing secrets; determine supported model/reasoning/output settings and retry an appropriately bounded task; test Orca-native agent/project inventory, then verify Linear and GitHub read-only access from Orca itself. Build only the smallest scoped integration needed. Avoid granting broad write permissions or changing authentication blindly. Previous investigation also flagged an Orca runtime token for supported rotation/revocation; verify details without revealing it.
- **Working tree:** `C:/Users/jerem/AppData/Local/hermes/hermes-agent` branch `codex/hermes-reliability-guards` has staged changes in `hermes_cli/version_info.py` and `tests/hermes_cli/test_version_info.py`; preserve them. `C:/Users/jerem/Agents` is dirty with unrelated changes and this handoff. No commit, push, stash, or runtime configuration changes made in this monitoring investigation.
- **Startup fix is narrower than the overall goal:** earlier direct ACP and actual Orca responses established that Hermes could start and reply, not that monitoring or connections work reliably. Prior test-suite setup failed downloading pinned uv; check current test state rather than assuming coverage.

## Earlier handoff — Orca ↔ Hermes ACP startup fix (2026-11-20)

- **Symptom fixed:** Orca showed blank "Sending…" / "Hermes never finished starting, so Orca stopped it." Root cause: inside the ACP-spawned Hermes child on Windows, `subprocess.run(..., capture_output=True)` for `git rev-parse HEAD` in `hermes_cli/version_info.py` blocked reading inherited pipe handles (git itself exits in ~0.04 s standalone; no child process alive at hang time).
- **Fix applied (UNCOMMITTED):** `C:/Users/jerem/AppData/Local/hermes/hermes-agent/hermes_cli/version_info.py` on branch `codex/hermes-reliability-guards` — `_run_git` on win32 now captures stdout into a `tempfile.TemporaryFile` with stderr=DEVNULL, keeping the 3 s timeout. Shared runtime: affects all Hermes processes using this install. Lesson recorded in hermes-agent skill `references/windows-quirks.md`.
- **Verified:** full ACP roundtrip under `HERMES_HOME=C:/Users/jerem/.hermes` (initialize ~3–5 s, session/new ~5.4 s, prompt reply "OK.", end_turn), plus real Orca session `local-641a959d…` ("Test orca hermes connection") in `~/.hermes/state.db`: model `qwen3.5:4b` via ollama-launch, 10 messages, 4 tool calls, assistant reply present. Git success/failure/timeout unit checks passed.
- **Not done:** repo test suite (`scripts/run_tests.sh`) blocked — env setup failed downloading pinned uv 0.13.5 (curl error 23); pytest absent from shell python. Fix is uncommitted; commit/regression test pending. Orca-side MCP setup the agent attempted (`orca-cli` install/authorize) errored — not a catalog entry; separate task, not the startup bug.
- Diagnostics live in `C:/Users/jerem/AppData/Local/hermes/cache/scratch/orca_acp_roundtrip.py` (reusable ACP probe) and `orca_acp_traced.py` (faulthandler wrapper).

## Current handoff — website lead tracking, Customer.io, and observability (2026-11-17)

### Git and deployment

- Website repository: `https://github.com/ziaflow/astro-wind-zf-test`; isolated worktree `C:/Users/jerem/AppData/Local/hermes/cache/scratch/lead-tracking-eligibility`, branch `fix/lead-tracking-eligibility`.
- Branch is clean and its remote head was verified at `d30c54f87b37db698d9d1d7e33892ad1668a73ff` (`test: cover Customer.io intake delivery`). Earlier functional commit: `936aff6d129271677392b96908861677445c23b5` (`fix: gate lead analytics on eligible receipts`). Both were pushed to GitHub; no production deployment is recorded.
- Earlier preview `dpl_HiCULoRbDf6Texbt6SygX7VJse7D` was READY for `936aff6`, not verified for `d30c54f`; unauthenticated access required Vercel SSO. Verify the exact commit and target before any promotion. Avoid `npm run build` without reviewing its network-capable IndexNow postbuild.
- Preserve the unrelated dirty original website checkout and dirty agent repositories. Do not commit or push their changes wholesale. The `C:/Users/jerem/Agents` repository has `origin` pointing to `microsoft/Agents`, not Ziaflow; inspect the target before any push.

### Website changes and verification

- The branch gates lead analytics on eligible, newly persisted non-test receipts and production hostnames, isolates analytics exceptions, and removes message, phone and query-string data from revised Customer.io form-event properties. The generic Web3Forms path remains available and emits `contact_form_submitted_unverified`, not the canonical `form_submit` event. See the branch's `docs/lead-analytics-reliability.md` and `docs/form-intake-recovery.md`.
- `tests/customerio-delivery.test.mjs` adds mocked Pipeline/receipt delivery tests; documentation and the contact API campaign comment were corrected. These tests do not establish live ingestion or inbox delivery.
- Previously recorded checks: 94 targeted tests passed and `git diff --check && npm run check:astro` exited 0 before the later test/docs commit; a later seven-file targeted run reported 34 tests passed and `git diff --check` passed. Rerun relevant checks against the exact promotion commit. Offline checks do not prove browser behavior, provider ingestion, or delivery. Receipt-recovery analytics can be missed; exactly-once tracking is not established.
- An earlier production honeypot request returned HTTP 200 with a generic success response; this alone does not prove persistence, analytics, or delivery. Do not send a real test lead without agreeing its bounded effects, since it can create records or trigger communications.

### Customer.io priority and outstanding decisions

- Environment `211168`, campaign `3` (**Website Lead – Welcome & Sales Pipeline**) is running on `form_submit`. Its welcome and internal-alert actions were last observed off and were not changed. Source `183140` was observed receiving events and connected to an enabled Journeys destination; aggregate source events and journey starts are not evidence that a specific lead was associated with a profile or messaged.
- A separate running **Client Intake Webhook** campaign has automatic confirmation and internal-alert actions with delivery records. Whether the same submissions reach both campaigns is not established. Campaign 3's alert expects message and page URL fields that may be absent. Do not enable actions until routing, recipient/sender, content and duplicate-notification effects are checked; user approval was conditional on those safety checks.
- Customer.io returned 403 missing `configure` OAuth scope when inspecting sending identities and webhook configurations. Reauthorize the Composio connection with the necessary scope, inspect exact target configuration and delivery overlap, and read back any authorized change. Zero scheduled campaign profiles did not establish all activation side effects.
- The live contact page was previously observed posting to `/api/contact`; inventory other deployed forms before changing generic-form routing. A reviewer suggested defaulting the generic form to the server endpoint, but this is unimplemented and requires checking server configuration, receipt persistence, field compatibility, retry behavior, and webhook/Pipelines overlap. Do not manufacture a browser-side `form_submit` as a substitute for server receipt.
- Separate evidence stages: form submission, persisted receipt, provider ingestion, profile association, journey entry, and message delivery. Reconcile any uncertain dispatch before retrying to avoid duplicate communications.

### Sentry and LangChain review — deferred by user

- Read-only Sentry review found [ZIAFLOW-AGENTS-7](https://ziaflow.sentry.io/issues/ZIAFLOW-AGENTS-7), 28 recorded occurrences of a Gemini credential-related cron failure, most recent 2026-11-17, on a Linux gateway. Identify the job and intended provider before changing configuration. [ASTRO-WIND-ZF-TEST-1](https://ziaflow.sentry.io/issues/ASTRO-WIND-ZF-TEST-1) has one recorded production Safari homepage `.at` TypeError; source and root cause remain unconfirmed. Several other issues are labeled test/synthetic; `ZIAFLOW-AGENTS-B` is an informational successful-inference event.
- Static review of `C:/Users/jerem/ziaflow-agents/langgraph_server/src/fleet_graph.py:78-109` found fallback and return paths that report success and verified evidence without establishing actual execution. `src/coordinator_graph.py:65-90` also returns hard-coded validation evidence. Current deployment/use was not established; treat those fields as untrusted and fix before relying on them.
- `C:/Users/jerem/ziaflow-agents/scripts/langsmith_tracer.py` defaults tracing on, handles full tool inputs/outputs, and can print success even if the SDK import fails. Avoid sensitive payloads and do not treat its message as delivery evidence. A separate metadata exporter has historical successful LangSmith readback, not a current live check; its docs also record Sentry geographic enrichment and a paused Sentry export. No Sentry/LangChain fixes were made during this review.

---

## 1. What Was Discovered & Copied
* **Full C:\ Search for Skills, Plans & Agents**:
  * Scanned `C:\` (excluding OS/system binaries and temporary cache directories) for files matching skills, plans, and agent definitions (`.md`, `.txt`, `.pdf`, `.json`, `.yaml`, `.yml`).
  * **Destination Directory**: `C:\Users\jerem\Agents\found-agents-skills-plans\`
  * **Total Files Collected**: **5,603 files** (including skill definitions, playbooks, runbooks, architecture specs, and plan cards).
  * **Dedicated Plans Directory**: `C:\Users\jerem\Agents\found-plans\` (600 files copied earlier with `manifest.txt`).

## 2. Discovered Skill Libraries in Repo (`c:\Users\jerem\Agents`)
* **Marketing & Growth Skills** (`agent-plugins/agent skills/marketingskills/skills/`):
  * **SEO / Content**: `ai-seo`, `content-strategy`, `copy-editing`, `copywriting`, `programmatic-seo`, `schema`, `seo-audit`, `site-architecture`.
  * **Acquisition / Outbound**: `ads`, `ad-creative`, `cold-email`, `prospecting`, `directory-submissions`, `influencer-marketing`, `launch`, `lead-magnets`.
  * **Conversion / Growth**: `ab-testing`, `analytics`, `attribution`, `churn-prevention`, `cro`, `customer-research`, `marketing-loops`, `marketing-psychology`, `onboarding`, `paywalls`, `popups`, `pricing`, `referrals`, `signup`.
  * **Strategy**: `competitors`, `competitor-profiling`, `marketing-council`, `marketing-ideas`, `marketing-plan`, `product-marketing`, `revops`, `sales-enablement`.
* **Agent Framework & SDK Skills** (`agent-plugins/`):
  * TypeScript / JS (`agents-sdk-typescript`, `agents-sdk-typescript-debugging`, `agents-sdk-typescript-otel`, `bf-to-agents-sdk-typescript-migration`).
  * .NET (`agents-sdk-dotnet`, `agents-sdk-dotnet-activityhandler-migration`, `agents-sdk-dotnet-debugging`, `agents-sdk-dotnet-otel`).
  * Python (`agents-sdk-python-otel`).
  * Provisioning (`agents-sdk-provision`).
* **ZiaFlow Custom Skills** (`ziaflow-hermes/skills/`):
  * `analytics-growth-monitor`, `circuit-breaker`, `close-crm-sync`, `customer-io-journeys`, `superhuman-triage`, `ziaflow-web-dev`.

## 3. Existing Hermes Profiles (`AppData\Local\hermes\profiles\`)
1. **`copywriter`**: Copywriting Bot (emails, texts, website, SEO).
2. **`seo-bot`**: SEO Bot Zia (SEO for ziaflow.com).
3. **`coordinator`**: Coordinates priorities, task owners, and handoffs.
4. **`analytics-monitor`** *(symlinked to ZiaFlow)*: Analytics & performance tracking.
5. **`sales-leads`** *(symlinked to ZiaFlow)*: Inbound pipeline & lead handling.
6. **`inbox-superhuman`** *(symlinked to ZiaFlow)*: Inbox triage & communications.
7. **`web-engineer`** *(symlinked to ZiaFlow)*: Technical development & testing.
8. **`triage`** *(symlinked to ZiaFlow)*: Lightweight inbound triage.

## 4. COMPLETED: Skills Enabled on Active Profiles (Nov 15, 2026)
All 4 active Hermes profiles now have skills auto-loaded. **Skills take effect on `/reset` (new session).**

| Profile | Skills Loaded | Count |
|---------|--------------|-------|
| **coordinator** | circuit-breaker, linear-workflow, session-handoff, overnight-task-runner | 4 |
| **seo-bot** | ai-seo, programmatic-seo, schema, seo-audit, seo-keyword-optimizer, site-architecture, content-strategy, technical-seo-audit | 8 |
| **web-engineer** | ziaflow-web-dev, circuit-breaker, technical-seo-audit, overnight-task-runner | 4 |
| **analytics-monitor** | analytics-growth-monitor, lead-pipeline-auditor, circuit-breaker, revops | 4 |

> Note: `skills.auto_load` values were set via `hermes --profile <name> config set`. Each profile uses `openai-codex/gpt-6.1-sol`, `compression.enabled: true`, `curator.enabled: false`.

## 5. Pending / Next Steps for New Chat
1. **Create New Dedicated Profiles**:
   * E.g. `cro-specialist`, `growth-marketer`, or specialized SDK engineering agents.
2. **Triage / Organize Collected Files**:
   * Filter the 5,603 files in `C:\Users\jerem\Agents\found-agents-skills-plans` into curated agent bundles.
3. **Inactive Profiles**: `copywriter`, `sales-leads`, `inbox-superhuman`, `triage` are not currently in `AppData\Local\hermes\profiles\` (were previously symlinked to ZiaFlow). Reactivate if needed.
