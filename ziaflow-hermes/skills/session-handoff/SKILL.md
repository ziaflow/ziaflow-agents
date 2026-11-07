---
name: session-handoff
description: Compact state, discoveries, active topology, and next steps into SESSION_HANDOFF.md before /new or when context grows heavy.
---

# Session Handoff Skill

Use this skill whenever concluding long work sessions, preparing for context resets (`/new`), or compacting memory across multi-agent environments.

## The Standard 4-Part Handoff Structure

Every handoff written to `SESSION_HANDOFF.md` at the project root (`c:\Users\jerem\Agents\SESSION_HANDOFF.md`) MUST contain these four sections:

### 1. Accomplished & Discovered
- Programmatic inventory of all changes made during the session (files modified, created, or deleted).
- Concrete data, metrics, or logs uncovered (e.g., GSC queries, daily impressions, audit findings).
- Specific bugs or bottlenecks fixed with verification proof (`exit_code: 0`, test results).

### 2. Current Architecture & Configuration
- Live runtime topology: active Hermes profiles, model routing, and daemon status.
- Git & remote state: current branch, commit hash, and remote tracking status.
- Data stores & single source of truth locations (e.g., `ziaflow-hermes/data/`).

### 3. Immediate Next Steps
- Sequenced, prioritized backlog items for the incoming agent.
- Explicit blockers or dependencies requiring human review or external tools.
- Exact file targets or commands to run first.

### 4. Quick-Resume Prompt
- A self-contained, copy-pasteable prompt that a user or incoming agent can feed into a fresh session to restore context and resume immediately without re-explaining background.
