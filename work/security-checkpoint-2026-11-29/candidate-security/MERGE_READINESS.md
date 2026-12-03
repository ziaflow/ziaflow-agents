# Merge-readiness matrix

Comparison: recovered Copilot tip `98dbd1834978521ec46ea150efa502af6d590190` against `010f19e52f4ac55cb9a5b8cca2c2094c15e8d203`, with GitHub PR metadata and previously inventoried Windows worktrees. File-level overlap is not proof of equivalent behavior.

| File or area | Copilot | Other existing work | Readiness action |
|---|---|---|---|
| `ziaflow-hermes/cloud/test_sentry_bootstrap.py` | Modified for test portability | PR #1 and dirty `privacy-safe-tests` also change this file | Compare fixtures and assertions before integrating; PR #1 is reported conflicting. |
| `langgraph_server/test_sentry_setup.py` | Modified for test portability | Dirty `privacy-safe-tests` also modifies it | Reconcile test setup and preserve both changes. |
| `ziaflow-hermes/scripts/agent_dispatch.py` | No Copilot branch change | PR #1, PR #2, ZIA-12, live checkout and both dispatcher/privacy worktrees change it | Highest-overlap file. PR #2 and ZIA-12 diverged; compare queue-state, idempotency and observability semantics and tests together. |
| `tests/test_agent_dispatch.py` | No Copilot branch change | ZIA-12 adds it; dispatcher worktree has an untracked file of the same name; live checkout also has an untracked version | Compare contents before selecting or combining; do not overwrite existing tests. |
| `ziaflow-hermes/cloud/sentry_bootstrap.py` | No Copilot branch change | PR #1 and privacy worktree modify it | Review redaction and test coverage together. |
| `tests/test_agent_dispatch_status.py` | No Copilot branch change | PR #2 adds it | Preserve queued-handoff behavior when reconciling ZIA-12. |
| `tests/test_linear_dispatch_acceptance.py`, `tests/test_linear_dispatch_postgrest.py`, `ziaflow-hermes/scripts/test_agent_dispatch_logs.py`, `ziaflow-hermes/scripts/DISPATCHER_ZIA12_REVIEW.md` | No Copilot branch changes | ZIA-12 additions; live checkout includes an untracked `test_agent_dispatch_logs.py` | Compare untracked file before importing; retain applicable integration coverage. |
| `instrument.js`, `package.json`, `eslint.config.js`, `scripts/hermes-bridge.mjs`, `scripts/verify-agent-sentry.js`, `scripts/verify-langchain-sentry.js`, `CODEX_HANDOFF.md` | Copilot changes | No same-path overlap in the checked PR #1, PR #2 and ZIA-12 GitHub file lists | Review as a grouped portability/observability change; absence from those lists does not establish compatibility with other dirty files. |
| `ziaflow-hermes/scripts/sync_mcp_and_prune.py` and coordinator, copywriter, seo-bot `config.yaml` | Existing files; sanitized review candidates prepared separately | Live checkout has modified profile configs | Apply only a reviewed field-level change after verifying secret provisioning and Orca behavior. Do not copy full configs over live files. |
| Four tracked profile `request_dump_*.json` files | Present in recovered tree | Two scan findings described as `prompt_cache_key` metadata | Review sensitivity and intended retention separately; the files and history are unchanged. |

GitHub PR #1: open, `mergeable=false`, `mergeable_state=dirty`. PR #2: open, `mergeable=true`, `mergeable_state=unstable`; passing checks were not established. PR #2 versus ZIA-12 is diverged (three commits ahead, two behind in the GitHub comparison). ZIA-12 branch adds three test files, a dispatcher review, logging tests, and modifies the dispatcher. No Linear issue read was performed.

The unpublished integration candidate and runtime-exclusion bundles still require transfer from their originating Linux workspace. Do not recreate them. The hosted Gemini failure remains the separate ZIA-32 runtime repair.
