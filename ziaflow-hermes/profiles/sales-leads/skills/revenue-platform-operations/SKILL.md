---
name: revenue-platform-operations
description: Use when connecting revenue tools. Audit and verify.
---

# Revenue platform operations

## Workflow
1. **Discover access before proposing new software.** Check live connector status and discover relevant read tools. Distinguish an available tool, an authorized account, a verified workspace, and verified record access. Authorization alone does not prove the right data is accessible.
- Inventory hosted connectors and local MCP servers separately: hosted connector status does not list local MCP connections. Use live tool discovery plus `hermes mcp list` to check installed servers, and distinguish bundled enabled plugins from authenticated service access. Search each named product explicitly before reporting its tools absent; absence in this profile does not prove absence across other profiles.
2. **Resolve source ambiguity.** Ask for a document location or non-sensitive example link when a source name is unclear; do not substitute a similarly named platform. Request the website URL, workspace/project, and developer handoff only when they cannot be discovered safely.
3. **Start with a bounded read-only audit.** Trace real form submissions from website/storage to Customer.io person/event and Close lead/contact. Identify the source of truth, field loss, attribution, consent, identifiers, missing deliveries, and duplicates. Inspect existing automations before creating records because writes may trigger emails.
4. **Choose minimum missing access.** Prefer existing authorized connectors. A catalog skill supplies instructions, not authentication or an executable integration. If a secured API adapter is needed, route implementation to the developer with secrets outside chat, tickets, and source code. Enforce read-only operations at the tool boundary when provider credentials are broader than necessary.
5. **Create an evidence-based developer backlog.** Use the agreed shared tracker. Tickets need business purpose, field mappings, deduplication/idempotency rules, consent handling, failure behavior, and observable acceptance tests. Verify handoff to the user's actual developer agent; a generic delegated agent is not automatically that agent. Own business requirements and data review, not application-code changes.
6. **Verify end to end.** Trace an authorized test submission using a stable submission ID and read back exact destination records. Distinguish implementation completed, tests passed, and production deployed; an agent summary alone proves none of these.
7. **Enable monitoring explicitly.** Agree on cadence or triggers, scope, and a verified alert destination. Configure and verify the job before claiming continuous monitoring. Report integration health separately from pipeline performance.

## Standing gates
- Default initial access and audits to read-only; never delete CRM leads, contacts, or opportunities.
- Do not autonomously launch bulk outreach; use approved templates/sequences or obtain human review.
- Require approval for production website, scoring, and campaign changes until an explicit operating policy authorizes them.
- Stop on Close or Customer.io HTTP 400, 401, 403, or 422 without retrying. Retry a network timeout only once after two seconds, then report the detailed error if it fails.
- Separate verified facts from proposed architecture and untested capabilities. Do not persist transient account status as a permanent capability limitation.

## Deliverable
For setup questions, provide a concise recommendation, an inventory table with verification levels, minimum missing access, and the next concrete audit step. Avoid repeating a lengthy architecture when the question is what to do first.

See [Customer.io discovery](references/customerio-discovery.md) for provider-specific inspection.
