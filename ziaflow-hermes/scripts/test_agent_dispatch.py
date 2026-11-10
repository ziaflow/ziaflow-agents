import json
import os
import unittest
from unittest.mock import patch

import agent_dispatch


class ObservabilityEnvironmentTest(unittest.TestCase):
    def test_adds_shared_correlation_metadata_without_losing_existing_metadata(self):
        with patch.dict(os.environ, {"LANGSMITH_METADATA": '{"environment":"test"}'}):
            env = agent_dispatch.build_observability_env("ZF-123", "triage")

        self.assertEqual(env["SENTRY_CORRELATION_ID"], "ZF-123")
        self.assertEqual(
            json.loads(env["LANGSMITH_METADATA"]),
            {"environment": "test", "correlation_id": "ZF-123", "profile": "triage"},
        )

    def test_replaces_invalid_metadata(self):
        with patch.dict(os.environ, {"LANGSMITH_METADATA": "not-json"}):
            env = agent_dispatch.build_observability_env("ZF-456", "web-engineer")

        self.assertEqual(
            json.loads(env["LANGSMITH_METADATA"]),
            {"correlation_id": "ZF-456", "profile": "web-engineer"},
        )


if __name__ == "__main__":
    unittest.main()
