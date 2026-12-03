# Session Handoff & Discovery Summary

## Latest checkpoint — Linear project review and incident findings (2026-11-21 MST)
- Reviewed the five accessible Linear projects by inventorying project records and issue states, not by conducting a fresh audit of all code or production systems. Posted and read back a project-review comment on each: Ziaflow.com SEO & Organic Growth, Scoped offer pilot, Reconciled reporting, Supervised AI delivery, and Reliable operating foundation. No project/issue status, owner, or target date changed.
- SEO: ZIA-28/29/30 In Review; ZIA-31/32 Backlog; no project lead or target date. Scoped offer pilot and Reconciled reporting each have no description or linked issues in Linear; define/reconcile scope before creating duplicate work. Supervised AI delivery has ZIA-8 and ZIA-10 In Progress; the OpenAI-credit blocker in the project description is historical and not freshly revalidated. Reliable operating foundation is Backlog and at risk, with lead delivery, site parity and data freshness acceptance still open.
- Posted and verified a correction comment on ZIA-32: Sentry reports Gemini on Linux production with host label `hermes-gateway`, but the individual scheduled job IDs, actual host identity and intended provider remain unconfirmed. Inspect stale schedules/provider fallback before configuring Gemini credentials. SEO bot Vercel MCP OAuth is separate and not verified fixed.
- LangSmith: project `ziaflow-fleet` UUID `ff356a48-1b5f-415d-8301-6507d233fbb4`. Exact readback of three existing runs and one authorized synthetic metadata-only run `8fdd09be-b7b7-51d0-9552-375d1d7b8691` showed native input/output/total token fields zero despite usage in metadata. A fresh-process synthetic test rules out stale process alone; exporter mapping is not verified fixed. Historical metadata totals 748,066 input and 51,549 output across 117 records are incomplete billable usage. Prefer existing record readback; new test exports require explicit approval. Never expose credentials.
- Preserve uncommitted and untracked work in `C:/Users/jerem/ziaflow-agents`, the website checkout, and Hermes runtime; do not commit, push, deploy, stash, or change credentials merely to save a session. Agent repo was checked on `main` with extensive existing dirty/untracked files. Prior checkpoints below are historical where superseded here. User requested saving current work; no further implementation requested.

## Branch/worktree inventory — 2026-11-20 (supersedes older PR/patch status)
- Fresh GitHub read: website PR #79 MERGED at 2026-11-20 20:45:39 UTC, merge `ae990b59a2529cbecba4c015671833a8f73e1ced`, head `a94108e0ce2a7faacd827505dfda09267d70de2a`. Merge is not proof of production deployment or successful ingestion. Website checkout is now at `a94108e`; the two previously reported uncommitted workflow patches no longer appear in its working-tree status. History includes `e7b93bb` (metrics secrets and Customer.io normalization); inspect commit and deployment before concluding precisely how prior edits were incorporated. Do not overwrite or restore them based on the older checkpoint.
- Website checkout remains dirty: booking frame, Sentry test, automation page, and untracked reports/tests. `fix/lead-tracking-eligibility` has two commits (`936aff6`, `d30c54f`) not in locally cached `origin/main`; no open PR for that branch was in the fresh PR list. PR #42 is OPEN, contrary to earlier references implying post-release; check exact scope and integration before relying on it. Website local `main` is behind cached `origin/main`; two stashes exist. `codex/customerio-lead-launch` is one commit ahead of cached upstream. Old Codex worktree `C:/Users/jerem/.codex/worktrees/36a1/astro-wind-zf-test` is dirty (package lock and reporting SQL) and behind cached main.
- Agent worktrees: `.worktrees/dispatcher-queue-safety` has uncommitted dispatcher edits and tests; `.worktrees/privacy-safe-tests` has uncommitted privacy/dispatcher changes, docs and tests; `.worktrees/observability` is clean at `d4ebfe0` and has open ziaflow-agents PR #1. Primary `ziaflow-agents` main remains extensively dirty. Worktree changes may overlap: compare, do not assume integrated or safe to combine.
- `C:/Users/jerem/Agents` is dirty on main, ahead 4/behind 146 relative to cached `origin/main`; origin points to `microsoft/Agents`, not Ziaflow. Never push blindly. Branch tracking references and ahead/behind counts are cached, not fresh fetches. No commits, stashes, merges, deployments, or pushes were performed by this inventory.

