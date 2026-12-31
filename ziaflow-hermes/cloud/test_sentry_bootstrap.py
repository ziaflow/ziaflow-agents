import importlib.util
import os
import sys
import unittest
import uuid
from pathlib import Path
from unittest import mock

from sentry_bootstrap import scrub_event

CLAIM_ID = str(uuid.uuid5(uuid.NAMESPACE_URL, "synthetic-claim"))


class ScrubEventTest(unittest.TestCase):
    def test_removes_nested_content_but_keeps_shape_correlation_and_usage(self):
        event = {
            "user": {"email": "person@example.com"},
            "request": {"data": "prompt"},
            "message": "raw provider error",
            "exception": {"values": [{"type": "RuntimeError", "value": "customer data"}]},
            "transaction": "secret customer workflow",
            "spans": [{
                "op": "gen_ai.invoke_agent",
                "description": "private prompt and response",
                "data": {
                    "input_tokens": 11,
                    "output_tokens": 7,
                    "cache_tokens": 3,
                    "total_tokens": 21,
                    "prompt": "private",
                    "response": "private",
                    "api_token": "secret",
                },
            }],
            "tags": {
                "job": CLAIM_ID,
                "profile": "triage",
                "runtime": "hermes",
                "release": "release-sha",
                "customer_email": "person@example.com",
            },
        }

        scrubbed = scrub_event(event, None)

        self.assertNotIn("user", scrubbed)
        self.assertNotIn("request", scrubbed)
        self.assertEqual(scrubbed["message"], "[REDACTED]")
        self.assertEqual(scrubbed["exception"]["values"][0], {"type": "RuntimeError", "value": "[REDACTED]"})
        self.assertEqual(scrubbed["transaction"], "[REDACTED]")
        self.assertEqual(scrubbed["spans"][0]["description"], "[REDACTED]")
        self.assertEqual(
            scrubbed["spans"][0]["data"],
            {"input_tokens": 11, "output_tokens": 7, "cache_tokens": 3, "total_tokens": 21},
        )
        self.assertEqual(
            scrubbed["tags"],
            {"job": CLAIM_ID, "profile": "triage", "runtime": "hermes", "release": "release-sha"},
        )

    def test_only_canonical_dispatch_claims_survive_job_correlation(self):
        for invalid in ("synthetic@example.invalid", "job-42", str(uuid.uuid4()),
                        CLAIM_ID.upper(), {"job": CLAIM_ID}):
            with self.subTest(invalid=type(invalid).__name__):
                result = scrub_event({"tags": {"job": invalid, "job_id": invalid,
                                                "profile": "triage"}}, None)
                self.assertEqual(result, {"tags": {"profile": "triage"}})
        self.assertEqual(scrub_event({"tags": {"job": CLAIM_ID, "job_id": CLAIM_ID}}, None),
                         {"tags": {"job": CLAIM_ID, "job_id": CLAIM_ID}})

    def test_initial_scope_does_not_add_noncanonical_job(self):
        for job, expected in (("synthetic@example.invalid", {}), (CLAIM_ID, {"job": CLAIM_ID})):
            sdk = mock.Mock()
            with mock.patch.dict(sys.modules, {"sentry_sdk": sdk}), mock.patch.dict(
                os.environ, {"SENTRY_DSN_HERMES": "fixture", "HERMES_JOB_ID": job}, clear=True
            ):
                spec = importlib.util.spec_from_file_location(
                    "synthetic_bootstrap", Path(__file__).with_name("sentry_bootstrap.py")
                )
                spec.loader.exec_module(importlib.util.module_from_spec(spec))
            sdk.init.assert_called_once()
            tags = sdk.init.call_args.kwargs.get("initial_scope", {}).get("tags", {})
            self.assertEqual(tags, expected)


if __name__ == "__main__":
    unittest.main()
