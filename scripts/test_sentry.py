import os
import sys
import sentry_sdk

ca_cert = r"C:\Users\jerem\AppData\Roaming\gcloud\roots.pem"
if os.path.exists(ca_cert):
    os.environ["SSL_CERT_FILE"] = ca_cert

dsn = os.environ.get("SENTRY_DSN_HERMES") or os.environ.get("SENTRY_DSN")
if not dsn:
    env_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
    if os.path.exists(env_file):
        with open(env_file) as f:
            for line in f:
                line = line.strip()
                if line.startswith("SENTRY_DSN_HERMES=") or line.startswith("SENTRY_DSN="):
                    dsn = line.split("=", 1)[1].strip().strip('"\'')
                    if dsn:
                        break

if not dsn:
    print("Error: SENTRY_DSN_HERMES or SENTRY_DSN environment variable required.")
    sys.exit(1)

def scrub_test_event(event, hint):
    event.pop("user", None)
    return event

sentry_sdk.init(
    dsn=dsn,
    traces_sample_rate=1.0,
    send_default_pii=False,
    environment=os.environ.get("HERMES_ENV", "development"),
    release=os.environ.get("SENTRY_RELEASE", "ziaflow-agents@1.0.0"),
    ca_certs=ca_cert if os.path.exists(ca_cert) else None,
    before_send=scrub_test_event,
)

print("[✓] Sentry initialized with Tracing enabled (traces_sample_rate=1.0).")

with sentry_sdk.start_transaction(op="agent.execution", name="Ziaflow Agents Pipeline Verification"):
    with sentry_sdk.start_span(op="agent.task", description="Verification Step - Division Calculation") as span:
        span.set_data("component", "test_runner")
        span.set_data("runtime", "python")
        print("[✓] Sentry transaction and span active. Triggering test exception...")

        try:
            division_by_zero = 1 / 0
        except ZeroDivisionError as e:
            event_id = sentry_sdk.capture_exception(e)
            print(f"[✓] Captured exception in Sentry trace! Event ID: {event_id}")

print("Flushing Sentry transport buffer...")
sentry_sdk.flush()
print("[✓] Sentry trace & exception buffer flushed successfully.")