## Production audit continuation — 2026-11-20
- Resume here: website checkout `C:/Users/jerem/astro-wind-zf-test` is on `codex/production-recovery` tracking its origin; workflow edits and other pre-existing changes are uncommitted. Agent repo `C:/Users/jerem/ziaflow-agents` is on `main` and also has extensive unrelated dirty/untracked work. Preserve both trees; do not commit, push, deploy, send messages, or make credential changes without approval. Related earlier lead-tracking handoff: `C:/Users/jerem/Agents/SESSION_HANDOFF.md`; verify its scratch worktree still exists before relying on it.
- Working queue: ZIA-6 webhook and owner-approved lead path; ZIA-9 telemetry logs, credentials, PR #79 and fresh dated rows; ZIA-30 receipt/dedup and GA4 validation; ZIA-24 truthful health; ZIA-32 remote job identification; ZIA-19 observability; ZIA-29 production browser revalidation. Recheck issue states and deployments before action. No issue was closed or production fix verified in this continuation.
- User supplied a ChatGPT audit as a non-authoritative lead; reconcile with prior work and live evidence. Prioritize webhook/lead delivery, conversion accuracy and metrics; defer additional agents and SEO expansion.
- Vercel project environment inventory showed no `CIO_WEBHOOK_SIGNING_KEY`, `CUSTOMER_IO_WEBHOOK_SIGNING_KEY`, or `CUSTOMER_IO_WEBHOOK_SECRET` in the returned production configuration; hidden production count was zero. Handler returns 503 when these are absent. The audit reported 1,692 occurrences; this count was not independently revalidated. Earlier 401 missing-signature observations are separate evidence. Configuration inventory is not proof of the deployed runtime's exact effective values, legitimate sender identity, lost leads, or compatible signing protocol. Verify sender and supported authentication before changing credentials; never bypass authentication or replay without reconciling side effects.
- GitHub repo Actions secret inventory included `GOOGLE_C`, `SUPA`, `GA4_PROPERTY_ID`, but not the exact repository secret names `GOOGLE_CLIENT_ID`, `SUPABASE_SERVICE_ROLE_KEY`, or `CLARITY_API_TOKEN`; variables did not include `GA4_PROPERTY_ID`. Workflows referenced those exact missing secret names and `vars.GA4_PROPERTY_ID`. Organization/environment secrets, values, credential validity, and actual workflow root causes have not been conclusively established. Do not assume similarly named secrets contain the required values. Check workflow logs and effective secret scope safely; never expose values.
- Local uncommitted edits in `C:/Users/jerem/astro-wind-zf-test` change `vars.GA4_PROPERTY_ID` to `secrets.GA4_PROPERTY_ID` in `.github/workflows/google-metrics-sync.yml` and `daily-telemetry-metrics-sync.yml`. Patch syntax checks passed; no workflow run, commit, push, or deployment verified. Working tree already had unrelated edits; preserve them. Confirm desired secret scope and review branch before promotion.
- PR #79 (`codex/production-recovery`) was open; lead eligibility branch `origin/fix/lead-tracking-eligibility` was not established as deployed. Review existing changes rather than rebuilding. End-to-end lead delivery and fresh GSC/GA4 Supabase rows remain unverified; an owner-only test requires approval and duplicate/communication safeguards. No external configuration, messages, or Linear records were changed in this continuation.
- Correction to prior chat report: do not treat similarly named secret entries as verified aliases, secret listing as proof values are nonempty, or missing repository secrets as proof no organization secrets exist. The cited failed-run log conclusions were not preserved in visible tool output and must be rechecked. Nor does a skipped default alone prove sync failures never fail a run. Next: inspect actual failed logs and effective credential scope; verify Customer.io authentication protocol and sender; then plan safe remediation and evidence-based validation.

