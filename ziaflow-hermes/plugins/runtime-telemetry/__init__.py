"""Passive runtime telemetry plugin; registers hooks and no tools."""

from .telemetry import RuntimeTelemetry


def register(ctx):
    telemetry = RuntimeTelemetry.from_hermes()
    for hook, callback in (
        ("pre_api_request", telemetry.pre_api_request),
        ("post_api_request", telemetry.post_api_request),
        ("api_request_error", telemetry.api_request_error),
        ("pre_auxiliary_call", telemetry.pre_auxiliary_call),
        ("post_auxiliary_call", telemetry.post_auxiliary_call),
        ("on_skill_lifecycle", telemetry.on_skill_lifecycle),
        ("on_session_end", telemetry.on_session_end),
    ):
        ctx.register_hook(hook, callback)
