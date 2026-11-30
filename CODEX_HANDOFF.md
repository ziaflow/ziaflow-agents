# Codex Engineering Handoff

## Worktree and commit

- Repository: `ziaflow/ziaflow-agents`
- Branch: `ziaflow-fix-repo-issues`
- Worktree: `C:\Users\jerem\.copilot\repos\copilot-worktrees\ziaflow-agents\ziaflow-probable-garbanzo`
- Base commit: `010f19e52f4ac55cb9a5b8cca2c2094c15e8d203`
- Implementation commit: `9b9d08b97e2cf806bf2d024ab975570686547ee0`
- Origin: `https://github.com/ziaflow/ziaflow-agents.git`
- Push status: pushed successfully to `origin/ziaflow-fix-repo-issues`; GitHub did not report a push-blocking secret-scanning result.
- Reuse `SESSION_HANDOFF.md` for broader Hermes architecture and sprint context.

## Verified completed changes

- Added ESLint 9 flat configuration in `eslint.config.js` using `@eslint/js` recommended rules and Node globals.
- Scoped `pnpm run lint` to maintained source (`instrument.js` and `scripts/`) instead of third-party/bundled skill content.
- Preserved the optional Node environment fallback in `instrument.js`.
- Removed unused imports/variables and explained intentional empty catches in the maintained Sentry verification scripts.
- Added `langgraph_server/` to `sys.path` in `langgraph_server/test_sentry_setup.py` and stopped clearing the process environment, preserving Windows `PATH` for imported Sentry/Trio dependencies.
- Added `ziaflow-hermes/cloud/` to `sys.path` in `ziaflow-hermes/cloud/test_sentry_bootstrap.py`.
- Removed the accidentally generated untracked `package-lock.json`; it is not in the commit.

## Verified test results

- `pnpm run lint`: passed.
- `pnpm run test:sentry`: passed; no DSN-dependent outbound delivery was verified.
- `python langgraph_server/test_sentry_setup.py`: passed.
- `python ziaflow-hermes/cloud/test_sentry_bootstrap.py`: passed.
- Relevant Python compilation: passed during prior validation.

No additional implementation work was performed in this handoff. Do not repeat these tests solely for handoff preservation; rerun only after changed files affect them.

## Package management

- Verified package manager: pnpm.
- Intended manifest: `package.json`.
- Lockfile: `pnpm-lock.yaml`.
- `package-lock.json` and `yarn.lock` are not the intended lockfiles.
- Restore JavaScript dependencies with `pnpm install --frozen-lockfile`.
- Do not install new packages or upgrade Hermes as part of the next priorities.

## Security and secrets

- Gitleaks is not installed in the current environment, so no local Gitleaks report or finding count is available.
- The feature branch push was accepted by GitHub; this is push acceptance, not a completed secret/audit scan.
- `.env.example` contains placeholder credentials only and must not be replaced with real secrets.
- `.gitignore` excludes environment files, SQLite databases, session/runtime directories, auth and token files, logs, and cache/state content.
- Security concern: a repository-wide secret audit is still required before broader upgrades or release operations.
- Security concern: session data and private histories must remain excluded and must never be copied into handoff documents or commits.
- No credential values or authentication tokens are included in this handoff.

## Known Windows Hermes paths

- Canonical repository: `C:\Users\jerem\ziaflow-agents`
- Local Hermes runtime: `C:\Users\jerem\AppData\Local\hermes`
- Profile/skill junction targets: `C:\Users\jerem\ziaflow-agents\ziaflow-hermes`
- Secondary engineering workspace: `C:\Users\jerem\Agents`
- Ollama local endpoint: `127.0.0.1:11434`
- These paths are from existing repository documentation and prior session findings; Codex should verify live junction targets before changing them.

## Repository, local Hermes, and cloud differences

- The repository is the documented source of truth for profiles, skills, data, and playbooks.
- Windows local Hermes is described as a runtime mirror projected through NTFS junctions.
- GCP production is documented as `hermes-gateway`, `34.70.205.142`, `us-central1-a`, and repository versioning/deployment parity has not been verified.
- Cloud deployment files exist under `ziaflow-hermes/cloud/`; they may differ from the live GCP host and must not be assumed identical.
- Model names and runtime caches in the repository may differ from live installed dependencies. Verify, do not infer parity.
- No live release comparison or upgrade was performed for this handoff.

## Existing pull requests and Linear/issue context

- Open in `ziaflow/ziaflow-agents`: PR 1, `feat(observability): correlate and redact agent traces`, head `codex/observability`, `https://github.com/ziaflow/ziaflow-agents/pull/1`
- Open in `ziaflow/ziaflow-agents`: PR 2, `Report queued Antigravity handoffs accurately`, draft, head `codex/fix-queued-handoff-status`, `https://github.com/ziaflow/ziaflow-agents/pull/2`
- No open issues were returned for `ziaflow/ziaflow-agents` during this handoff.
- Existing `AGENTS.md` sprint table references `ziaflow/astro-wind-zf-test` issues/PRs #56-60 and PRs #49, #53, #54. These are related operating backlog items, not this repository's open issues.
- The issue and PR context above is operationally relevant but does not authorize merging or deployment.

## Uncommitted and unpublished work

- The implementation is committed and published to the feature branch.
- The handoff file itself is currently uncommitted unless this section is committed before Codex resumes.
- No user uncommitted changes were present before the implementation commit.
- No broad repository-wide lint/test sweep was completed.

## Codex next priorities

1. Resolve repository security and reproducible-build blockers. Run a credential-safe Gitleaks-equivalent scan, inventory exact lock/dependency inputs, and fix only confirmed reproducible build issues.
2. Compare the Windows Hermes installation and ZiaFlow configuration with the official NousResearch upstream release. Verify junction targets and live-versus-repository differences without upgrading.
3. Prepare a pinned, reversible integration update that preserves existing profiles, skills, plugins, LM Studio routes, Sentry, LangSmith, and MCP integrations. No upgrade or deployment until parity and rollback are documented.

## Resume commands

```powershell
Set-Location C:\Users\jerem\.copilot\repos\copilot-worktrees\ziaflow-agents\ziaflow-probable-garbanzo
git switch ziaflow-fix-repo-issues
git pull --ff-only
git status --short --branch
git rev-parse HEAD
pnpm install --frozen-lockfile
pnpm run lint
pnpm run test:sentry
python langgraph_server/test_sentry_setup.py
python ziaflow-hermes/cloud/test_sentry_bootstrap.py
gh pr list --repo ziaflow/ziaflow-agents --state open
```

Do not merge, deploy, upgrade, rewrite history, or expose local runtime state.