## Incident investigation checkpoint — 2026-11-19
- Four scheduled failures are grouped in Sentry issue `7081574913` / `ZIAFLOW-AGENTS-7`, release `hermes-runtime-telemetry-1.0`, environment `production`, provider `gemini`, model `gemini-3.8-flash`. Latest event host is `hermes-gateway`; stack paths are `/root/.hermes/...`. This supports the cloud/Linux runtime hypothesis but does not uniquely prove the host or establish the four individual job IDs. Local Windows Default cron SQLite has zero jobs. Do not add Gemini credentials until the remote job definitions and intended provider are inspected; an obsolete/fallback schedule remains plausible.
- Customer.io Sentry issue `7081591310` / `ASTRO-WIND-ZF-TEST-9` has 210 events. Current event is an explicit rejection: missing `x-cio-timestamp` or `x-cio-signature`, route `/api/webhooks/customerio`, HTTP 401, trace `bf3f5936884342afa68da84faa1fb3d5`. Local handler fails closed when signing/legacy credentials are absent and rejects missing/invalid signatures and stale timestamps. Five focused tests pass. No replay, credential weakening, or production deployment was performed. Vercel CLI is logged out, so environment-variable presence and deployment state are unverified; do not infer a missing Vercel secret solely from unsigned requests.
- LangSmith canonical and installed exporter files are byte-identical (SHA-256 `8ec6842e0c477ffe176c57046e34aff1d566c44eee1b162b6a3821609ff76138`). Current exporter maps `prompt_tokens = input_tokens + cache_read_tokens + cache_write_tokens`, `completion_tokens = output_tokens`, and `total_tokens` to their sum; reasoning tokens are not added twice. The 35-test telemetry suite passes. Live LangSmith readback was blocked because the query API requires a project UUID, not the configured name `ziaflow-fleet`; no new dashboard record was verified. Historical metadata totals (748,066 input + 51,549 output = 799,615 across 117 records) are not complete billable usage.
- Remaining gates: obtain remote scheduler job definitions and per-event host/job identifiers; resolve the LangSmith project UUID and compare fresh exporter records with source provider usage; verify Vercel environment-variable presence without exposing values; reconcile Customer.io duplicate effects before any replay. Preserve unrelated dirty work; no commit/push or external mutation was made in this checkpoint.

## Read-only incident diagnosis — 2026-11-16, 14:44 MST
- First evidence package captured; full timeline, exact six IDs, classifications,
  evidence paths and follow-up gaps: `docs/runtime-telemetry.md`, incident checkpoint.
- Windows host reboot supported: reboot/shutdown events 14:02:46–14:02:51;
  boot 14:03:01. Prior gateway PID 42348 last heartbeat 14:01:51; missing graceful
  exit detected at 14:04:24. Reboot initiator and precise gateway termination
  mechanism remain unknown; no independent Python crash/OOM is established.
- Current PID 17488 present; lifecycle running, heartbeat 14:44:29. One November 16
  previous-unclean-exit record, no later one in retained ledger. Gateway-recorded
  deferred SQLite integrity result was `ok` at 14:04:37 (not a recovery sign-off).
- Final recheck 14:51:52 MST: PID still present, heartbeat 14:51:30; still one
  November 16 previous-unclean-exit record. Six unknown-admission checks passed.
- All six startup `not_found` IDs exist in Default SQLite. Five have persisted
  Default policy receipts and unknown admissions: `local-80821…` (zero messages,
  unknown worker); `local-9889…`, `local-5319…`, `local-c4f8…`, `local-8cda…`
  (October histories; 5319/c4f8 also have queued admissions). These need ownership,
  receipt and side-effect reconciliation before any replay. Full IDs are in docs.
- Sixth ID `20261020_194126_1e1881` is a closed `startup_orphan_reap` history with
  a trailing user message AND an unknown admission. Reconcile it too; do not force
  it writable. All six have unknown admissions; only the first five have the
  inspected Default local-policy receipts.
  Neither older histories nor the already-paused oneshot are proven new losses
  from this reboot. Startup `not_found` is explained: all six lack native_text_v1
  admissions; `session_authority.py:664–667` refuses native recovery before binding
  routes. All 12 admission rows were checked for this marker, without body output.
- Recurring control-pipe delays include 14:07:12, followed by failed WebSocket
  readiness at 14:07:21. Account-usage timeout 14:07:42 remains a separate issue.
  Source confirms separate named-pipe and provider-plugin hook deadline paths;
  neither identifies an underlying cause or guarantees abandoned-worker death.
  Later response-generation logs do NOT verify fresh desktop/renderer delivery.
