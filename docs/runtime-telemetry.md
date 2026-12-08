# Local Hermes runtime telemetry

## Incident checkpoint — 2026-11-16, 14:44 MST

This is the first, read-only runtime diagnosis, not a recovery or a readiness sign-off.
Only this documentation and the repository handoff are being updated. No restart,
upgrade, cleanup, database write, forced writable mount, replay, or profile change
was performed. Runtime root: `C:/Users/jerem/AppData/Local/hermes` (Default).

### Gateway exit: host reboot correlated; initiator still unknown

- The exit ledger contains one `gateway.previous_unclean_exit` dated November 16,
  at **14:04:24 MST / 21:04:24 UTC**, for prior PID **42348**. Its last recorded
  heartbeat was **14:01:51 MST**. The message's SIGKILL/OOM/process-kill examples
  are generic possibilities, not a diagnosis; `suspected_oom=False` is logged.
- Windows System records show Kernel-Power 109 at **14:02:46** (reboot transition),
  577 at **14:02:51** (system-initiated reboot), Kernel-General 13 at **14:02:51**
  (OS shutdown), and Kernel-General 12 at **14:03:01** (OS start). CIM confirms
  `LastBootUpTime=2026-11-16T14:03:01.5000000-07:00`.
- Thus a **host reboot is supported**, while the gateway did not record a graceful
  exit. This is not evidence of an independently established Python crash or OOM.
  Exact process termination remains uncertain: heartbeat stopped before shutdown.
  No User32 1074 was returned for 13:30–14:05; no matching Application Error,
  Windows Error Reporting, Application Hang, or resource-exhaustion event was
  returned in the inspected 13:59–14:05 window. These absences do not prove the
  absence of a kill or crash, nor identify the reboot initiator.
  Three Application records with IDs 1000/1001/1002 were from
  `CodexSandboxService.OpenAI.Codex`, **not** the Windows crash/hang providers:
  service stop-related records at 14:02:41 and running at 14:03:32. Event IDs
  alone must not be interpreted as Python crashes. Payloads were reduced to
  lifecycle keywords rather than dumping event contents.
- Current Python PID **17488** is present. Lifecycle says `running`, started
  **14:04:24**, with heartbeat **14:44:29** at the 14:44 inspection. The retained
  exit ledger shows **no later unclean-exit record**. `prior_unclean_exit=true`
  describes its predecessor; it does not mean the current process has exited.
- The gateway's deferred SQLite integrity check logged **`ok` at 14:04:37**.
- Final read-only recheck at **14:51:52 MST**: PID 17488 still present, heartbeat
  updated at 14:51:30, and still exactly one November 16 previous-unclean-exit
  record. All six IDs still have unknown admissions and no native admission.
  This establishes the recorded structural check, not completed session recovery.

Evidence: `state/gateway.lifecycle.json`, `state/gateway.heartbeat`,
`logs/gateway-exit-diag.log`, `logs/gateway.log`, and read-only Windows Event Log
queries. Times above are MST (UTC−07:00); ledger timestamps are UTC.

### Session recovery inventory — preserve all six histories

All six logged `not_found` IDs **exist in Default's SQLite `sessions` table**.
Consequently `not_found` must not be interpreted as proof of deleted transcripts.
Five also have persisted Default local-policy receipts and unresolved admissions.
Queries used SQLite URI `mode=ro`; only message metadata/tail shape was reported.

