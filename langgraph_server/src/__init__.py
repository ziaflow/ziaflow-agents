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
        traces_sample_rate=1.0,
        send_default_pii=False,
        data_collection={"gen_ai": {"inputs": True, "outputs": True}},
        ca_certs=os.getenv("SENTRY_CA_CERTS") or os.getenv("SSL_CERT_FILE"),
    )
