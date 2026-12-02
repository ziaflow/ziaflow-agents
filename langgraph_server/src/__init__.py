"""Ziaflow Fleet LangGraph Agent Server."""

import os

import sentry_sdk


if dsn := (
    os.getenv("SENTRY_DSN_AGENTS")
    or os.getenv("SENTRY_DSN_HERMES")
    or os.getenv("SENTRY_DSN")
):
    sentry_sdk.init(
        dsn=dsn,
        environment=os.getenv("HERMES_ENV", "production"),
        release=os.getenv("HERMES_RELEASE"),
        traces_sample_rate=float(os.getenv("SENTRY_TRACES_SAMPLE_RATE", "0.1")),
        send_default_pii=False,
        include_local_variables=False,
        max_request_body_size="never",
        data_collection={"gen_ai": {"inputs": False, "outputs": False}},
        ca_certs=os.getenv("SENTRY_CA_CERTS") or os.getenv("SSL_CERT_FILE"),
    )
