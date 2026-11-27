# ZIA-12 dispatcher review

This branch is an offline prototype. It does not install a trigger, authenticate authorization, or enable a schedule. The caller must be trusted to verify authorization and invoke with `--authorized`; the flag is an assertion, not an access-control mechanism. It supplies the original Linear issue identifier and must never dispatch comment events. The dispatcher rejects an explicitly supplied comment event and its own result marker; existing external triggers still need review before activation.

The first execution uses the issue identifier and `initial` as its durable identity. A separately authorized rerun uses a new `--execution` value. Do not reuse an execution value for different instructions. The primary-key insert and conditional updates require a shared PostgREST `agent_handoffs` table with appropriate service permissions. Without it, dispatch fails closed. Old JSONL audit files are not a claim store.

For authorized result delivery, pass `--linear-issue` with the same issue ID as `--task-id`. Repeating the same invocation can retry a Linear response that included Orca's replayable write ID; it does not run completed work again. A timeout, unconfirmed write without a replay ID, process crash while sending, or uncertain execution stops for human reconciliation. There is no automatic recovery of stuck running claims.

Only approved result fields are stored: success, bounded numeric exit code and duration, and the literal synthetic signal `READY` when the full output exactly matches it. Arbitrary model output is discarded. Model results are not independently verified merely because a process exits successfully. Orca availability in the actual deployment context, PostgREST filter behavior, authenticated assignment provenance and Linear delivery must be verified before approval to activate.

## Controlled integration test for separate approval

1. Select a non-production PostgreSQL/PostgREST endpoint and isolated role, explicitly verify its host and database, and create a disposable `agent_handoffs` table matching the existing migration. Never point this test at production Supabase.
2. In a disposable test process, set only temporary environment credentials for that endpoint. Use one synthetic assignment ID and the fixed `echo READY` instruction; issue parallel duplicate submissions and verify one execution, one claim row and matching structured evidence. Exercise a definite failure, a timeout and a rejected comment event, using distinct explicitly authorized execution IDs. Record sanitized response status, claim IDs and counts.
3. To validate real delivery, obtain separate approval for one clearly labeled test comment on the existing ZIA-12 issue. Before posting, verify the dispatcher process can read the issue using Orca and that the trigger is disabled or rejects comments. Post one result, inspect it by ID, and confirm that repeating the submission does not create another comment or rerun execution.
4. Exercise ambiguous delivery in an isolated mocked Orca process: replay the same returned write ID once, verify the same body and issue, and show that a timeout or missing replay ID stops without reposting. Do not induce ambiguous writes against live Linear.
5. Inspect the test issue and disposable database, preserve sanitized evidence, and remove only the explicitly identified disposable test resources. Do not enable schedules, restart Hermes, deploy, or merge. Stop and reconcile manually on any unexpected identity, duplicate, or uncertain state.

For steps 1–2, after approval to pull the two images, the following PowerShell commands create isolated local containers with synthetic credentials. Stop if either container name already exists or the endpoint/port is in use. The table is disposable and deliberately omits production RLS; testing it does not establish production permissions.

```powershell
docker inspect zia12-isolated-db zia12-isolated-rest
# Proceed only when both names are absent.
docker run -d --name zia12-isolated-db -e POSTGRES_PASSWORD=synthetic-only -p 127.0.0.1:55433:3000 postgres:16
docker exec zia12-isolated-db pg_isready -U postgres
# Wait until pg_isready succeeds.
docker exec zia12-isolated-db psql -U postgres -d postgres -v ON_ERROR_STOP=1 -c "CREATE TABLE public.agent_handoffs (id uuid PRIMARY KEY, task_id text NOT NULL, source_agent text NOT NULL, target_agent text NOT NULL, handoff_type text NOT NULL, state text NOT NULL, retry_count integer NOT NULL DEFAULT 0, max_retries integer NOT NULL DEFAULT 2, timeout_seconds integer NOT NULL DEFAULT 90, payload jsonb DEFAULT '{}'::jsonb, error_message text, created_at timestamptz DEFAULT now(), updated_at timestamptz DEFAULT now(), completed_at timestamptz);"
docker run -d --name zia12-isolated-rest --network container:zia12-isolated-db -e PGRST_DB_URI=postgres://postgres:synthetic-only@127.0.0.1:5432/postgres -e PGRST_DB_SCHEMAS=public -e PGRST_DB_ANON_ROLE=postgres postgrest/postgrest:v12.2.3
# Run from this branch; wait until the local API is ready.
$env:SUPABASE_URL='http://127.0.0.1:55433'
$env:ZIA12_LOCAL_POSTGREST='1'
python -B -m unittest discover -s tests -p test_linear_dispatch_postgrest.py -v
Remove-Item Env:SUPABASE_URL,Env:ZIA12_LOCAL_POSTGREST
# After reviewing evidence, stop and remove only these disposable containers.
docker stop zia12-isolated-rest zia12-isolated-db
docker rm zia12-isolated-rest zia12-isolated-db
```

The integration test mocks the executor and never invokes Orca or writes Linear; it leaves its one synthetic row in the disposable container until that container is removed. The remaining scenarios in steps 2–4 require the listed mocked tests and separately approved live-comment procedure; they are not proven by this one integration test.

Offline checks:

```text
python -B -m unittest discover -s tests -p test_linear_dispatch_acceptance.py -v
python -B -m unittest discover -s tests -p test_agent_dispatch.py -v
python -B -m unittest discover -s ziaflow-hermes/scripts -p test_agent_dispatch_logs.py -v
```