| Session ID | Persisted evidence | Classification / next recovery decision |
| --- | --- | --- |
| `local-80821dd5c8b50e492633e22fad2c42cbdba6d77cfb8c82ca5003c7ba731257ec` | Source `oneshot`; zero messages; admission `f3c803ea5bcf4f5bbfae239bfab9bcfc` and worker `admission-worker:f3c803ea5bcf4f5bbfae239bfab9bcfc` both `unknown`. Already logged paused at 13:51:21, before this reboot. | Unresolved execution with no saved transcript. Reconcile worker receipts and possible side effects before any retry; do not assume no work occurred. |
| `local-9889ad1d048f1e327e3d4488d988920c7c9a32ae16a84718d17b30fac92e8841` | 13 messages; one completed admission, one `unknown`; latest saved message is a user message dated October 28. No worker-execution row found for this session. | Historical unresolved turn; review request and external effects before deciding whether to resume or retire the admission. |
| `local-5319720e7e4e5f8b2e505d6ae1ffb61ba5c45677dad81cb03f7955c47d1b2125` | 20 messages; three completed admissions, one `unknown`, one `queued`; latest saved message is a user message dated October 28. No worker-execution row found. | Historical unresolved turn plus queued work. Preserve queue order; inspect the unknown turn before replaying either request. |
| `local-c4f8a4a9862005e0203e5290341abdd403ccda271fbcb0ba55d7d5e3af8ab025` | 14 messages; one `unknown`, one `queued`; latest saved row is an empty assistant message dated October 28. No worker-execution row found. | Historical interrupted-looking transcript, not proof of execution outcome. Inspect preceding tools/results and queued intent before recovery. |
| `local-8cda4585943478155623ed992dce2f1c5828af2506275fc0c4bf54e71877cf97` | One user message dated October 26; one `unknown` admission. No worker-execution row found. | Historical unresolved request without a saved answer; requires review, not automatic replay. |
| `20261020_194126_1e1881` | 21 messages; source `desktop`; ended with `startup_orphan_reap`; one `unknown` admission; latest saved row is a user message, following an older assistant `stop`. No worker-execution row found. | Closed historical orphan with unresolved admission and potentially unanswered input. Review ownership, receipts and intent; do not force it writable. |

All six require admission/execution reconciliation; the sixth additionally requires
historical intent review, not an automatic live-session recovery. None is proven
newly interrupted by the November 16 reboot. An absent worker row is not proof
of absent side effects. No session was declared recovered or safe to replay.

The startup `not_found` is now explained by the recovery code, not missing history:
`gateway/session_authority.py:664–667` selects admissions containing
`native_text_v1` and returns `not_found` when that set is empty, before route binding.
Read-only payload-marker checks found **zero native admissions for each of these
six IDs** (12 admission rows total; no request bodies were printed). These are
ineligible references for this native recovery path. The separate unknown-admission
safety gate (`:685–687`) deliberately keeps ambiguous execution paused. Do not
add native markers or clear unknown status to make startup logs look successful.

### Desktop/timeouts — preliminary evidence, not completed verification

- `errors.log` records recurring two-second `control-pipe` timeouts at 11:36:00,
  13:42:10, and 14:07:12. The last precedes a WebSocket disconnect at 14:07:20
  and failed ready-frame send at 14:07:21. This is temporal correlation, not a
  proven shared cause. Desktop's ready log at 14:06:45 does not establish that
  this later connection initialized successfully.
- A separate ten-second `plugin-account-usage` timeout occurs at 14:07:42.
  Its cause is unestablished; do not conflate it with the control-pipe timeout.
  `agent/account_usage.py:930–941` bounds a provider plugin hook and returns no
  snapshot on timeout; this line alone does not identify the provider or prove
  a network failure. `gateway/control_socket.py:514–521` instead bounds Windows
  named-pipe exchange/handshake. Neither timeout means its abandoned worker was
  forcibly killed; the two paths need separate profiling.
- Gateway response-ready records at 14:08:36 and 14:09:45 show subsequent response
  generation, not verified renderer receipt. **A newly initiated desktop
  connection plus completed visible response remains untested.**

### Automation limits — static preliminary audit

- Canonical `ziaflow-hermes/scripts/agent_dispatch.py:99` defines timeout 90
  seconds and max turns 3. `run_hermes_task` passes `--max-turns 3` and uses
  `subprocess.run(timeout=timeout)` (`:206–239`). This is static evidence for
  that path, not proof of deployment or hard termination of all descendants.
- Local Default `cron/jobs.json` contains zero jobs. No per-job effective limit
  can be certified from this empty inventory; cloud schedules were not queried.
- Installed `cron/scheduler.py:2449–2454` resolves max iterations from effective
  configuration, separately from the interactive gateway ceiling. Scheduler
  inactivity-timeout code supports `HERMES_CRON_TIMEOUT` with a 600-second default and
  zero meaning unlimited (`:1190–1199`); the effective gateway process value
  has not been established. An inactivity deadline is not a hard process lifetime.
  No automated-worker compliance sign-off is given.
