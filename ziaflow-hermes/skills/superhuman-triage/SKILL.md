---
name: superhuman-triage
description: Triage executive email in Superhuman Go, search Superhuman Docs knowledge base, and draft contextual responses.
---

# Superhuman Triage Skill

Use this procedure for proposed Superhuman Go and Docs workflows, but verify actual connected tools first: installing this skill does not provide an integration. Superhuman Docs (formerly Coda) has an official MCP; Superhuman Mail MCP is separate and does not establish Docs or Go access. Do not claim the capabilities below are available until an authenticated read succeeds.

For ZiaFlow project documentation, the user prefers Superhuman Docs and Superhuman Go, with Google Drive as a fallback if a usable integration is unavailable. Keep existing task-system roles separate from the documentation home.

## Connection distinctions

- Use the official Superhuman Docs MCP endpoint `https://docs.superhuman.com/apis/mcp`; authorize only the intended folders/workspace. A workspace URL identifies the target but does not authenticate the agent.
- Verify any direct external invocation interface for Superhuman Go separately. Its own app connectors do not establish Hermes-to-Go access; shared Docs/Drive context is not agent-to-agent messaging.
- For Sanity retrieval, prefer a scoped read-only Context MCP; its endpoint and organization Context Viewer token differ from the general OAuth MCP at `https://mcp.sanity.io`.
- For invoking Sanity Content Agent itself, use its documented Content Agent API, not a generic dataset query. It requires a project-level Editor-or-above API token, organization ID and appropriate Studio application; organization/viewer tokens do not work. Set read=true/write=false for discovery, scope reads, and obtain approval before credit-consuming agent calls. Never confuse Context access with a verified Content Agent run.
- Check the active Hermes profile's configured servers and the current official docs before setup. Scope changes to that profile and never transfer another profile's credentials automatically.

## Capabilities
- Fetch summaries of unread priority threads.
- Search company playbooks, pricing, and FAQ resources inside Superhuman Docs.
- Generate high-quality response drafts in Superhuman Go.
- Flag high-urgency items to the user via Telegram.

## Usage Guidelines & Safeguards
1. **Safety:** STRICT READ & DRAFT ONLY. The agent must NEVER dispatch live emails directly (`send_message` / `deliver_email` is prohibited).
2. **Confidence Threshold:** If the question touches on legal terms, security guarantees, or custom pricing not found in Superhuman Docs, provide a partial draft and explicitly highlight the unknown section for human review.
3. **Circuit Breaker:** Maximum 2 fetch attempts. Stop and notify on credential or token expirations.
