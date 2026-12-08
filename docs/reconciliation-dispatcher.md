# Dispatcher source reconciliation

Base: `010f19e52f4ac55cb9a5b8cca2c2094c15e8d203`.

- ZIA-12 `270c14443cd7a271477eb662fd1678718806229d`: durable claims,
  stable queue idempotency key, bounded execution, restricted evidence and
  mock-based duplicate, authorization and Linear writeback tests.
- PR #2 `8f8200c41daf05603fa2ca9effa9839784066967`: queue acceptance must
  remain distinct from completion. Its older API and tests do not match the
  guarded claim contract; equivalent state checks are in `test_agent_dispatch.py`.
- Dispatcher snapshot `591c683ef86da270cb92f0fb6dd724c1d6584551`: remote
  acceptance must identify the submitted task. A timeout, malformed response or
  partial configuration is uncertain, never a reason to append a second local
  queue entry. The snapshot's time-based idempotency key is not used.
- Privacy snapshot `28de49cc8c432bde32efc30b6919bcdd5394df86`: propagate
  the durable claim ID and profile to the child process as correlation metadata,
  and reject Windows batch wrappers instead of enabling a shell. A native
  executable must be configured on Windows before execution.

The `--authorized` flag is a caller assertion, not authentication. Trigger
provenance and real PostgREST permissions remain unverified. Tests use mocks or
in-memory SQLite and do not prove live queue execution or Linear delivery.
An uncertain claim requires manual reconciliation before another execution.
