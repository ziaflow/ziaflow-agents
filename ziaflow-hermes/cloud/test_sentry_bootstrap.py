import unittest

from sentry_bootstrap import scrub_event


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
                "job": "job-42",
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
            {"job": "job-42", "profile": "triage", "runtime": "hermes", "release": "release-sha"},
        )


if __name__ == "__main__":
    unittest.main()
