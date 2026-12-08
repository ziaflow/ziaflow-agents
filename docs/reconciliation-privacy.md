# Privacy and telemetry reconciliation

Base: `010f19e52f4ac55cb9a5b8cca2c2094c15e8d203`.

- PR #1 `d4ebfe0f1f0b1f1c32497ca3457524c3bfcb598e`: current main already
  contains the cloud bootstrap and removal of its historical test credential.
  The older PR's dispatcher correlation changes need a separate reconciliation
  with the guarded dispatcher and are not included here.
- Privacy snapshot `28de49cc8c432bde32efc30b6919bcdd5394df86`: cloud and
  LangGraph Sentry filtering and their focused tests. Its dispatcher changes and
  dependent combined tests are excluded pending cross-branch reconciliation.
- Local workspace snapshot `4559fd8042e66d55079bd05c31c43e64bf73151d`:
  runtime telemetry plugin, usage report, exporter tests and documentation.
  Exporters require explicit opt-in; tests use synthetic data and fake transport.
  Completion-contract changes and graph tests are included. Queue acceptance
  coverage belongs to the reconciled dispatcher in PR #5, because current main
  does not implement its queue result contract.
- Generated state, local configuration, security checkpoint copies and
  rehearsal files are excluded.

The filtering tests establish behavior for their synthetic fixtures, not a
guarantee that every identifier supplied by a runtime is non-sensitive. Review
actual correlation identifier sources and production configuration before use.

Reconciled with the merged dispatcher: retain its restrictive event scrubber; runtime
telemetry now carries only a canonical UUIDv5 `HERMES_JOB_ID` claim identifier,
validated again by the exporter. Hook task IDs remain distinct from claim IDs.
Live runtime inputs and export activation remain separate validation gates.