- Keep unattended execution on hold until each actual scheduled path is checked
  for three turns, a 90-second process bound, and timeout/descendant behavior.

Next: reconcile admission/worker receipts and transcript tool outcomes without
executing saved requests; then verify a fresh desktop connection/visible answer,
profile control-pipe and account-usage independently, and audit actual job limits.
Disabled messaging, optional-tool notices, and denied capabilities remain untouched.

The `runtime-telemetry` plugin records metadata-only JSONL under each active profile's
`logs/runtime-telemetry/` directory. It creates no tools or prompt sections and makes no inference
provider calls. Optional export uses bounded HTTP requests only when explicitly enabled. Hook
failures and filesystem failures are fail-open.

## What is recorded

Each record has `schema: ziaflow.runtime_telemetry`, `schema_version: 1`, a unique `record_id`, UTC
timestamp, and profile. Inference attempts record session/turn/task IDs, provider/model, outcome,
retry metadata, usage counters, and context estimates. `api_request_id` is the plugin's stable unique
physical-attempt ID, namespaced by a random runtime-instance nonce and a one-way profile/home identity;
`source_api_request_id` preserves the Hermes hook ID. Paths and the nonce are not recorded. This
distinction matters because the installed main-loop implementation reuses one Hermes request ID
across retries.

Only allowlisted scalar metadata is written. Prompts, messages, responses, tool arguments/results,
raw exceptions, URLs, filesystem paths, arbitrary metadata, credentials, and config dumps are never
written. Records are capped at 16 KiB and rotate by UTC day and process. Per-process files avoid
cross-process shared-write races; each append is one bounded `O_APPEND` write.

Provider-normalized usage uses these semantics:

- `input_tokens` excludes cache reads and writes.
- `cache_read_tokens` and `cache_write_tokens` are separate; do not add them to input twice.
- zero-valued input, output, cache, and reasoning fields from Hermes' normalized summary are `null`,
  because the hook cannot prove whether the provider reported zero or CanonicalUsage supplied its
  default. Explicit zeroes from non-normalized usage remain zero.
- missing or invalid counters remain `null`; the report includes coverage counts beside known sums.
- there are no billed-token, price, subscription, or remaining-quota claims.

`approx_input_tokens` comes only from the pre-request hook and is labeled `estimated`. Utilization is
emitted only when the terminal hook also supplies a positive context limit. Cumulative token use is
never treated as context occupancy.

Configured `skills.auto_load` is read narrowly and remains separate from observed lifecycle events.
Load attribution is explicitly `inferred`: a configured load without a runtime session ID is labeled
`configured_startup_injection_candidate`; a load with a session ID is `session_correlated_load`;
other loads stay `observed_load_unknown`. A session does not prove an explicit skill view because
startup, cron, and slash-command `bump_use` paths also emit `loaded`. `null` means config could not be
read, while `[]` confirms no configured auto-load entries.

## Installed-build limitations

The inspected Hermes build supports `pre_api_request`, `post_api_request`, `api_request_error`,
`pre_auxiliary_call`, `post_auxiliary_call`, and `on_skill_lifecycle`. Auxiliary events cover title
generation, compression-model calls, MoA, vision, approvals, and other actual provider attempts.
HTTP polling is not observed.

It does not expose a plugin compression lifecycle event with authoritative pre/post context counts.
The report therefore returns `compression.availability: unavailable`; it does not infer compression
from auxiliary task labels or fabricate token counts. The normalized usage hook also cannot prove
provider presence for any zero-valued usage counter.

## Installation and activation

### Post-restart automatic delivery verified

After the user's external-shell gateway restart, live status confirmed PID 42348. A bounded
Default inference returned `TELEMETRY_EXPORT_OK` (exit 0), session
`local-45fd1f33c188add3598833ba18800a5c38e63c54d86318811ce599683e63a59a`.
New process file `runtime-2026-11-16-42348-28f16ee2.jsonl` contains completion
`9d0878bc69c04abd85db44a71cc8e7f1` and its automatic delivery receipt
`4108b2ea1392484280f58d6813027a89` (LangSmith HTTP 202); no manual send or replay was used.
Exact remote run `c4ac7707-de92-5c43-add1-4cb7c14f559a` passed ID, source-record,
session, empty-input/output, usage, provider and model checks. Observed input/output were
10,387 / 10 tokens; unknown cache/reasoning counters stayed null. Default config still enables
LangSmith and disables Sentry. This supersedes the automatic-delivery blocker below, not the
unresolved Sentry privacy/retention caveat. Specialist-profile delivery was not tested here.

