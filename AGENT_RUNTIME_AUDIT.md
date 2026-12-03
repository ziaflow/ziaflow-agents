# Agent team runtime, usage and compression audit

> Created: 2026-11-15. Read-only inspection only — no settings changed during audit. All findings are evidence for session handoff, not claims of production readiness.

## Configuration summary (after this session's changes)

Automatic compression is enabled and tightened across all five profiles.

| Profile | Compression | Threshold | Threshold Tokens | codex_gpt55_autoraise |
|---|---:|---:|---:|---:|
| Default | enabled | 0.65 | 120,000 | false |
| Coordinator | enabled | 0.8 | 100,000 | (inherits default) |
| SEO Bot | enabled | 0.8 | 150,000 | (inherits default) |
| Analytics Monitor | enabled | 0.8 | 150,000 | (inherits default) |
| Web Engineer | enabled | 0.8 | 150,000 | (inherits default) |

## Availability

All five profiles are registered on the multiplexed gateway and completed real model calls (openai-codex / gpt-6.1-sol). First-wave agents (coordinator, seo-bot, analytics-monitor, web-engineer) pass:

- Model inference smoke tests
- Read-only specialist file assignments
- Supervisor-mediated handoff
- Codex implementation review

**Not established**: autonomous agent-to-agent routing, verified external connector permissions per agent, or unattended orchestration.

## Skills

**Default profile** (5 skills in resolved runtime index): hermes-agent, codex, engineering-team, engineering-verification, ziaflow-agent-operations.

**Each specialist**: only the protected built-in hermes-agent skill. No project/domain skills installed. auto_load=[]; project_discovery=false; curator.enabled=false. Zero recorded skill_view calls in session history.

**Important distinction**: disabling optional skills did not disable optional toolsets. Agents currently expose broad default native toolsets.

## Connectors and MCPs

| Surface | Authorization confirmed | Per-agent isolation |
|---|---|---|
| Composio (default) | GA4, GSC, Clarity, Bing, GitHub, Linear, Sentry, Supabase, Close, Vercel | Shared across default profile |
| Nous Portal (all 5 profiles) | Calendly, Canva, ClickUp, Customer.io, Linear, Resend, Sentry, Slack, Supabase, Vercel | Saved accounts visible from all profiles |

**Saved authorization is not proof of per-agent end-to-end API access.** No exclusive connector assignments or permission isolation established.

## Usage (7-day snapshot)

| Profile | Sessions | API calls | Input tokens | Cache read | Output | Total incl. cache |
|---|---:|---:|---:|---:|---:|---:|
| Default | 62 | 752 | 5,408,781 | 35,111,435 | 207,242 | 40,727,458 |
| Coordinator | 7 | 6 | 53,414 | 7,040 | 1,207 | 61,661 |
| SEO | 5 | 10 | 67,519 | 26,112 | 1,495 | 95,126 |
| Analytics | 4 | 6 | 35,947 | 13,696 | 927 | 50,570 |
| Web Engineer | 5 | 8 | 49,675 | 13,824 | 1,576 | 65,075 |

Four-agent total: 272,432 tokens, 30 API calls, 12 recorded tool calls.

Default cached-read share: 86.7%. These are cumulative totals across all sessions, not current context window size.

Account allowance: 92% remaining session, 59% remaining weekly. Shared limits, not separate agent quotas.

## Context and tracing — what's available

| Measurement | Available now |
|---|---:|
| Profile, model, session ID | Yes |
| Input/output/cache tokens | Yes, by session/model |
| Tool names and call order | Yes |
| Skill-load requests | Yes |
| Session start/end time | Yes (includes idle time) |
| Bounded test wall-clock duration | Yes |
| Fresh prompt/tool-schema overhead | Yes, offline |
| Per-message context growth | No — token_count is null |
| Per-tool latency and token cost | No |
| Parent-to-agent distributed trace | No |
| Worker spans reaching Sentry/LangSmith | No — not verified |

## Recommended next changes (not applied)

1. Narrow each specialist's toolsets before unattended operation.
2. Add a local run ledger linking parent task → agent/session → duration → tokens → outcome.
3. Test connector reads selectively by role before approving autonomous actions.

## Artifacts

- C:/Users/jerem/AppData/Local/hermes/cache/scratch/runtime-config-inventory.json
- C:/Users/jerem/AppData/Local/hermes/cache/scratch/agent-usage-audit.json
- C:/Users/jerem/ziaflow-agents/TEAM_ACTIVATION.md
- C:/Users/jerem/ziaflow-agents/SESSION_HANDOFF.md