- Dispatcher statically sets 3 turns/90 seconds; local Default cron has zero jobs.
  Cloud job limits, effective scheduler timeout and descendant termination are
  not certified. Do not infer automated-worker bounds from gateway's 90 ceiling.
- Only these two documentation files changed in this checkpoint. No runtime
  restart/upgrade/cleanup, session/DB mutation, forced writable mount, replay,
  profile change, or commit/push. Preserve all unrelated dirty work.
- Next gate: review unknown admissions/worker receipts and transcript tool effects;
  then bounded fresh desktop readiness/visible-response verification, independent
  timeout attribution, and effective per-job limit audit. These are NOT completed.
  Leave disabled messaging, optional notices and denied capabilities alone.

## Post-restart automatic export VERIFIED — supersedes pending gateway checkpoint
- User restarted all gateway profiles from an external shell; live status confirms PID 42348.
- One bounded real Default inference returned TELEMETRY_EXPORT_OK, exit 0; session
  `local-45fd1f33c188add3598833ba18800a5c38e63c54d86318811ce599683e63a59a`.
- New process file `runtime-2026-11-16-42348-28f16ee2.jsonl` contains completion
  `9d0878bc69c04abd85db44a71cc8e7f1` and automatic linked export.delivery receipt
  `4108b2ea1392484280f58d6813027a89`: LangSmith HTTP 202. No manual send/replay used.
- Exact LangSmith readback `c4ac7707-de92-5c43-add1-4cb7c14f559a` passed all eight checks:
  run ID, source record, session, empty inputs, empty outputs, usage, provider and model.
  Observed usage: 10,387 input / 10 output; cache/reasoning unknown (null).
- Default config readback: LangSmith enabled (ziaflow-fleet); Sentry disabled. Receipt contains
  only LangSmith. Sentry privacy/enrichment issue below remains unresolved; do not re-enable.

## Export verification checkpoint — supersedes older telemetry claims below
- Canonical plugin now version 1.1.0: metadata-only HTTP exporters, opt-in live queue,
  post-local-append submission, local delivery receipts and bounded session-end flush.
  Latest offline run: **27 tests passed in 0.362s**, exit 0; plugin doctor: 7 hooks / 0 tools, passed.
- Authorized direct export of one fresh real completion succeeded and exact-record readback
  succeeded in both services. Source record `612f48477b3b4906a74023718081108a`, session
  `local-807a4bf2a1ddc7b19e49691ff0ace6338ad7dd5cf0c71f417fa9a1ac374f8596`.
  LangSmith `6978fe25-5ccb-5a9f-a1cd-87b14055d9c2` (202) has empty inputs/outputs,
  10,413 observed input / 10 output tokens, provider openai-codex/model gpt-6.1-sol/default.
  Sentry `6978fe255ccb5a9fa1cd87b14055d9c2` (200), issue ZIAFLOW-AGENTS-B, read back.
- Privacy caveat: Sentry inferred geographic data server-side and returned null usage counters;
  numeric context-limit/input-estimate fields were absent. **Sentry export paused** and config
  read back false. LangSmith remains enabled, project ziaflow-fleet. Never print credentials.
- Automatic gateway export remains UNVERIFIED. All three recent CLI probe sessions wrote into
  runtime-2026-11-16-38504-c8eea595.jsonl, with no completion-linked receipts. CLI code explicitly
  runs plugins in the gateway, not its fresh CLI process. Old collector remains loaded.
- Runtime blocked gateway restart inside this session (would kill its own command). User must
  run `hermes gateway restart` from a separate shell. Do not evade that guard with detached jobs.
  Then one bounded genuine inference must produce a completion-linked delivery receipt and exact
  LangSmith readback before calling automatic delivery verified. Preserve saved sessions; no reset.
- Removed a speculative per-request flush after gateway attribution was established; asynchronous
  submission remains. Session-end hook is best effort, not evidence of a CLI shutdown root cause.
- No commit/push, model replacement, gateway restart, or session reset. Changes remain uncommitted;
  preserve unrelated dirty work. Details: docs/runtime-telemetry.md, current checkpoint section.