### Export verification checkpoint — 2026-11-16 (supersedes historical rollout below)

- Plugin version 1.1.0 includes an opt-in stdlib metadata exporter, a bounded live queue,
  local delivery receipts, and session-end draining. No SDK or implicit dotenv read is used.
  Only new inference completions are submitted after successful local append; no backlog replay.
- Offline verification: **27 tests passed**, exit 0. Plugin doctor passed import/registration,
  **7 hooks / 0 tools**. These do not establish that the already-running gateway loaded new code.
- Under explicit credential-binding/export authorization, one fresh real completion was sent
  directly with `MetadataExporter.send` for verification. Source record
  `612f48477b3b4906a74023718081108a`, session
  `local-807a4bf2a1ddc7b19e49691ff0ace6338ad7dd5cf0c71f417fa9a1ac374f8596`.
  LangSmith accepted HTTP 202; Sentry accepted HTTP 200. Exact-record reads succeeded for
  LangSmith `6978fe25-5ccb-5a9f-a1cd-87b14055d9c2` and Sentry
  `6978fe255ccb5a9fa1cd87b14055d9c2` (issue `ZIAFLOW-AGENTS-B`).
- LangSmith readback has empty inputs and outputs, provider `openai-codex`, model `gpt-6.1-sol`,
  profile `default`, 10,413 observed input / 10 output tokens and 65,536 effective context limit.
  Unknown cache/reasoning counters remain null. This is observed usage, not billing.
- **Sentry privacy/retention gap:** exact readback includes server-added geographic data despite
  no user data in the submitted envelope. Its returned usage counters are null and integer context
  fields are absent. Do not claim full metadata fidelity or end-to-end privacy approval for Sentry.
  Sentry export was paused and read back as `enabled: false`; resolve server enrichment and
  retention/scrubbing before re-enabling. LangSmith remains enabled for project `ziaflow-fleet`.
- Three CLI probes, including
  `local-21d94ecfb00c637f78c6e9b222c4eb77e3ddf9fef3a7ca2e673c1d59c401420f`,
  landed in the same process file `runtime-2026-11-16-38504-c8eea595.jsonl`, without automatic
  delivery receipts. Installed `hermes_cli/cli_single_query.py:486` explicitly documents that
  CLI plugin execution belongs to the gateway and the CLI loads no plugins. Fresh CLI launches
  therefore do not prove newly edited plugin code is active. Missing local diagnostics did not
  establish a one-shot shutdown bug; no per-request export wait was retained.
- Gateway restart from this session was blocked by the runtime: it would kill its own command.
  Use `hermes gateway restart` from a separate shell, preserving saved sessions, then make one
  bounded genuine inference. Verify its own completion-linked `export.delivery` receipt and
  read back its exact LangSmith ID. Do not use `/reset` or replay historical records.
- Older source-path/configuration snapshots below are historical, not current runtime evidence.

Installed locally on 2026-11-15 for coordinator, seo-bot, analytics-monitor, and web-engineer.
Each profile has an NTFS junction to the canonical plugin below. All four enable commands exited
zero and acknowledged live gateway hook reload; subsequent plugin/config reads confirmed enabled.
No sessions were reset and no daemon was restarted. The commands below document the rollout;
do not rerun junction creation against existing targets.

