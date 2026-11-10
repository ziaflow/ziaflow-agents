import os

import sentry_sdk


def scrub_event(event, _hint):
    event.pop("user", None)
    event.pop("request", None)
    event.pop("extra", None)

    for breadcrumb in event.get("breadcrumbs", {}).get("values", []):
        breadcrumb.pop("data", None)
        breadcrumb.pop("message", None)

    for value in event.get("exception", {}).get("values", []):
        value["value"] = "[REDACTED]"

    if "logentry" in event:
        event["logentry"] = {"message": "Hermes runtime error"}
    event.pop("message", None)

    if correlation_id := os.getenv("SENTRY_CORRELATION_ID"):
        event.setdefault("tags", {})["correlation_id"] = correlation_id
    return event


if dsn := os.getenv("SENTRY_DSN_HERMES"):
    sentry_sdk.init(
        dsn=dsn,
        environment=os.getenv("HERMES_ENV", "production"),
        release=os.getenv("HERMES_RELEASE"),
        send_default_pii=False,
        include_local_variables=False,
        max_request_body_size="never",
        traces_sample_rate=0,
        before_send=scrub_event,
    )
