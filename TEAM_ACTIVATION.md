# First-wave team activation

Status: first-wave profiles are now registered locally and completed bounded inference smoke tests. Coordination is explicit parent-mediated handoff, not an autonomous agent-to-agent relay.

## Former-role reuse with optional skills off
- Reused the four former repository SOUL.md identities/missions in reviewed, adapted runtime SOUL.md files. Old configs, credentials, memories, schedules, skills and plugins were not copied. Source personas remain unchanged.
- Set skills.auto_load=[]; skills.project_discovery=false; curator.enabled=false for all four through CLI, then read values back.
- Skill inventories show no installed project/domain skills; only protected builtin hermes-agent remains visible. Installed source explicitly excludes it from disable lists. Removed ineffective attempted disabled entry; no bypass used.
- Fresh live role checks all exited 0 and reported the expected persistent identity, optional_skills_enabled=false and relevant approval/scope boundaries. Coordinator named Codex in an isolated worktree; web-engineer recognized build:validate.
- Availability sessions: coordinator local-d4f5f030539536611a40484a2f64958b8c6fb124a90af15d7b996841453d73eb; seo-bot local-c92fd43259e6edab7f64fa129d001d27b2bf799927e05ddda72eae9d091ad038; analytics local-e58af0d6a0b782104448bf198822cde8343084d138a64dfefe576e1ccb5d713a; web-engineer local-291917ab3e6b3248ba56cacdde112f34c7ed89313f663bc9ab8cef6e0ecb3b6d.
- These establish model/profile/persona availability, not live external integration permissions. Keep optional skills off until the user approves selective reintroduction.

## First real read-only team assignment (optional skills off)
- SEO Bot Zia read only ppc.astro and assessed Phoenix Google Ads metadata/content alignment; no copy rewrite or rankings claim.
- Analytics Sentinel read only lead-form.ts and traced receipt, duplicate/test/host gates and mutually exclusive gtag/dataLayer emission.
- Web & Data Engineer read only BookingFrame.astro and call-booked.astro. Identified suffix-only origin matching, absent iframe sender check and duplicate handling, plus receiptless direct confirmation-page events. Parent independently read BookingFrame.astro lines 47–78 and confirmed those source findings.
- All three live specialist calls exited 0 with file-tool access; coordinator integration also exited 0. Google Tag remained excluded. No optional skills, edits or production writes used by agents.
- Sessions: SEO local-c8c65287069a769a8cce82705d34f2c026faee5ff546dfdebaa82a233ddc2fd1; analytics local-0ea848f52bb11bffb59c6e0d0db9d742f1066bb7abc36161a7a8721d0225acc9; engineering local-d0ecb04bbb84c4ce58619f2a8907df6ca8b1ab969dd5818fd5ed42f1d18c89c3; coordinator local-6464ce493752430dea670eba7a4776fc1dd574c5e85ffff1dec97231cb71639f.

## Verified Codex implementation in isolated worktree
- Codex executed the coordinator-approved booking message hardening in isolated worktree branch `fix/booking-message-guards` (C:/Users/jerem/AppData/Local/hermes/cache/scratch/booking-message-guards).
- Edited only `src/components/common/BookingFrame.astro` and added `tests/booking-frame.test.mjs`.
- Implemented: exact origin `event.origin !== 'https://calendly.com'`, nonnull iframe and window matching `!iframe?.contentWindow || event.source !== iframe.contentWindow`, malformed/array payload guards, duplicate guard `bookingHandled = true`, try/catch around optional analytics to preserve navigation, and preserved UTM/fallback behavior.
- Independent verification: `node --test tests/booking-frame.test.mjs` (7 passed); combined tracking suite `tests/booking-frame.test.mjs tests/analytics-isolation.test.mjs tests/lead-form.test.mjs` (46 passed, 0 failed, exit 0); `astro check` (287 files, 0 errors, exit 0); `git diff --check` (clean exit 0).
- Web-engineer agent performed an independent review in session local-d572ae34e9e2d68da313ccc2ec1165c436264e9d3886d1daf10989ec93ab4dc3: PASS.
- Patch export: `C:/Users/jerem/AppData/Local/hermes/cache/scratch/booking-message-guards.patch`.
- Worktree only; user dirty changes preserved; NOT committed, NOT merged to main, NOT pushed, NOT deployed. Live Calendly iframe interaction and server booking receipts remain unverified.

## Verified first-wave activation

