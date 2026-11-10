import os
import sentry_sdk

ca_cert = r"C:\Users\jerem\AppData\Roaming\gcloud\roots.pem"
if os.path.exists(ca_cert):
    os.environ["SSL_CERT_FILE"] = ca_cert

dsn = os.environ.get(
    "SENTRY_DSN_HERMES",
    os.environ.get("SENTRY_DSN", "https://984194c0fce981f464acc1ee902ba3d5@o4512386585591808.ingest.us.sentry.io/4512387753181184")
)

sentry_sdk.init(
    dsn=dsn,
    traces_sample_rate=1.0,
    environment=os.environ.get("HERMES_ENV", "development"),
    release="ziaflow-agents@1.0.0",
    ca_certs=ca_cert if os.path.exists(ca_cert) else None,
)

print("Sentry initialized with Tracing enabled (traces_sample_rate=1.0).")

with sentry_sdk.start_transaction(op="agent.execution", name="Ziaflow Agents Pipeline Verification"):
    with sentry_sdk.start_span(op="agent.task", description="Verification Step - Division Calculation") as span:
        span.set_data("component", "test_runner")
        span.set_data("runtime", "python")
        print("Sentry transaction and span active. Triggering test exception...")

        try:
            division_by_zero = 1 / 0
        except ZeroDivisionError as e:
            event_id = sentry_sdk.capture_exception(e)
            print(f"Captured exception in Sentry trace! Event ID: {event_id}")

# Flush events to Sentry ingest endpoint
print("Flushing Sentry transport buffer...")
sentry_sdk.flush()
print("Sentry trace & exception buffer flushed successfully.")
