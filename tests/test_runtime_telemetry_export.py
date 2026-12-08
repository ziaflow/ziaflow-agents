"""Offline exporter acceptance tests; no credentials, provider calls, or external I/O."""
from __future__ import annotations

import importlib.util
import json
import math
import sys
import tempfile
import threading
import unittest
import uuid
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "ziaflow-hermes/plugins/runtime-telemetry"
spec = importlib.util.spec_from_file_location("runtime_metadata_export", PLUGIN / "exporters.py")
export = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = export
spec.loader.exec_module(export)


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.config = {"runtime_telemetry": {"export": {"langsmith": {"enabled": True, "project": "offline-test"}, "sentry": {"enabled": True}}}}
        self.environ = {"LANGSMITH_API_KEY": "test-only-key", "SENTRY_DSN_HERMES": "https://" + "a" * 32 + "@o1.ingest.us.sentry.io/123"}
        self.subject = export.MetadataExporter(lambda: self.config, environ=self.environ, transport=self.transport)
        self.record = {"record_type": "inference.completed", "record_id": "record-1", "session_id": "session-1", "api_request_id": "attempt-1", "profile": "default", "model": "test-model", "provider": "test-provider", "outcome": "success", "attempt_kind": "main", "occurred_at": "2026-11-16T12:00:00+00:00", "retry_count": 0, "estimated_input_tokens": 12, "context_limit_tokens": 100, "context_utilization_percent": 12.0, "context_measurement": "estimated", "usage": {"input_tokens": 12, "output_tokens": 0, "reasoning_tokens": None}}

    def tearDown(self):
        self.assertTrue(self.subject.flush())

    def transport(self, url, headers, body, timeout):
        self.calls.append((url, headers, body, timeout))
        return 202

    def test_dispatcher_claim_correlation_is_safe_for_export(self):
        claim = str(uuid.uuid5(uuid.NAMESPACE_URL, "synthetic-claim"))
        self.assertEqual(export.metadata(dict(self.record, job_id=claim))["job_id"], claim)
        self.assertIsNone(export.metadata(dict(self.record, job_id="private@example.com"))["job_id"])
        self.subject.send(dict(self.record, job_id=claim))
        for _, _, body, _ in self.calls:
            self.assertIn(claim.encode(), body)

    def test_default_disabled_and_no_backlog(self):
        self.config = {}
        self.subject.submit(self.record)
        self.assertEqual(self.subject.send(self.record), {})
        self.assertEqual(self.calls, [])
        self.assertIsNone(self.subject._thread)

    def test_only_completion_records(self):
        for kind in ("inference.started", "skill.lifecycle", "export.delivery"):
            self.assertEqual(self.subject.send(dict(self.record, record_type=kind)), {})
            self.subject.submit(dict(self.record, record_type=kind))
        self.assertEqual(self.calls, [])

    def test_explicit_boolean_opt_in(self):
        for value in ("true", 1, "yes", False):
            self.config["runtime_telemetry"]["export"] = {"sentry": {"enabled": value}}
            self.assertEqual(self.subject.send(self.record), {})
        self.assertEqual(self.calls, [])

    def test_allowlist_strips_nested_content_and_unknown_usage(self):
        record = dict(self.record, prompt="PRIVATE_PROMPT", response="PRIVATE_RESPONSE", error="PRIVATE_ERROR", metadata={"secret": "PRIVATE_NESTED"})
        record["usage"] = dict(record["usage"], raw="PRIVATE_USAGE", cache_read_tokens=-1, cache_write_tokens=True)
        result = self.subject.send(record)
        self.assertEqual(result["langsmith"]["status"], "accepted")
        self.assertEqual(result["sentry"]["status"], "accepted")
        ls = json.loads(self.calls[0][2])
        self.assertEqual(ls["inputs"], {})
        self.assertEqual(ls["outputs"], {})
        clean = ls["extra"]["metadata"]
        self.assertEqual(clean["usage"]["input_tokens"], 12)
        self.assertEqual(clean["usage"]["output_tokens"], 0)
        self.assertIsNone(clean["usage"]["cache_write_tokens"])
        self.assertIsNone(clean["usage"]["cache_read_tokens"])
        self.assertEqual(clean["accounting_basis"], "observed_not_billed")
        body = b"".join(call[2] for call in self.calls)
        for forbidden in (b"PRIVATE_", b"test-only-key", self.environ["SENTRY_DSN_HERMES"].encode()):
            self.assertNotIn(forbidden, body)

    def test_native_usage_includes_cache_once_and_reasoning_never(self):
        self.record["usage"] = {"input_tokens": 12, "output_tokens": 8, "cache_read_tokens": 30, "cache_write_tokens": 5, "reasoning_tokens": 4}
        self.subject.send(self.record)
        payload = json.loads(self.calls[0][2])
        self.assertEqual((payload["prompt_tokens"], payload["completion_tokens"], payload["total_tokens"]), (47, 8, 55))
        self.assertEqual(payload["extra"]["metadata"]["usage"], self.record["usage"])

    def test_native_usage_omits_unknown_and_preserves_partial_counts(self):
        for usage, expected in ((None, {}), ({"input_tokens": None, "output_tokens": -1}, {}), ({"input_tokens": 0, "output_tokens": 0}, {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}), ({"input_tokens": 12}, {"prompt_tokens": 12}), ({"output_tokens": 8}, {"completion_tokens": 8}), ({"cache_read_tokens": 3}, {"prompt_tokens": 3})):
            with self.subTest(usage=usage):
                self.calls.clear()
                self.subject.send(dict(self.record, usage=usage))
                payload = json.loads(self.calls[0][2])
                self.assertEqual({key: payload[key] for key in ("prompt_tokens", "completion_tokens", "total_tokens") if key in payload}, expected)

    def test_sentry_envelope_and_stable_ids(self):
        first = self.subject.send(self.record)
        second = self.subject.send(self.record)
        self.assertEqual(first, second)
        header, item, event = [json.loads(line) for line in self.calls[1][2].splitlines()]
        self.assertEqual(item, {"type": "event"})
        self.assertEqual(header["event_id"], event["event_id"])
        self.assertEqual(event["environment"], "hermes-runtime")
        self.assertEqual(event["contexts"]["runtime_telemetry"]["usage"]["input_tokens"], 12)
        self.assertEqual(self.calls[1][3], 3)

    def test_collector_timing_survives_queue_and_reaches_langsmith(self):
        from test_runtime_telemetry import telemetry
        for kind, outcome in (("main", "success"), ("main", "failure"), ("auxiliary", "success")):
            with self.subTest(kind=kind, outcome=outcome), tempfile.TemporaryDirectory() as home:
                collector = telemetry.RuntimeTelemetry(lambda: Path(home), exporter=self.subject)
                ended_at = datetime.fromisoformat(self.record["occurred_at"]).timestamp()
                request = {"api_request_id": "timed-1", "started_at": ended_at - 2.5}
                pre = collector.pre_api_request if kind == "main" else collector.pre_auxiliary_call
                post = collector.post_auxiliary_call if kind == "auxiliary" else (
                    collector.api_request_error if outcome == "failure" else collector.post_api_request)
                pre(**request)
                post(**request, ended_at=ended_at, api_duration=2.5)
                self.assertTrue(self.subject.flush())
                payload = json.loads(self.calls[-2][2])
                self.assertEqual(payload["start_time"], "2026-11-16T11:59:57.500000+00:00")
                self.assertEqual(payload["end_time"], "2026-11-16T12:00:00+00:00")
                self.assertEqual(payload["extra"]["metadata"]["api_duration"], 2.5)
                self.assertEqual(payload["extra"]["metadata"]["outcome"], outcome)

    def test_missing_or_invalid_timing_keeps_legacy_timestamp(self):
        for value in (None, True, -1, math.nan, math.inf, 10**400, "PRIVATE"):
            with self.subTest(value=value):
                result = self.subject.send(dict(self.record, started_at=value, ended_at=value, api_duration=value))
                self.assertEqual(result["langsmith"]["status"], "accepted")
                payload = json.loads(self.calls[-2][2])
                self.assertEqual(payload["start_time"], self.record["occurred_at"])
                self.assertEqual(payload["end_time"], self.record["occurred_at"])
                for field in ("started_at", "ended_at", "api_duration"):
                    self.assertIsNone(payload["extra"]["metadata"][field])
                self.assertNotIn("PRIVATE", json.dumps(payload))

    def test_reversed_timestamps_do_not_export_negative_duration(self):
        self.subject.send(dict(self.record, started_at=102.5, ended_at=100, api_duration=-2.5))
        payload = json.loads(self.calls[-2][2])
        self.assertEqual(payload["start_time"], payload["end_time"])
        self.assertIsNone(payload["extra"]["metadata"]["api_duration"])

    def test_zero_and_partial_timing(self):
        self.subject.send(dict(self.record, started_at=0, ended_at=0, api_duration=0))
        payload = json.loads(self.calls[-2][2])
        self.assertEqual(payload["start_time"], "1970-01-01T00:00:00+00:00")
        self.assertEqual(payload["end_time"], payload["start_time"])
        self.assertEqual(payload["extra"]["metadata"]["api_duration"], 0)
        self.subject.send(dict(self.record, started_at=100))
        payload = json.loads(self.calls[-2][2])
        self.assertEqual(payload["start_time"], self.record["occurred_at"])
        self.assertEqual(payload["end_time"], self.record["occurred_at"])

    def test_missing_credentials_and_invalid_dsn_never_connect(self):
        self.subject.credentials = {}
        result = self.subject.send(self.record)
        self.assertTrue(all(v["status"] == "unconfigured" for v in result.values()))
        for dsn in ("http://localhost/1", "https://" + "a" * 32 + "@evil.example/1", "https://" + "a" * 32 + "@o1.ingest.sentry.io:444/1", "https://" + "a" * 32 + ":secret@o1.ingest.sentry.io/1"):
            self.subject.credentials = {"SENTRY_DSN": dsn}
            self.assertEqual(self.subject.send(self.record)["sentry"]["status"], "unconfigured")
        self.assertEqual(self.calls, [])

    def test_errors_never_retain_exception_text(self):
        def failed(*args, **kwargs):
            raise RuntimeError("PRIVATE_ERROR https://secret@host/")
        self.subject.transport = failed
        result = self.subject.send(self.record)
        self.assertTrue(all(v["status"] == "failed" for v in result.values()))
        self.assertNotIn("PRIVATE", json.dumps(result))

    def test_nan_and_invalid_labels_are_null(self):
        clean = export.metadata(dict(self.record, model="raw prompt with spaces", context_utilization_percent=math.nan, retry_count=True))
        self.assertIsNone(clean["model"])
        self.assertIsNone(clean["context_utilization_percent"])
        self.assertIsNone(clean["retry_count"])
        json.dumps(clean, allow_nan=False)

    def test_no_redirects(self):
        handler = export._NoRedirect()
        self.assertIsNone(handler.redirect_request(None, None, 302, "found", {}, "https://evil.example"))

    def test_async_receipt_and_parallel_submit(self):
        receipts = []
        self.subject.receipt_writer = receipts.append
        threads = [threading.Thread(target=self.subject.submit, args=(dict(self.record, record_id="record-" + str(i)),)) for i in range(20)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertTrue(self.subject.flush())
        self.assertEqual(len(receipts), 20)
        self.assertEqual(len(self.calls), 40)
        self.assertTrue(all(r["record_type"] == "export.delivery" for r in receipts))
        self.assertNotIn("test-only-key", json.dumps(receipts))

    def test_collector_exports_only_after_successful_local_write(self):
        from test_runtime_telemetry import telemetry
        with tempfile.TemporaryDirectory() as home:
            collector = telemetry.RuntimeTelemetry(lambda: Path(home), exporter=self.subject)
            request = {"api_request_id": "req-1", "session_id": "session-1", "model": "test-model", "provider": "test-provider"}
            collector.pre_api_request(**request)
            with patch.object(collector._writer, "append", return_value=False):
                collector.post_api_request(**request, usage={"input_tokens": 12})
            self.assertTrue(self.subject.flush())
            self.assertEqual(self.calls, [])
            collector.pre_api_request(**request)
            collector.post_api_request(**request, usage={"input_tokens": 12})

            self.assertTrue(self.subject.flush())
            self.assertEqual(len(self.calls), 2)

    def test_session_end_flushes_before_hard_exit_and_fails_open(self):
        from test_runtime_telemetry import telemetry
        with tempfile.TemporaryDirectory() as home:
            collector = telemetry.RuntimeTelemetry(lambda: Path(home), exporter=self.subject)
            self.subject.submit(self.record)
            collector.on_session_end(session_id="session-1")
            self.assertEqual(len(self.calls), 2)
            with patch.object(self.subject, "flush", side_effect=RuntimeError("PRIVATE_ERROR")):
                collector.on_session_end()


if __name__ == "__main__":
    unittest.main()
