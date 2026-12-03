# Offline observability verification

Run from this worktree root:

```powershell
python -B -m unittest discover -s tests -v
```

The suite injects a fake `sentry_sdk`, mocks every subprocess boundary, and patches socket, HTTP, HTTPS, and `urllib` connection entry points to fail closed. It does not need `sentry-sdk`, PyYAML, provider credentials, a provider model, or network access. It does not emit synthetic Sentry events, edit interactive settings, or write runtime state.

The checks cover privacy hooks for errors and transactions, disabled GenAI input/output collection, bounded trace sampling, supplied-only environment/release metadata, job/profile/runtime/release correlation, numeric token-usage preservation, mocked missing-credential and unavailable-model failures, the three-turn Hermes limit, timeout validation, and subprocess shell boundaries.

The unavailable-credential and unavailable-model cases are contract tests at the mocked `subprocess.run` boundary. They do not claim provider integration coverage.

Raw text under the allowlisted correlation and structural metadata keys is treated as trusted operational metadata and is preserved. Callers must never place user content, credentials, or other untrusted values in those keys.
