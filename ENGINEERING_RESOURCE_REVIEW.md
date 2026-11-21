# Engineering resource review

Scope: read-only inventory and selected-content review of C:/Users/jerem/Agents. No connector calls, profile changes, installations, fleet setup, or deployments were performed. This report is the only project artifact created by this review. This is not an exhaustive audit of every collected document.

## Recommended shortlist

Archive base: found-agents-skills-plans/

- systematic-debugging_SKILL.md: root-cause investigation before fixes. Strong general engineering candidate.
- writing-plans_SKILL.md: scoped tasks, exact files, testing and handoff. Adapt Superpowers-specific dependencies to the actual host.
- verification-before-completion_SKILL.md: fresh command evidence before success claims. Overlaps the active engineering-verification skill; merge useful gaps rather than duplicate.
- test-driven-development_SKILL.md: red/green/refactor. Restore its missing writing-good-tests.md reference and remove any blanket instruction to delete existing work before adoption.
- receiving-code-review_SKILL.md: verify feedback rather than blindly agree. Useful review discipline.
- executing-plans_SKILL.md: isolated workspace and review checkpoints. Requires restoring referenced companion skills.
- frontend-testing-debugging_SKILL.md: rendered UI, browser evidence, interaction and responsive testing. Adapt Browser-plugin assumptions to available tools.
- postman-mcp-server_SKILL.md: targeted API-tool use and context efficiency. All nine relative Markdown links checked are broken in the flattened archive; restore the original package before use.
- frontend-app-builder_SKILL.md: optional design-focused workflow. Mandatory image generation and subjective 10/10 completion criteria make it unsuitable as a default engineering policy.

Additional filename-only candidates, not content-reviewed: api-engineer, bootstrap, requesting-code-review, using-git-worktrees and subagent-driven-development. Their flattened files exist in the archive.

## Project-specific skills

ziaflow-hermes/skills/ziaflow-web-dev/SKILL.md covers AstroWind, TypeScript, Tailwind, Supabase, Playwright and production evidence boundaries. Prefer this as the website-specific overlay; verify package scripts in the target application before running its recommended commands.

ziaflow-hermes/skills/linear-workflow/SKILL.md declares name: orca-linear and is a discovery stub requiring an Orca CLI guide. It is not a standalone generic Linear connector. Resolve the naming mismatch before relying on auto-load by folder name.

ziaflow-hermes/skills/overnight-task-runner/SKILL.md references scripts/overnight-runner.mjs and npm queue scripts. That runner is absent at this repository root and the root package.json has no queue scripts. The skill needs an explicit owning repository and working directory; it is not runnable here as documented.

ziaflow-hermes/skills/circuit-breaker/SKILL.md provides retry guidance, but prose does not enforce process timeouts, tool authorization or model routing. Provider fallback order must reflect real authorized configuration.

## SDK plugins and apps

agent-plugins/ contains 61 SKILL.md files in the bounded inventory, including the marketing library. The root marketplace manifest registers four Microsoft SDK plugins: common, JavaScript, .NET and Python. It does not register every loose or marketing skill automatically.

Use the Microsoft skills when building Microsoft 365/Teams agents: provisioning/OAuth, language-specific building/debugging, observability and migration. They are specialized rather than a general engineering baseline.

samples/python/ contains quickstart, retrieval, authorization, Entra identity and Semantic Kernel examples. Root package.json includes the M365 Agents Playground development dependency; installation and successful execution were not verified.

## Security and correctness findings

1. High: credential-like value hard-coded in shared/scripts/composio_mcp_bridge.py:12 and scripts/setup_agent_fleet.py:18. Do not reuse or print it. If real, revoke/rotate it and assess repository history exposure; removal alone does not revoke it.
2. High: setup_agent_fleet.py unconditionally overwrites profile.yaml and SOUL.md, replaces model configuration, enables Composio and Context7, and resets disabled toolsets. YAML read errors silently fall back to an empty configuration. It has no dry-run, backup or rollback path. Do not run it as a harmless inventory/synchronization command, especially with live profile junctions.
3. Guardrail mismatch: the setup generator defaults max_turns to 6 and does not enforce a process timeout. AGENTS.md requires automated workers to use max_turns 3 and a 90-second process timeout. Interactive session limits must be handled separately.
4. Bridge correctness: HTTP 200 JSON-RPC errors become empty successful-looking results, and CLI failures do not explicitly return a nonzero exit code. Arbitrary tool calls have no local allowlist or outbound staging gate. MCP initialization/session and streaming compatibility are not established by this minimal requests implementation. Raw error bodies can reach stdout. No live connector test was performed.
5. Sensitive runtime state: git status reports modified shared/nous_auth.json, profile skill usage files and an MCP cache. Do not stage these indiscriminately. Authentication file contents were not opened.
6. Checkout drift: git status reports main ahead 3 and behind 142 relative to the local origin/main reference. No fetch was performed, so this is not a current remote-state assertion. Review divergence before maintenance.

## Plans

shared/plans/2026-11-12-multi-agent-domain-filtering.md is a useful architecture starting point: domain-scoped capabilities, typed handoffs and validation. The five principal implementation artifacts checked do not exist here: domain_matrix.yaml, task_handoff.schema.json, generate_domain_profiles.py, dispatch_domain_agent.py and test_domain_matrix.py. Treat it as proposed, not implemented.

Before implementation: enforce permissions at executable tool/data boundaries rather than prompts alone; use per-tool connector allowlists; add dry-run/diff/backups to profile generation; test negative authorization cases and timeout enforcement. The plan mixes pytest wording with a unittest command and lists plugin names as if they were individual skill names; resolve both.

shared/plans/MULTI_AGENT_ECOSYSTEM_GUIDE.md describes desired integrations and collaboration, not verified connectivity. Its blanket configuration regeneration advice should not be executed without safeguards.

The first sampled archived implementation plan targets marketing-lens and permits verification based on numbers looking real. That is not an acceptable acceptance criterion: compare exact source, property, date window, filters and values instead. Historical plans require revalidation against their owning repository and current requirements.

## Inventory and archive limitations

Bounded filesystem traversal excluded .git, node_modules, .venv, profile runtime trees and followed no symlink directories.

- found-agents-skills-plans: 5,603 files; no files literally named SKILL.md. Skill copies use flattened names such as systematic-debugging_SKILL.md.
- found-plans: 601 files, including metadata and suffixed variants; this is not 601 distinct plans.
- agent-plugins: 503 files, including 61 files named SKILL.md.
- shared: five files in the non-following inventory; shared skills/plugins capability claims are not supported by populated packages in that inventory.

Do not add the whole flattened archive as a skill directory. Restore one complete package at a time, preserving references/scripts/assets, provenance and license; inspect suffixed variants before deduplication. Full content hashing timed out and no unique-content total was established.

## Adoption order

1. Address credential exposure and stop treating fleet regeneration as safe maintenance.
2. Curate debugging, planning, review and verification guidance into the existing engineering skills, avoiding duplicate auto-loaded policy.
3. Add the website overlay and a host-compatible frontend testing workflow.
4. Restore API/Postman packages only if a concrete API workflow needs them; reuse existing native Git/GitHub tooling.
5. Implement domain boundaries with negative tests before enabling broad connector access or overnight execution.

Verification: filesystem inventory and dependency-existence checks executed successfully; source and selected skill/plan contents inspected. No application tests, paid model calls, production writes or connector authorization probes were run.
