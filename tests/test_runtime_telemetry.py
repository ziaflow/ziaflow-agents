from __future__ import annotations

import importlib.util
import json
import os
import uuid
from unittest.mock import patch
import sys
import tempfile
import threading
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


telemetry = load_module(
    "runtime_telemetry_impl",
    ROOT / "ziaflow-hermes" / "plugins" / "runtime-telemetry" / "telemetry.py",
)
usage_report = load_module(
    "runtime_usage",
    ROOT / "ziaflow-hermes" / "scripts" / "runtime_usage.py",
)


class RuntimeTelemetryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.home = Path(self.temp.name) / "profiles" / "analytics-monitor"
        self.config = {"skills": {"auto_load": ["analytics", "shared:seo"]}}
        self.subject = telemetry.RuntimeTelemetry(
            lambda: self.home,
            lambda home: home.name,
            lambda: self.config,
        )

    def tearDown(self):
        self.temp.cleanup()

    def records(self):
        records = []
        for path in (self.home / "logs" / "runtime-telemetry").glob("*.jsonl"):
            records.extend(json.loads(line) for line in path.read_text(encoding="utf-8").splitlines())
        return records

    @staticmethod
    def request(**extra):
        base = {
            "api_request_id": "turn-1:api:1",
            "session_id": "session-1",
            "turn_id": "turn-1",
            "task_id": "task-1",
            "provider": "anthropic",
            "model": "claude-sonnet",
            "retry_count": 0,
            "started_at": 100.0,
            "approx_input_tokens": 250,
        }
        base.update(extra)
        return base

    def test_dispatcher_claim_correlation_is_validated(self):
        claim = str(uuid.uuid5(uuid.NAMESPACE_URL, "synthetic-claim"))
        for value, expected in ((claim, claim), ("private@example.com", None)):
            with self.subTest(value=value), patch.dict(os.environ, {"HERMES_JOB_ID": value}):
                request = self.request()
                self.subject.pre_api_request(**request)
                self.subject.post_api_request(**request)
            started, completed = self.records()[-2:]
            self.assertEqual(started["job_id"], expected)
            self.assertEqual(completed["job_id"], expected)

    def test_normal_attempt_preserves_source_id_and_usage_semantics(self):
        request = self.request()
        self.subject.pre_api_request(**request)
        self.subject.post_api_request(
            **request,
            context_length=1_000,
            usage={
                "input_tokens": 200,
                "output_tokens": 20,
                "cache_read_tokens": 50,
                "cache_write_tokens": 0,
                "reasoning_tokens": 0,
                "prompt_tokens": 250,
                "total_tokens": 270,
            },
        )
        started, completed = self.records()
        self.assertEqual(started["api_request_id"], completed["api_request_id"])
        self.assertEqual(completed["source_api_request_id"], "turn-1:api:1")
        self.assertEqual(completed["profile"], "analytics-monitor")
        self.assertEqual(completed["context_measurement"], "estimated")
        self.assertEqual(completed["context_utilization_percent"], 25.0)
        self.assertEqual(completed["usage"]["input_tokens"], 200)
        self.assertEqual(completed["usage"]["cache_read_tokens"], 50)
        self.assertIsNone(completed["usage"]["cache_write_tokens"])
        self.assertNotIn("prompt_tokens", completed["usage"])

    def test_normalized_zero_usage_is_null_but_explicit_zero_is_preserved(self):
        normalized = telemetry.RuntimeTelemetry(lambda: self.home)
        normalized.pre_api_request(**self.request())
        normalized.post_api_request(
            **self.request(),
            usage={"input_tokens": 0, "output_tokens": 0, "prompt_tokens": 0, "total_tokens": 0},
        )
        self.assertIsNone(self.records()[-1]["usage"]["input_tokens"])
        self.assertIsNone(self.records()[-1]["usage"]["output_tokens"])

        explicit = telemetry.RuntimeTelemetry(lambda: self.home)
        explicit.pre_api_request(**self.request(started_at=101.0))
        explicit.post_api_request(
            **self.request(started_at=101.0), usage={"input_tokens": 0, "output_tokens": 0}
        )
        self.assertEqual(self.records()[-1]["usage"]["input_tokens"], 0)
        self.assertEqual(self.records()[-1]["usage"]["output_tokens"], 0)

    def test_completion_preserves_hook_timing_for_main_auxiliary_and_errors(self):
        for pre, post in ((self.subject.pre_api_request, self.subject.post_api_request),
                          (self.subject.pre_api_request, self.subject.api_request_error),
                          (self.subject.pre_auxiliary_call, self.subject.post_auxiliary_call)):
            request = self.request()
            pre(**request)
            post(**request, ended_at=102.5, api_duration=2.5)
            completed = self.records()[-1]
            self.assertEqual(completed["started_at"], 100.0)
            self.assertEqual(completed["ended_at"], 102.5)
            self.assertEqual(completed["api_duration"], 2.5)

    def test_invalid_hook_timing_does_not_drop_completion(self):
        for value in (None, True, -1, float("nan"), float("inf"), 10**400, "PRIVATE"):
            self.subject.post_api_request(started_at=value, ended_at=value, api_duration=value)
            completed = self.records()[-1]
            for field in ("started_at", "ended_at", "api_duration"):
                self.assertIsNone(completed[field])

    def test_missing_and_invalid_usage_stays_null(self):
        self.subject.pre_api_request(**self.request())
        self.subject.post_api_request(
            **self.request(),
            usage={"input_tokens": -1, "output_tokens": 1.5, "cache_read_tokens": True},
        )
        usage = self.records()[-1]["usage"]
        self.assertTrue(all(value is None for value in usage.values()))

    def test_retries_and_interleaved_sessions_get_distinct_attempt_ids(self):
        a0 = self.request(session_id="a", retry_count=0)
        b0 = self.request(session_id="b", turn_id="turn-b", retry_count=0)
        self.subject.pre_api_request(**a0)
        self.subject.pre_api_request(**b0)
        self.subject.post_api_request(**a0, usage={"input_tokens": 3, "output_tokens": 1})
        self.subject.post_api_request(**b0, usage=None)

        a_retry0 = self.request(session_id="a", retry_count=0, started_at=100.5)
        self.subject.pre_api_request(**a_retry0)
        self.subject.api_request_error(
            **a_retry0,
            error={"type": "RateLimitError", "message": "secret prompt"},
            reason="rate_limit",
            retryable=True,
        )
        a1 = self.request(session_id="a", retry_count=1, started_at=101.0)
        self.subject.pre_api_request(**a1)
        self.subject.post_api_request(**a1, usage={"input_tokens": 10, "output_tokens": 2})
        completed = [record for record in self.records() if record["record_type"] == "inference.completed"]
        self.assertEqual(len({record["api_request_id"] for record in completed}), 4)
        self.assertEqual([record["outcome"] for record in completed].count("failure"), 1)
        self.assertEqual(next(record for record in completed if record["outcome"] == "failure")["failure_reason"], "rate_limit")
        self.assertEqual({record["session_id"] for record in completed}, {"a", "b"})
        self.assertEqual(next(record for record in completed if record["session_id"] == "b")["turn_id"], "turn-b")
        serialized = json.dumps(completed)
        self.assertNotIn("secret prompt", serialized)

    def test_pending_correlation_uses_session_turn_and_started_at(self):
        missing_a = self.request(api_request_id=None, session_id="a", turn_id="turn-a", started_at=10.0)
        missing_b = self.request(api_request_id=None, session_id="b", turn_id="turn-b", started_at=10.0)
        reused_old = self.request(session_id="a", turn_id="turn-a", started_at=20.0, approx_input_tokens=20)
        reused_new = self.request(session_id="a", turn_id="turn-a", started_at=21.0, approx_input_tokens=21)
        for request in (missing_a, missing_b, reused_old, reused_new):
            self.subject.pre_api_request(**request)

        self.subject.post_api_request(**missing_b, usage=None)
        without_retry = dict(reused_old)
        without_retry.pop("retry_count")
        self.subject.post_api_request(**without_retry, usage=None)
        completed = [record for record in self.records() if record["record_type"] == "inference.completed"]
        self.assertEqual(completed[0]["session_id"], "b")
        self.assertEqual(completed[1]["estimated_input_tokens"], 20)

        self.subject.post_api_request(api_request_id=None, started_at=10.0, usage=None)
        self.assertEqual(len(self.subject._pending), 2)

    def test_attempt_ids_are_namespaced_but_same_attempt_terminal_deduplicates(self):
        other = telemetry.RuntimeTelemetry(lambda: self.home, lambda home: home.name)
        request = self.request()
        self.subject.pre_api_request(**request)
        other.pre_api_request(**request)
        self.subject.post_api_request(**request, usage=None)
        other.post_api_request(**request, usage=None)
        self.subject.post_api_request(**request, usage=None)
        completed = [record for record in self.records() if record["record_type"] == "inference.completed"]
        self.assertNotEqual(completed[0]["api_request_id"], completed[1]["api_request_id"])
        self.assertEqual(completed[0]["api_request_id"], completed[2]["api_request_id"])
        report = usage_report.build_report([self.home / "logs" / "runtime-telemetry"])
        self.assertEqual(report["groups"][0]["request_count"], 2)
        self.assertEqual(report["diagnostics"]["duplicate_terminal_records"], 1)

    def test_auxiliary_attempt_is_separately_labeled(self):
        request = self.request(api_request_id="aux-1", aux_task="title_generation")
        self.subject.pre_auxiliary_call(**request)
        self.subject.post_auxiliary_call(
            **request,
            usage={"input_tokens": 5, "output_tokens": 1},
            error="raw exception with secret",
            error_type="TimeoutError",
        )
        completed = self.records()[-1]
        self.assertEqual(completed["attempt_kind"], "auxiliary")
        self.assertEqual(completed["aux_task"], "title_generation")
        self.assertEqual(completed["outcome"], "failure")
        self.assertNotIn("raw exception", json.dumps(completed))

    def test_nested_payloads_urls_paths_and_raw_errors_are_never_emitted(self):
        request = self.request(
            request={"body": {"messages": [{"content": "PROMPT"}], "api_key": "SECRET"}},
            response={"assistant_message": {"content": "RESPONSE"}},
            base_url="https://example.invalid/token",
            arbitrary={"nested": {"password": "PASSWORD"}},
        )
        self.subject.pre_api_request(**request)
        self.subject.api_request_error(
            **request,
            error={"type": "BadRequest", "message": "C:\\private\\file and SECRET"},
        )
        payload = json.dumps(self.records())
        for forbidden in ("PROMPT", "RESPONSE", "SECRET", "PASSWORD", "example.invalid", "private\\\\file"):
            self.assertNotIn(forbidden, payload)

    def test_arbitrary_error_type_and_reason_are_omitted(self):
        request = self.request()
        self.subject.pre_api_request(**request)
        self.subject.api_request_error(
            **request,
            error_type="TimeoutError password=SECRET",
            reason="credentials SECRET",
        )
        completed = self.records()[-1]
        self.assertIsNone(completed["error_type"])
        self.assertIsNone(completed["failure_reason"])
        self.assertNotIn("SECRET", json.dumps(completed))

    def test_skill_sources_and_unknown_vs_empty_configuration(self):
        self.subject.on_skill_lifecycle(
            action="loaded", skill_name="analytics", provenance="local", task_id="session-1", session_id=""
        )
        self.subject.on_skill_lifecycle(
            action="loaded", skill_name="other", provenance="external", task_id="task-1", session_id="session-1"
        )
        records = self.records()
        self.assertEqual(records[0]["load_kind"], "configured_startup_injection_candidate")
        self.assertEqual(records[1]["load_kind"], "session_correlated_load")
        self.assertEqual(records[0]["attribution_basis"], "inferred")
        self.assertEqual(records[1]["attribution_basis"], "inferred")
        self.assertEqual(records[0]["configured_auto_load"], ["analytics", "shared:seo"])

        unknown = telemetry.RuntimeTelemetry(lambda: self.home, config_loader=lambda: (_ for _ in ()).throw(OSError()))
        unknown.on_skill_lifecycle(action="loaded", skill_name="x")
        self.assertIsNone(self.records()[-1]["configured_auto_load"])

        empty = telemetry.RuntimeTelemetry(lambda: self.home, config_loader=lambda: {})
        empty.on_skill_lifecycle(action="loaded", skill_name="x")
        self.assertEqual(self.records()[-1]["configured_auto_load"], [])

    def test_concurrent_append_produces_complete_unique_lines(self):
        writers = [telemetry.JsonlWriter(lambda: self.home), telemetry.JsonlWriter(lambda: self.home)]
        count = 200

        def write(index):
            record = {
                "schema": telemetry.SCHEMA,
                "schema_version": 1,
                "record_id": str(index),
                "record_type": "test",
            }
            self.assertTrue(writers[index % 2].append(record))

        threads = [threading.Thread(target=write, args=(index,)) for index in range(count)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        records = self.records()
        self.assertEqual(len(records), count)
        self.assertEqual(len({record["record_id"] for record in records}), count)

    def test_unwritable_home_fails_open(self):
        blocked = Path(self.temp.name) / "not-a-directory"
        blocked.write_text("file", encoding="utf-8")
        subject = telemetry.RuntimeTelemetry(lambda: blocked)
        subject.pre_api_request(**self.request())
        subject.post_api_request(**self.request(), usage=None)

    def test_pending_state_is_bounded_and_expires(self):
        original_limit = telemetry.MAX_PENDING_ATTEMPTS
        original_ttl = telemetry.PENDING_TTL_SECONDS
        now = [0.0]
        telemetry.MAX_PENDING_ATTEMPTS = 2
        telemetry.PENDING_TTL_SECONDS = 10
        try:
            subject = telemetry.RuntimeTelemetry(lambda: self.home, clock=lambda: now[0])
            for index in range(3):
                subject.pre_api_request(**self.request(api_request_id=f"request-{index}", started_at=index))
            self.assertEqual(len(subject._pending), 2)
            now[0] = 11.0
            subject.pre_api_request(**self.request(api_request_id="request-new", started_at=11))
            self.assertEqual(len(subject._pending), 1)
        finally:
            telemetry.MAX_PENDING_ATTEMPTS = original_limit
            telemetry.PENDING_TTL_SECONDS = original_ttl


class RuntimeUsageReportTests(unittest.TestCase):
    def test_report_deduplicates_terminals_and_reports_bad_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            path = directory / "runtime.jsonl"
            record = {
                "schema": telemetry.SCHEMA,
                "schema_version": 1,
                "record_type": "inference.completed",
                "api_request_id": "attempt-1",
                "profile": "analytics-monitor",
                "session_id": "s",
                "provider": "openai",
                "model": "gpt",
                "attempt_kind": "main",
                "aux_task": None,
                "outcome": "success",
                "usage": {"input_tokens": 10, "output_tokens": None},
            }
            with path.open("wb") as handle:
                line = json.dumps(record).encode()
                handle.write(line + b"\n" + line + b"\n")
                handle.write(b"{bad json}\n")
                handle.write(b'{"partial":true}')
            report = usage_report.build_report([directory])
            diagnostics = report["diagnostics"]
            self.assertEqual(diagnostics["duplicate_terminal_records"], 1)
            self.assertEqual(diagnostics["malformed_lines"], 1)
            self.assertEqual(diagnostics["truncated_lines"], 1)
            self.assertEqual(diagnostics["unreadable_files"], 0)
            group = report["groups"][0]
            self.assertEqual(group["request_count"], 1)
            self.assertEqual(group["usage_sums"]["input_tokens"], 10)
            self.assertEqual(group["usage_coverage"]["input_tokens"], 1)
            self.assertEqual(group["usage_coverage"]["output_tokens"], 0)
            self.assertEqual(report["compression"]["availability"], "unavailable")


class PluginRegistrationTests(unittest.TestCase):
    def test_plugin_registers_hooks_only(self):
        package_name = "runtime_telemetry_plugin_test"
        package_dir = ROOT / "ziaflow-hermes" / "plugins" / "runtime-telemetry"
        spec = importlib.util.spec_from_file_location(
            package_name,
            package_dir / "__init__.py",
            submodule_search_locations=[str(package_dir)],
        )
        package = importlib.util.module_from_spec(spec)
        sys.modules[package_name] = package
        assert spec.loader is not None
        spec.loader.exec_module(package)

        class Context:
            def __init__(self):
                self.hooks = []

            def register_hook(self, name, callback):
                self.hooks.append((name, callback))

        context = Context()
        original = package.RuntimeTelemetry.from_hermes
        package.RuntimeTelemetry.from_hermes = classmethod(
            lambda cls: telemetry.RuntimeTelemetry(lambda: Path(tempfile.gettempdir()))
        )
        try:
            package.register(context)
        finally:
            package.RuntimeTelemetry.from_hermes = original
        self.assertEqual(len(context.hooks), 7)
        self.assertIn("on_session_end", {name for name, _ in context.hooks})
        self.assertFalse(hasattr(context, "tools"))


if __name__ == "__main__":
    unittest.main()
