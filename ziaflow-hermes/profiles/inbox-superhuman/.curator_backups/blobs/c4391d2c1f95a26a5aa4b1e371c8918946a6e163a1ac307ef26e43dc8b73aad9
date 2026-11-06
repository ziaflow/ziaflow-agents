---
name: superhuman-mail
description: Use Superhuman Mail MCP for email and calendar workflows such as searching inboxes, reading threads, drafting or sending mail, managing labels, checking read statuses, finding availability, and creating or updating events.
---

# Superhuman Mail

Use the `superhuman-mail` MCP server whenever the user asks to work with Superhuman Mail, their inbox, email threads, drafts, sending, read statuses, labels, Split Inboxes, availability, or calendar events.

## Workflow

1. Use the MCP server's advertised tool descriptions as the source of truth. Tool names may evolve server-side.
2. For sensitive reads such as inbox search, message retrieval, calendar lookup, contacts, or attachments, proceed only when the user's request clearly authorizes that read.
3. For write or destructive actions such as sending mail, trashing threads, unsubscribing, updating labels, updating personalization, or creating calendar events, summarize the intended action and get user confirmation before calling the tool unless the user has already explicitly approved that exact action.
4. Prefer creating or updating drafts before sending when the user's intent is ambiguous.
5. When multiple mail accounts are connected, ask which account to use unless the prompt identifies it.

## Common Capabilities

The official Superhuman Mail MCP server can support workflows such as:

- Search email and calendar with natural language.
- List and fetch email threads and messages.
- Create, update, discard, and send drafts.
- Get attachments and read statuses.
- List labels and Split Inboxes.
- Update threads by labeling, starring, marking read or done, moving to or from Trash, and similar mailbox actions.
- Create or update events and find availability.
- Update personalization used for drafting and event creation.

## MCP Server Setup

The Superhuman Mail MCP server is **not available** in the Hermes MCP catalog. If it is not pre-configured, you must add it manually:

- **Server URL:** `https://mcp.mail.superhuman.com/mcp`
- **Type:** remote (no OAuth — uses the Superhuman Chrome extension for auth)
- **Config snippet:**
  ```json
  "superhuman-mail": {
    "type": "remote",
    "url": "https://mcp.mail.superhuman.com/mcp",
    "enabled": true
  }
  ```
- **Prerequisites:** Superhuman Mail account with Ask AI enabled, Business plan or higher, Superhuman Chrome extension installed.
- Enterprise accounts may need admin to enable MCP access (contact hello@superhuman.com).

## Browser-Based Login Fallback

When the MCP server is unavailable, use the browser to drive Superhuman Go directly (see `references/browser-login-workaround.md`). This is a fallback — the MCP server is the preferred path.

## Safety Notes

Superhuman Mail MCP is a remote server hosted by Superhuman. Email and calendar data returned by MCP tools is sent back to the AI client so the model can reason over it. Be especially explicit before using tools that send emails instantly or expose message contents.
