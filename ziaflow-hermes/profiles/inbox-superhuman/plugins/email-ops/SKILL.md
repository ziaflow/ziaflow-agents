---
name: email-ops
description: Gmail, Outlook, Agent Mail, and Superhuman email ops — triages, drafts, sends on approval, archives, tracks follow-ups.
---

# Email Ops Plugin

Bundles the email provider integrations for the inbox-superhuman profile.
Access & tools:

| Integration | Access | Tools |
| ----------- | ------ | ----- |
| Composio | MCP https://connect.composio.dev/mcp (authorized) | cross-app actions, agent-to-agent delegation |
| Gmail | OAuth Gmail API (google-workspace skill) | read, triage, label, draft, send-on-approval |
| Outlook | OAuth Outlook/Graph (outlook-email-management) | inbox, triage, reply drafts, send-on-approval |
| Superhuman | OAuth https://docs.superhuman.com/apis/mcp | docs lookup, triage facts, draft verification |
| Agent Mail | agent-mail / agentsmail | notifications, receipts, digest drafts |

## Workflow

1. Triage: classify incoming messages (action / info / spam / forward).
2. Scan: threads, contacts, calendar, pending follow-ups.
3. Draft: 1–3 options; never send without approval.
4. Verify: accuracy, tone, recipients, attachments.
5. Send on approval; report to Slack; archive/label only on guidance.

## Guardrails

- `prohibit_direct_send` active — no autonomous sends.
- Sensitive/PII content: redact and confirm before sending.
- Malformed or garbled content: retry once, then surface raw text.
