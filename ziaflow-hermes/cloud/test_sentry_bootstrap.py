import os
import sys
import unittest

cloud_dir = os.path.dirname(os.path.abspath(__file__))
if cloud_dir not in sys.path:
    sys.path.insert(0, cloud_dir)

from sentry_bootstrap import scrub_event


class ScrubEventTest(unittest.TestCase):
    def test_removes_content_but_keeps_error_shape(self):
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

        scrubbed = scrub_event(event, None)

        self.assertNotIn("user", scrubbed)
        self.assertNotIn("request", scrubbed)
        self.assertNotIn("extra", scrubbed)
        self.assertNotIn("message", scrubbed)
        self.assertEqual(scrubbed["logentry"]["message"], "Hermes runtime error")
        self.assertEqual(scrubbed["breadcrumbs"]["values"], [{}])
        self.assertEqual(scrubbed["exception"]["values"][0]["type"], "RuntimeError")
        self.assertEqual(scrubbed["exception"]["values"][0]["value"], "[REDACTED]")
        self.assertEqual(scrubbed["tags"], {"runtime": "hermes"})


if __name__ == "__main__":
    unittest.main()
