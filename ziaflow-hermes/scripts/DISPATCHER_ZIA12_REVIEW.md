# ZIA-12 dispatcher review

This branch is an offline prototype. It does not install a trigger, authorize assignments, or enable a schedule. A trusted caller supplies the original Linear issue identifier and must only call the dispatcher for an authorized assignment, never for comment events. The dispatcher rejects an explicitly supplied comment event and its own result marker; existing external triggers still need review before activation.

The first execution uses the issue identifier and `initial` as its durable identity. A separately authorized rerun uses a new `--execution` value. Do not reuse an execution value for different instructions. The primary-key insert and conditional updates require a shared PostgREST `agent_handoffs` table with appropriate service permissions. Without it, dispatch fails closed. Old JSONL audit files are not a claim store.

For authorized result delivery, pass `--linear-issue` with the same issue ID as `--task-id`. Repeating the same invocation can retry a Linear response that included Orca's replayable write ID; it does not run completed work again. A timeout, unconfirmed write without a replay ID, process crash while sending, or uncertain execution stops for human reconciliation. There is no automatic recovery of stuck running claims.

Output is truncated and common credential patterns are redacted; this is not a guarantee that arbitrary output is free of secrets or personal data. Use only with suitable read-only tasks and review this policy before live use. Model results are not independently verified merely because a process exits successfully. Orca availability, PostgREST filter behavior and Linear delivery must be verified in the intended runtime before approval to activate.

Offline checks:

```text
python -B -m unittest discover -s tests -p test_linear_dispatch_acceptance.py -v
python -B -m unittest discover -s tests -p test_agent_dispatch.py -v
python -B -m unittest discover -s ziaflow-hermes/scripts -p test_agent_dispatch_logs.py -v
```