## Runtime telemetry live checkpoint — 2026-11-16 (supersedes initial zero-record snapshot)
- Default plugin enablement rechecked; snapshot contains 64 started / 64 completed / 15 skill lifecycle records. No reset or restart in this continuation.
- Coordinator bounded inference succeeded, exit 0, response TELEMETRY_OK. Session: `local-1007be31ed6de3fc971f4714737d07733fde2a96d298c9f124798fa96b769878`. Earlier invalid_params was the unsupported custom `--source telemetry-verification`; omit that flag. Active source is `AppData/Local/hermes/hermes-agent`, not the older installs workspace used by the truncated delegate.
- Exact session has correlated start/completion records: 12,366 input, 9 output, cache/reasoning unknown, effective context limit 65,536. Full bodies of all four configured Coordinator skills are present in its persisted system prompt, verified without printing prompt content. Prompt 23,023 UTF-8 bytes; offline fresh prompt diagnostic 24,601 bytes; neither is a per-skill token count.
- Compression source `_derive_trigger` uses window-derived threshold capped separately by threshold_tokens, not threshold multiplied by threshold_tokens. No limit changes. Coordinator auto-raise is currently true, Default false; observed Coordinator window is still 65,536.
- Fresh offline suite: 15 tests passed in 0.276 seconds. Changes remain uncommitted; preserve unrelated dirty work.
- Remaining: external export is NOT implemented/enabled. This process lacks LangSmith/Sentry environment credentials and SDK packages. No credential files read or remote events sent. Need approved secure credential binding, metadata-only exporter implementation/tests, and exact-target remote readback before claiming export works. Existing scripts/langsmith_tracer.py is not a privacy-safe substitute: it loads .env and traces tool inputs/outputs.

## Runtime telemetry checkpoint — 2026-11-15
- Canonical plugin: `ziaflow-hermes/plugins/runtime-telemetry/`; CLI: `ziaflow-hermes/scripts/runtime_usage.py`; docs: `docs/runtime-telemetry.md`; tests: `tests/test_runtime_telemetry.py`. New files are uncommitted.
- Installed via four verified NTFS junctions in local coordinator, seo-bot, analytics-monitor, web-engineer profiles. `hermes -p PROFILE plugins enable runtime-telemetry` exited 0 for each and acknowledged live gateway hooks reload. Subsequent plugin/config reads confirmed enabled. No session reset, daemon restart, model substitution, or external telemetry export.
- Canonical tests: **15 passed**, exit 0. `hermes plugins validate PATH --json`: ok, no warnings. `hermes plugins doctor PATH --ci`: exit 0, 6 hooks / 0 tools.
- Metadata-only JSONL captures main/auxiliary attempts, observed normalized usage, retry/error classification, estimated request context/effective limit, and inferred skill-load attribution. Unknown counters stay null; no billed-token/quota claims or prompt/response/tool/raw-error capture. Compression lifecycle pre/post counts are unavailable in this build and explicitly reported unavailable.
- Initial report: `C:/Users/jerem/AppData/Local/hermes/cache/scratch/runtime-usage-current.json`, exit 0; **0 files / 0 records**. No paid/live inference was initiated to seed records. Next check: inspect a genuine profile inference's JSONL and rerun CLI; runtime capture is not yet demonstrated.
- Historical LangSmith metadata re-query succeeded: four standalone model-not-found failures; audit `docs/runtime-model-failure-audit.md`. Missing parent/script/node provenance means no current model fix is justified from those traces.
- Codex review fixes completed in scratch worktree, then integrated into canonical files. Preserve all unrelated dirty profile/code changes. No commit or push.

