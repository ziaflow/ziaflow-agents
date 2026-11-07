---
name: engineering-status-review
description: Use when reviewing delivery status. Reconcile evidence.
---

# Engineering status review

## Workflow

1. Discover available service connections and the relevant workspace before querying delivery data. Use repository links in tracker records to identify the controlling production repository; do not assume a design fork is the release target.
2. Fetch tracker projects and individual issues separately, including issue state/type, project membership, owner, update time, completion time and descriptions. Follow pagination to exhaustion within the stated scope. Project status alone cannot establish delivery progress.
3. Read the newest explicit checkpoint in long descriptions first. Preserve older notes as historical evidence only; an issue's latest update timestamp does not make every embedded assertion current.
4. Inspect live repository records for merged changes, open implementation candidates, unresolved issues and relevant CI/deployment evidence. If authenticated repository retrieval is unavailable, use public repository pages as a read-only fallback and explicitly limit the resulting scope. See [retrieval recipes](references/retrieval.md).
5. Reconcile the sources by workstream. Separate implementation merged, preview deployed, production deployed, acceptance verified, blocked and awaiting review. A successful preview is not a production release; a merged importer is not proof of fresh data; configured messaging is not proof of end-to-end delivery.
6. Find tracking gaps: active issues under backlog projects, unassigned project membership, newer repository work missing from tracker checkpoints, and overlapping branches that may already be partly superseded. Do not propose indiscriminate merging of historical branches.
7. Deliver an evidence-linked summary: bottom line; completed/merged work; active work and blockers; newer untracked candidates; recommended priorities; scope and verification limits. Distinguish facts read directly from historical assertions quoted by a tracker. Report totals only when supplied by an authoritative page or derived from fully paginated records.

## Standing gates

- Treat a status-review request as read-only; do not update tickets, merge code, activate campaigns or perform production tests merely to improve the report.
- Never flatten acceptance into a binary done/not-done judgment. Completed sub-work can exist inside an open parent issue, and a merged change can still have unresolved operational gates.
- Do not describe zero Done issues as zero delivered work. Reconcile issue bodies with repository merge evidence.
- Do not infer fresh provider data, qualified leads, consent or message delivery from configuration, raw record totals or deployment success.
- State the repositories/workspaces actually covered and any private-board or private-repository limitations. Do not present a production-repository review as an organization-wide audit.
- Keep recommendations separate from observed state. A review should expose stale tracking without silently rewriting it.
