# Paused security and repository work — 2026-11-29

This is a review checkpoint, not an applied fix. Preserve the live checkout, dirty worktrees, live profiles and junctions. Do not commit this directory without a fresh secret review.

## Preserved material

- `candidate-security/`: sanitized review copies of the four affected files, synthetic test and file-level merge matrix. The original no-checkout Copilot recovery is at `C:\tmp\ziaflow-copilot-recovery-98dbd183`, commit `98dbd1834978521ec46ea150efa502af6d590190`. Its apparent deleted files reflect its no-checkout state; do not reset or check it out in place.
- `windows-fix-review.patch`: review patch for installed Hermes `tools/environments/local.py` and the existing untracked Windows regression test. The original source and test remain in the installed Hermes tree. The patch was reverse-checked in `C:\tmp\hermes-windows-regression-review`, where the regression passed (1 test, 9.05 seconds).
- Candidate synthetic security tests: 3 passed. They exercise Hermes environment expansion, dashboard environment settings and the Orca sync safety gate; they do not authenticate to services.
- The merge matrix records PR #1/#2 and ZIA-12 overlaps, the Windows worktree overlaps and existing dirty changes. PR status is a previous observation and may change.

## Findings and owner action

Four suspected credential-bearing fields were identified: Composio headers in `sync_mcp_and_prune.py` and coordinator config; dashboard basic-auth data in copywriter and SEO bot configs. Their validity, current use and unauthorized access were not established. Check service-side audit/access and exposure privately; assess revocation or rotation with the owner. Original values remain in existing source/history and may remain in runtime or Orca configuration. Do not put values in tickets or messages.

Two scan findings in sales and web request dumps were identified as `prompt_cache_key` metadata; four request dumps are tracked. Their broader sensitivity was not determined. Preserve them pending review.

The coordinator candidate uses `${COMPOSIO_API_KEY}`. An unset Hermes variable remains a literal placeholder, so validate provisioning before enabling. Dashboard candidates use blank YAML values and process environment variables `HERMES_DASHBOARD_BASIC_AUTH_PASSWORD_HASH` and `HERMES_DASHBOARD_BASIC_AUTH_SECRET`; verify both are provisioned per profile. Orca interpolation is unverified: the candidate skips syncing its Composio entry and preserves an existing entry, which may itself contain sensitive material. This is a safety gate, not a complete integration.

## Resume and rollback

Resume only when requested. Review candidate changes field by field against the exact target versions; never copy full profiles over live configs. Re-run synthetic tests in an isolated environment, verify secret provisioning and Orca behavior, then plan any approved live change separately. The two unpublished Git bundles for `cb71fcf8e46fad6b8cce12d7bc1678bfc4540f30` and `353f07683ab80639e450401f8a5dbe39c85a4412` must be transferred from the originating Linux workspace; do not recreate them. ZIA-32 remains a separate hosted Gemini repair.

No live security change was applied, so no production rollback is needed. To abandon this checkpoint, leave it unused; if later removal is desired, delete only this checkpoint directory after separately confirming its contents and retention. Never reset, clean, stash, or switch any live worktree to roll this back. If candidates are applied in a future authorized change, create a protected pre-change backup first and document the specific restoration procedure then; restoring old credential-bearing content can reintroduce exposure.