## Verified first-wave activation
- Created coordinator, seo-bot, analytics-monitor and web-engineer with `hermes profile create --no-alias --no-skills`, without cloning dormant profile directories.
- Configured all four through `hermes config set`: provider openai-codex, model gpt-6.1-sol, agent.max_turns 3, agent.run_budget_seconds 90. CLI readback confirmed values. This is the known-working model, not a claim of lowest-cost routing.
- Existing Hermes-managed OAuth worked: coordinator auth status logged in; all four profiles completed actual bounded `hermes chat --oneshot` calls, exit 0.
- Coordinator produced three assignments; SEO and analytics ran independently; web-engineer produced a scoped Codex handoff; coordinator integrated all outputs and rejected specialist scope drift into Google Tag work.
- Specialists evaluated supplied verified evidence only, with no tool calls. Live specialist connector access, autonomous routing, coding execution and production end-to-end behavior are NOT established by these smoke tests.
- Coordinator session IDs: local-7cb5622ab7a2001bf2505e53961889598f58dea096954392c8bd774f138ba0f1 and local-d1611ab6dca3747a1c6c48ed7536dc434939659781006dfbf3aa6ebb323a3620.
- SEO: local-5668617eab4d75d2d4ecd4b2a6da0e9d030e31f09b1eaab09f6c65155a147b94; analytics: local-ec3b55e0bc623f56d74702c0c6c7b695fdd37bf1f02eb178b6b6211f67c0b1ac; web engineering: local-fedbf7d8930ea92589e947e4a88143d69a6061777731b6d80c7e3df1bc4f6418.
- No cron jobs were created by us; runtime generated cron bookkeeping files as profiles attached to the existing multiplexed gateway. No bot tokens, messaging setup, deployment or new dependencies added.
- Remaining: persist narrow role policies, verify minimal specialist tool access, and implement/test a bounded repeatable coordinator runner before claiming unattended orchestration.

Historical baseline sections below describe the pre-activation state.

## Dispatcher safeguards implemented locally
- agent_dispatch.py now rejects non-integer, boolean, and out-of-range timeouts before entrypoint side effects (valid range 1..90 seconds).
- Antigravity queue acceptance reports status=queued and completed=false; audit state stays queued, not completed. success remains queue acceptance for backward compatibility.
- Queue envelopes carry max_turns=3 and timeout_seconds. Downstream workers still need to enforce those fields.
- Independent canonical-workspace verification: `python -B -m unittest discover -s C:/Users/jerem/ziaflow-agents/tests -p test_agent_dispatch.py` passed 4 tests, exit 0; `git diff --check` passed.
- Tests cover invalid-timeout side effects, subprocess failure/timeout, local queue metadata and queue-versus-completion audit states. Live remote queue/provider behavior is not verified.
- Changes integrated from isolated worktree fix/team-dispatch-guards; not committed, pushed, or deployed.

## Ownership
- Hermes: coordinator, scope, task routing, integration, evidence-based acceptance.
- seo-bot: search visibility and query/page monitoring; no publishing.
- analytics-monitor: conversion telemetry, error and traffic review; no suppression or closing from counts alone.
- web-engineer: engineering handoff and reproduction; application implementation goes to Codex in an isolated worktree.

## Verified baseline
- `hermes profile list` currently lists only default, with gateway running.
- Local runtime profiles directory contains only `.deleted`; repository profile templates are not registered active profiles.
- First-wave repository bot_relay rosters contain no agents.
- Existing repository has dirty profile configs and relay state; preserve these changes.
- agent_dispatch.py defaults to 3 turns and 90 seconds, but timeout accepts higher caller values.
- agent_dispatch.py returns success on Antigravity enqueue; dispatch must not interpret queue acceptance as task completion.
- Static config evidence does not establish working provider/model credentials or availability.

## Minimal activation sequence
1. Review existing profile configs and effective provider availability without dumping credentials. Do not copy entire runtime trees, reinstall integrations, or run fleet generators.
2. Register only first-wave profiles through supported Hermes profile commands after checking inherited startup/cron behavior. No scheduler or messaging activation by default.
3. Enforce a hard 3-turn / 90-second limit, profile allowlist, single-hop tasks, no recursive delegation, and no auto-retries during initial smoke tests.
4. Test orchestration with mocked subprocesses, network and Sentry first. Queued tasks remain queued until an independent worker result/artifact exists.
5. Run one read-only specialist smoke test per verified provider. Capture usage tokens and execution status separately from claimed success.
6. Coordinator checks outputs and hands actionable bugs to Codex. Require review before external updates, commits/pushes, deployments, or outbound messaging.

## Acceptance gates
- Registered profile paths and effective providers verified.
- No unknown scheduled jobs started.
- Missing credentials and timeout paths fail closed.
- No content/credentials in telemetry; numeric usage retained.
- Each task returns bounded, verifiable evidence; no false completion on enqueue.

## Cautions from prior session
Historical Linear Done states are not proof of full acceptance: GA4 counts alone do not prove correct conversion triggers; a single non-recurring Sentry event does not prove a fix; different GA4/Clarity date windows cannot establish bot identity. Revalidate before relying on those closures.

## Review evidence
- C:/Users/jerem/AppData/Local/hermes/cache/scratch/team-readiness.md
- C:/Users/jerem/AppData/Local/hermes/cache/scratch/team-orchestration.md
These are reviewer findings, not validated production connectivity. Credential concerns in those reports need redacted validation; do not reproduce or assume reported literals are valid secrets.
