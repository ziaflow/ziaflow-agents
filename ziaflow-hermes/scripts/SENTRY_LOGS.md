# Dispatcher Sentry telemetry

With `SENTRY_DSN_HERMES` set and the SDK available, a failure recorded through the local fallback audit path captures the fixed error event `Agent handoff failed`. It contains no task ID, agent names, handoff type, error text, tags, or attachments. The event filter reconstructs that event from fixed values and drops all other events, including exceptions and nested context. A successful Supabase audit write retains its existing behavior and returns before this fallback event is captured.

Structured lifecycle logs require `ZIAFLOW_SENTRY_LOGS=1` as well as the DSN. Their fixed message is `Agent dispatch lifecycle`; the only attributes are `dispatch.state` (`running`, `queued`, `completed`, `failed`, `other`) and `dispatch.target` (`hermes`, `orca`, `antigravity`, `other`). Unexpected values become `other`. The log filter drops other messages and reconstructs allowed attributes, so nested scope data is not exported. A queued task is not reported as completed.

Each log receives a fresh random trace ID rather than inheriting trace context. The SDK adds its severity attributes during serialization. Invalid timestamps are replaced with the current time.

The dispatcher disables default and automatically enabled SDK integrations, tracing, and client reports. Its Sentry environment and release are fixed labels. Telemetry failures are ignored by dispatch. On normal CLI exit, including a nonzero dispatch exit, the CLI attempts a flush with a two-second timeout; delivery is best effort and abrupt termination cannot flush. Importing the module does not register a dispatcher exit flush; an embedding application manages its own lifecycle.

These safeguards apply to this local dispatcher Sentry setup only. Existing stdout, local audit and queue records, and Supabase audit records retain their existing contents and may contain sensitive information. No cloud or profile configuration is changed.

Run offline tests with `python -m unittest discover -s ziaflow-hermes/scripts -p test_agent_dispatch_logs.py -v`. They use a real SDK with test transports, including a subprocess that verifies exit delivery without an explicit test flush; no events are sent to Sentry.
