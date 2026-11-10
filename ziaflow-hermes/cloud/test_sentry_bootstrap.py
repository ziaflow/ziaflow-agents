import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent))
from sentry_bootstrap import scrub_event


class ScrubEventTest(unittest.TestCase):
    def test_removes_content_but_keeps_error_shape_and_correlation(self):
        event = {
            "user": {"email": "person@example.com"},
            "request": {"data": "prompt"},
            "extra": {"token": "secret"},
            "message": "raw provider error",
            "logentry": {"message": "raw provider error"},
            "breadcrumbs": {"values": [{"message": "prompt", "data": {"key": "secret"}}]},
            "exception": {"values": [{"type": "RuntimeError", "value": "customer data"}]},
            "tags": {"runtime": "hermes"},
        }

        with patch.dict(os.environ, {"SENTRY_CORRELATION_ID": "ZF-123"}):
            scrubbed = scrub_event(event, None)

        self.assertNotIn("user", scrubbed)
        self.assertNotIn("request", scrubbed)
        self.assertNotIn("extra", scrubbed)
        self.assertNotIn("message", scrubbed)
        self.assertEqual(scrubbed["logentry"]["message"], "Hermes runtime error")
        self.assertEqual(scrubbed["breadcrumbs"]["values"], [{}])
        self.assertEqual(scrubbed["exception"]["values"][0]["type"], "RuntimeError")
        self.assertEqual(scrubbed["exception"]["values"][0]["value"], "[REDACTED]")
        self.assertEqual(scrubbed["tags"], {"runtime": "hermes", "correlation_id": "ZF-123"})


if __name__ == "__main__":
    unittest.main()