## Latest verified checkpoint (supersedes older completion claims below)
- Read AFTER_ACTION_REPORT.md, TEAM_ACTIVATION.md, AGENT_RUNTIME_AUDIT.md, and SESSION_HANDOFF.md before resuming.
- Linear ZIA-28/29/30 are **In Review** (reopened from premature Done — evidence was insufficient); ZIA-31/32 remain **Backlog**. Findings were posted and read back.
- User handled Google Tag manually: skip further tag administration. Park snags in the after-action report and continue independent checks.
- Verified historical localhost contamination on original spike dates, aligned GA4/GSC dates, ran 19 additional offline tests (all passed), checked 11 live URL requests (all final HTTP 200). Mobile/interactive and production delivery are NOT verified.
- Local dispatcher fixes and 4 mocked tests integrated; uncommitted/undeployed. Only default Hermes profile is registered locally. Preserve existing dirty profile and website/Sanity changes.
- **Agent team fully available**: coordinator, seo-bot, analytics-monitor, web-engineer — all pass live inference, read-only specialist assignments, and Codex implementation review. Supervisor-mediated handoff verified; autonomous routing not established.
- **Runtime audit complete**: skills, MCPs, connectors, usage, and context tracing inventory captured. Default profile uses 14 native toolsets + Composio/Sentry MCPs; specialists expose broad default toolsets not yet narrowed.
- **Automatic compression enabled and tightened on all five profiles**: default threshold=0.65/threshold_tokens=120k; coordinator=100k; seo-bot/analytics/web-engineer=150k; codex_gpt55_autoraise=false on default.


## 1. Accomplished & Discovered
- **Full C:\ Discovery**: Scanned and consolidated 5,603 skills, plans, and agent artifacts into `C:\Users\jerem\Agents\found-agents-skills-plans\` (with 600 dedicated plan files in `found-plans/`).
- **Dedicated Git Repository Live (`ziaflow-agents`)**:
  - Initialized and live at `https://github.com/ziaflow/ziaflow-agents.git`.
  - Completely decoupled from upstream `microsoft/Agents.git`.
  - Configured Windows `schannel` SSL backend and pushed cleanly to `origin/main`.
- **Hermes Runtime Decoupling & Junctions Repointed**:
  - All 6 NTFS directory junctions in `AppData\Local\hermes` (`skills/ziaflow`, `profiles/*`) repointed to `C:\Users\jerem\ziaflow-agents\ziaflow-hermes`.
  - Hardened `.gitignore` to ignore runtime caches, SQLite databases (`state.db*`), cron tickers, and update check logs.
- **Model Upgrades**:
  - Upgraded fallback and auxiliary models across `analytics-monitor`, `inbox-superhuman`, `sales-leads`, and `triage` from `gemini-2.5-flash` to `gemini-3.8-flash`.
- **Installed Curated High-Impact Skills** (27 skills live in `ziaflow-hermes/skills/`):
  - *SEO & Architecture*: `ai-seo`, `content-strategy`, `programmatic-seo`, `schema`, `seo-audit`, `site-architecture`, `seo-keyword-optimizer`, `technical-seo-audit`.
  - *Sales & Outbound*: `cold-email`, `prospecting`, `sales-enablement`, `lead-magnets`, `revops`, `close-crm-sync`.
  - *Growth & CRO*: `copywriting`, `copy-editing`, `marketing-psychology`, `cro`, `ab-testing`.
  - *Process Governance*: `session-handoff`, `circuit-breaker`, `customer-io-journeys`, `superhuman-triage`, `ziaflow-web-dev`, `overnight-task-runner`.
- **Central Knowledge & Data Store Active** (`ziaflow-hermes/data/`):
  - `data/seo/`: Full 92-day Search Console dataset, calculated metrics, 26 top queries table, and Clarity audit guardrails.
  - `data/marketing/`: Strategic intelligence on Phoenix/Arizona commercial striking-distance targets.
  - `data/sales/`: Close CRM pipeline playbook and qualification guidelines ($2,500/mo minimum).
  - `data/analytics/`: Measurement model and governance for GTM container `GTM-5Q2JZPVG`.

## 2. Current Architecture & Configuration
- **Canonical Upstream Repository**: `C:\Users\jerem\ziaflow-agents` (Single authoritative source of truth, tracked on GitHub `ziaflow/ziaflow-agents`).
- **Secondary Engineering Workspace**: `c:\Users\jerem\Agents` (Active tool-testing and subagent reference workspace).
- **Runtime Engines**:
  - `Cloud Hermes Gateway (Production)`: GCP `hermes-gateway` (`34.70.205.142`, `us-central1-a`, `RUNNING`).
  - `Local Hermes Gateway`: `AppData\Local\hermes` linked via NTFS junctions to `C:\Users\jerem\ziaflow-agents\ziaflow-hermes`.
  - `Antigravity Engine`: Deep reasoning, codebase execution, and MCP tools.
  - `Ollama Local Engine`: `127.0.0.1:11434` (`qwen3.5:4b` for zero-cost frontline triage).
