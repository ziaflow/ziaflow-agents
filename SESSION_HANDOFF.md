# Privacy-safe offline observability handoff

## Scope and base

- Worktree: `C:\Users\jerem\ziaflow-agents\.worktrees\privacy-safe-tests`
- Verified starting `HEAD` and merge base: `010f19e52f4ac55cb9a5b8cca2c2094c15e8d203`
- Starting worktree was clean.
- Changes are limited to the user-approved application files plus `tests/`, `docs/`, and this handoff. No profiles, skills, credentials, live config, integrations, or deployment files were changed.
- No commit, push, external message, provider call, Sentry event, install, or interactive setting edit was performed.

## Implemented

- Added recursive event/transaction scrubbing to all three Sentry initializers. It removes user/request/content/credential fields, redacts error, transaction, message, and span descriptions, drops unknown scalar data, and preserves only structural telemetry, job/profile/runtime/release correlation, and finite numeric input/output/cache/total token usage (including standard dotted GenAI usage keys).
- Added both `before_send` and `before_send_transaction`; disabled GenAI input/output collection; retained bounded sampling (`0.2`, `0`, `0.2`); made Sentry optional; and stopped fabricating environment/release values.
- Removed the dispatcher's process-level `SSL_CERT_FILE` mutation.
- Enforced the existing three-turn Hermes limit and added positive, finite, `<= 90` timeout validation at dispatcher and direct subprocess entry points before state logging or process creation.
- Added optional Hermes `job_id` correlation and explicit job/profile/runtime child environment metadata while preserving only caller-supplied release/environment values. Failed handoff Sentry capture uses the same correlation metadata.
- Kept Orca and Hermes on `shell=False`; Windows `.cmd` and `.bat` Hermes workers are rejected with an instruction to select a native executable.
- Added an offline stdlib `unittest` suite with fake Sentry, mocked subprocess outcomes for missing credentials and unavailable models, and fail-closed socket/HTTP/HTTPS/urllib network patches.
- Added default 90-second success and timeout-expiry coverage, deterministic Orca executable resolution, child-environment/fake-scope correlation coverage, and `.cmd`/`.bat` rejection coverage without real state writes.
- Updated the existing LangGraph and cloud tests and added `docs/offline-observability-verification.md`.

Raw text under allowlisted correlation/structural metadata keys is trusted operational metadata and remains unsanitized; callers must not put user content or credentials in those keys.

## Final independent verification by Hermes

- `python -B -m unittest discover -s tests -v`: exit 0; Ran 13 tests in 4.193s; OK. This supersedes the earlier seven-pass/one-fail run below.
- The two updated colocated legacy tests were run together using a stdlib importlib/unittest runner with cleared environment, fake sentry_sdk, and blocked socket connections: exit 0; Ran 2 tests in 0.002s; OK.
- AST syntax checks passed for six Python files. `git diff --check`: exit 0, line-ending warnings only.
- AGENTS.md was not changed: its approval prompt timed out and the blocked edit was not retried. An approved stable-rules update is still pending.
- No merge, commit, push, deployment, live configuration, credential, schedule, or profile changes were made. The canonical checkout and older observability worktree were preserved.

Remaining review gates: fake SDK tests do not verify real SDK compatibility or deployed-runtime consumption of child metadata. Subprocess mocks do not prove descendant-process termination or actual runtime turn enforcement. Cloud/LangGraph event tags still depend on runtime instrumentation. The separate handoff state store may retain raw error strings; Sentry scrubbing does not sanitize that store. Windows .cmd/.bat rejection is an intentional compatibility change requiring a verified native executable before rollout. Reconcile with the older observability branch and canonical uncommitted LangGraph changes before integration.

## Hermes-reported verification before follow-up fixes

Hermes independently reported running `python -B -m unittest discover -s tests -v`: seven tests passed and `test_orca_keeps_untrusted_command_parts_out_of_a_shell` failed because `shutil.which` resolved the installed Orca path. The fixture now mocks that lookup. This is reported external evidence, not a test run performed in this sandbox, and it predates the remaining follow-up changes.

## Verification performed in this sandbox

Default command attempted:

```text
> python -B -m unittest discover -s tests -v
did not find executable at 'C:\Users\jerem\AppData\Local\hermes\tools\python-3.14.9+20261021-win32-x64\python.exe': Access is denied.

exit_code: 1
```

Interpreter fallback check:

```text
> py -0p
No installed Pythons found!

exit_code: 0
```

Static diff check:

```text
> git diff --check
warning: in the working copy of 'SESSION_HANDOFF.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'langgraph_server/src/__init__.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'langgraph_server/test_sentry_setup.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'ziaflow-hermes/cloud/sentry_bootstrap.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'ziaflow-hermes/cloud/test_sentry_bootstrap.py', LF will be replaced by CRLF the next time Git touches it

exit_code: 0
```

The allowed-path audit printed `PATH_SCOPE_OK` and exited `0`; final `HEAD` remained `010f19e52f4ac55cb9a5b8cca2c2094c15e8d203`.

The diff was manually reviewed after the failed executable run. `git diff --check` still exits zero with only line-ending warnings. The application diff contains only:

```text
langgraph_server/src/__init__.py
langgraph_server/test_sentry_setup.py
ziaflow-hermes/cloud/sentry_bootstrap.py
ziaflow-hermes/cloud/test_sentry_bootstrap.py
ziaflow-hermes/scripts/agent_dispatch.py
```

Untracked additions are limited to `tests/test_offline_observability.py` and `docs/offline-observability-verification.md`; this existing handoff file was replaced for this task.

## Gaps and risks

- The follow-up suite and legacy setup tests were not run in this sandbox, per instruction. Hermes' earlier seven-pass/one-fail result does not verify the follow-up changes; no current pass is claimed.
- Missing credentials and unavailable models are intentionally mocked subprocess contract cases, not provider integration tests.
- No real SDK compatibility, transport behavior, provider behavior, network behavior, or production runtime was exercised.
- Windows Hermes `.cmd`/`.bat` wrappers are intentionally rejected. Operators must configure a native executable; no interpreter is guessed.

## Resume

From a shell that can execute Python, run:

```powershell
python -B -m unittest discover -s tests -v
```

Use the default offline suite above. Hermes also verified the two updated colocated tests through an isolated importlib/unittest runner with cleared environment, fake sentry_sdk, and blocked socket connections. Do not run the cloud test directly in an uncontrolled environment: importing sentry_bootstrap can initialize a real installed SDK when a DSN is present.