```powershell
$pluginSource = 'C:\Users\jerem\ziaflow-agents\ziaflow-hermes\plugins\runtime-telemetry'
$profiles = 'coordinator', 'seo-bot', 'analytics-monitor', 'web-engineer'

foreach ($profile in $profiles) {
    $profileHome = "C:\Users\jerem\AppData\Local\hermes\profiles\$profile"
    $pluginTarget = Join-Path $profileHome 'plugins\runtime-telemetry'
    New-Item -ItemType Directory -Path (Split-Path $pluginTarget) -Force | Out-Null
    cmd /c mklink /J `"$pluginTarget`" `"$pluginSource`"
    hermes -p $profile plugins enable runtime-telemetry
}
```

Each target must be absent before creating its junction. Review each enable command's output for the
supported live-hook reload acknowledgement; no session reset or daemon restart is required.

Verification: 15 offline tests passed; canonical plugin validation and doctor passed (6 hooks,
0 tools). Initial aggregation found zero telemetry files: no live provider call was initiated for
verification. End-to-end capture of the next genuine profile inference remains to be checked.
External export is not implemented or enabled.

### Live verification follow-up (2026-11-16)

- Default collection is now verified against this desktop session, not a synthetic fixture:
  64 `inference.started`, 64 `inference.completed`, and 15 `skill.lifecycle` records at the
  verification snapshot. Later requests can increase these counts. Records are under
  `C:/Users/jerem/AppData/Local/hermes/logs/runtime-telemetry/`.
- An observed successful Default completion reports `context_limit_tokens: 65536`.
  Do not describe the active runtime as using 500,000 merely from a model capability claim.
- Coordinator's four configured skill directories now have guarded NTFS junctions to canonical
  shared skills. Startup lifecycle events include circuit-breaker, orca-linear (the manifest name
  of linear-workflow), session-handoff, and overnight-task-runner. These events alone do not prove
  that an inference consumed the prompt. A subsequent successful bounded test on November 16
  returned `TELEMETRY_OK` (exit 0), session
  `local-1007be31ed6de3fc971f4714737d07733fde2a96d298c9f124798fa96b769878`.
  The earlier `invalid_params` rejection was caused by an unsupported custom
  `--source telemetry-verification`; omitting that flag uses the supported one-shot source.
  See active `gateway/session_policy.py:86` for the surface allowlist. No OAuth/model repair
  or restart was necessary.
- That exact session has one correlated `inference.started` and one `inference.completed`;
  completion reports success, 12,366 input tokens, 9 output tokens, and a 65,536-token limit.
  Cache and reasoning counters remain unknown. Its persisted system prompt (resolved via
  `sessions.system_prompt_hash` into `system_prompts`) contains the full bodies of all four
  configured skills, verified by boolean substring tests without printing the prompt.
  Stored prompt: 23,023 UTF-8 bytes; offline fresh-session `prompt-size` diagnostic: 24,601 bytes.
  These are different measurements, not per-skill token counts. Startup lifecycle events carry
  the session ID as `task_id` while their `session_id` is null; retain that distinction.
- The active source is `C:/Users/jerem/AppData/Local/hermes/hermes-agent`.
  In `agent/context_compressor.py`, `_derive_trigger` computes a window-relative threshold and
  separately caps it with `threshold_tokens`; it does not multiply the two configured values.
  Default remains 0.65 / 120000, Coordinator 0.8 / 100000, and the other specialists 0.8 / 150000.
  No compression limits or model windows were changed during this verification. The current
  Coordinator config reports `codex_gpt55_autoraise: true`, Default reports false; the observed
  Coordinator request nevertheless reports a 65,536-token limit. Do not equate the flag with
  a verified larger effective window.
- All 15 telemetry unit tests passed again (`python -m unittest discover -s tests
  -p test_runtime_telemetry.py -q`, exit 0). No gateway/session reset was necessary for the
  confirmed Default collection.
- No Sentry/LangSmith credentials are present in this process environment (presence-only check).
  Credentials were not read from files. Export still needs an implementation, secure credential
  binding, and exact-target remote readback; local collection does not establish remote export.

## Offline report

Pass one or more profile telemetry directories or individual JSONL files. Output is JSON on stdout;
`--output` writes it to a local file.

```powershell
python ziaflow-hermes/scripts/runtime_usage.py `
  C:\Users\jerem\AppData\Local\hermes\profiles\analytics-monitor\logs\runtime-telemetry
```

The report groups terminal attempts by profile, session, provider, model, main/auxiliary kind, and
auxiliary task. Started records never increase request totals. Duplicate terminal outcomes are
deduplicated by the plugin attempt ID, and malformed, invalid, and unterminated lines are counted in
`diagnostics`.