- **Single Source of Truth**:
  - Manifest: `AGENTS.md` (root of `ziaflow-agents`).
  - Memory: `ziaflow-hermes/memory/MEMORY.md` & `AppData\Local\hermes\MEMORY.md`.
  - Shared Intelligence: `ziaflow-hermes/data/`.

## 3. Immediate Next Steps (Updated 2026-11-15)
- **Completed on 2026-11-15:**
  - Agent team fully operational: all four profiles pass inference, read-only assignments, and Codex review.
  - Runtime audit: skills, MCPs, connectors, usage, and tracing inventory captured.
  - Automatic compression enabled and tightened on all five profiles (default threshold=0.65/threshold_tokens=120k; coordinator=100k; others=150k).
  - Booking guards patch applied to canonical website (uncommitted); 46 combined tests pass, 0 astro check errors.
  - Dispatcher safeguards integrated locally (uncommitted).
- **Completed on 2026-11-14:**
  - Hardened `langgraph_server/src/__init__.py` (disabled `gen_ai` inputs/outputs, lowered `traces_sample_rate` to `0.1`, added `environment`/`release` tags).
  - Shipped `fb4a774` (QA/prod-host gate in `src/utils/lead-form.ts`, 10/10 tests) and `3dde71b` (`navigator.webdriver` / bot UA exclusion in `Analytics.astro`, 0 `astro check` errors) on `ziaflow/astro-wind-zf-test` `main`.
  - Closed PR #53 and GitHub Issues #56, #57, #58, #59, #60.
  - Created Linear project `Ziaflow.com SEO & Organic Growth`; marked **`ZIA-28`, `ZIA-29`, `ZIA-30`** **Done** (later corrected to In Review).
- **Open in Linear:**
  - **`ZIA-28`:** Traffic reconciliation — In Review. Needs GA4 production session confirmation post-localhost gate + bot exclusion.
  - **`ZIA-29`:** Website JS error (`TypeError: this.o.at`) — In Review. Sentry reports unresolved with 1 historical occurrence.
  - **`ZIA-30`:** Conversion tracking — In Review. Historical GTM rules found; user handled GTM manually; receiptless direct-navigation events remain.
  - **`ZIA-31`:** Monitor GSC CTR post-Nov 13 deploy (Phoenix titles/meta already live) — **Backlog**.
  - **`ZIA-32`:** Fix coordinator Gemini key + seo-bot Vercel MCP warning — **Backlog**. New profiles use openai-codex; old cron jobs not repaired.
- **Next priorities:**
  1. Commit/push booking guards patch and dispatcher safeguards.
  2. Narrow specialist toolsets before unattended operation.
  3. Add local run ledger (task → agent/session → duration → tokens → outcome).
  4. Continue Linear closure with acceptance evidence.
  5. Test connector reads selectively by role.

## 4. Quick-Resume Prompt
```text
Resume from C:/Users/jerem/ziaflow-agents/SESSION_HANDOFF.md, TEAM_ACTIVATION.md, AGENT_RUNTIME_AUDIT.md.

Current state: ZIA-28/29/30 In Review; ZIA-31/32 Backlog. Google Tag handled by user (skip further admin).

Agent team: coordinator, seo-bot, analytics-monitor, web-engineer — all pass live inference, read-only specialist assignments, and Codex review. Supervisor-mediated handoff verified; autonomous routing NOT established.

Configuration: compression enabled on all 5 profiles (default: threshold=0.65, threshold_tokens=120000, codex_gpt55_autoraise=false; coordinator=100k; seo-bot/analytics/web-engineer=150k). Skills off, curator off.

Booking guards: patch applied to canonical website (uncommitted); 46 combined tests pass, 0 astro check errors. Dispatcher safeguards: integrated locally (uncommitted).

Sentry: ASTRO-WIND-ZF-TEST-1 unresolved. Live Calendly integration untested. Native toolsets not narrowed per agent.

Next priorities: narrow specialist toolsets, test connector reads by role, add local run ledger, continue Linear closure with acceptance evidence, commit/push booking guards + dispatcher safeguards.
```
