import os
import sentry_sdk

ca_cert = r"C:\Users\jerem\AppData\Roaming\gcloud\roots.pem"
if os.path.exists(ca_cert):
    os.environ["SSL_CERT_FILE"] = ca_cert

sentry_sdk.init(
    dsn="https://984194c0fce981f464acc1ee902ba3d5@o4512386585591808.ingest.us.sentry.io/4512387753181184",
    ca_certs=ca_cert if os.path.exists(ca_cert) else None,
)

print("Sentry initialized successfully. Triggering division by zero...")

try:
    division_by_zero = 1 / 0
except ZeroDivisionError as e:
    event_id = sentry_sdk.capture_exception(e)
    print(f"Captured exception in Sentry! Event ID: {event_id}")

# Flush events to Sentry ingest endpoint
sentry_sdk.flush()
print("Sentry buffer flushed successfully.")
