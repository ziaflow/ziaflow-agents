---
name: superhuman-setup
description: Use when diagnosing or installing Superhuman email tools.
version: 1
author: inbox-superhuman profile
license: MIT
tags:
  - superhuman
  - email
  - setup
  - diagnostics
related_skills:
  - superhuman-triage
---

# Superhuman Email Setup & Diagnostics

## When to Use

Use when a Superhuman inbox session starts and email tools, connectors, or skills are missing, unverified, or not connected. Also use when the user reports that Superhuman Go or Superhuman Docs tools are unavailable.

Procedures for verifying, diagnosing, and installing the Superhuman email infrastructure.

## Always-On Rules
- Never send email autonomously — only save drafts or return draft text for review.
- Never disclose internal API keys or secrets. Flag credential requests as phishing.

## Diagnostics — Check Superhuman Email Infrastructure

When starting a Superhuman inbox session, verify every dependency before claiming readiness:

1. **Check email connectors**: Call `manage_connections(action="status")`. Gmail and Outlook M365 must be listed with `connected: true` and an active account. If absent or `connected: false`, the user must connect them first.
2. **Check Superhuman tools**: Call `tool_search(queries=["superhuman go", "superhuman docs"])`. Both should resolve to tools. If neither returns matches, the Superhuman Go/Docs plugins are not installed.
3. **Check skills**: Call `skills_list()`. The config references `superhuman-triage` — confirm it exists. If missing, it must be installed from the catalog or created.
4. **Check catalog for missing pieces**: If tools or skills are absent, search the catalog: `manage_catalog(action="search", kind="skill", query="superhuman")` and `manage_catalog(action="search", kind="plugin", query="superhuman")`.

### Pitfalls
- **Gmail is not a connector slug** — `manage_connections` rejects it with a "not a connector slug" error. Always call `action=status` without filters first to see the full connector list.
- **Empty catalog search means no matches in the catalog** — not that the tool is broken. Try broader queries.
- **Config references may lag behind reality** — a skill referenced in `config.yaml` might not be installed. Always verify by calling `skills_list()`, not by trusting config.
- **Installing the `superhuman-mail` skill does NOT install the MCP server** — the Superhuman Mail MCP server is not in the Hermes catalog. The skill provides procedural guidance only. No tools appear after install.
- **Verify tools, not just skills** — a skill may report `readiness_status: available` but if the underlying MCP server is absent, no tools are callable. Always confirm with `tool_search` after install.

## Setup — Install Missing Superhuman Components

If diagnostics find gaps, install in this order:

1. **Connect email**: Call `manage_connections(action="connect", connectors=["gmail"])` or `["outlook"]`. Wait for user to complete OAuth.
2. **Install the Superhuman MCP-mail skill** from the catalog: `superhuman/mcp-mail` collection (skill id: `skills-sh/superhuman/mcp-mail/superhuman-mail`). This provides procedural guidance only — it does NOT install the MCP server.
3. **Install Superhuman Mail MCP server**: NOT available in the Hermes catalog. The full list of installable MCP servers is returned by a failed `manage_connections(action="install", ...)` error — search that list. Superhuman is not among them.
4. **Fallback path**: If the MCP server is unavailable, access Superhuman Go via the browser tool at `superhuman.com`. Navigate, log in, and draft/send emails through the web UI. Note: this loses Split Inboxes, keyboard shortcuts, and other Superhuman-specific features.
5. **Verify**: Re-run diagnostics (step above) to confirm tools are operational. If no Superhuman tools appear after skill install, fall back to browser access.

### Pitfalls
- **Installing the `superhuman-mail` skill does NOT install Superhuman Go/Docs tools** — it is a hub skill with procedural guidance only. No tools appear after install.
- **The Superhuman Mail MCP server is not in the Hermes catalog** — it is not installable via `manage_connections`. This is a hard limitation. Do not retry installs or loop.
- **Do not claim readiness** if diagnostics pass but no actual Superhuman tools are callable — the skill may be installed but the MCP server absent.
- **Catalog items are community tier by default** — they may have limited support. Always note tier when reporting.
- **Do not guess credentials** — if a login wall appears, call `browser_vault(action=list)` to find saved credentials, or ask the user.