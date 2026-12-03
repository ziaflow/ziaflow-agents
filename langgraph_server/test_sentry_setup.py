import importlib
import os
import sys
import types
import unittest
from unittest.mock import Mock, patch


class SentrySetupTest(unittest.TestCase):
    def test_initializes_privacy_safe_bounded_monitoring(self):
        sys.modules.pop("src", None)
        fake_sentry = types.ModuleType("sentry_sdk")
        fake_sentry.init = Mock()
        with patch.dict(
            os.environ,
            {
                "SENTRY_DSN_AGENTS": "https://public@example.invalid/1",
                "HERMES_ENV": "test",
                "HERMES_RELEASE": "release-sha",
                "SSL_CERT_FILE": "test-ca.pem",
            },
            clear=True,
        ), patch.dict(sys.modules, {"sentry_sdk": fake_sentry}):
            module = importlib.import_module("src")

        fake_sentry.init.assert_called_once_with(
            dsn="https://public@example.invalid/1",
            traces_sample_rate=0.2,
            send_default_pii=False,
            include_local_variables=False,
            max_request_body_size="never",
            data_collection={"gen_ai": {"inputs": False, "outputs": False}},
            before_send=module.scrub_event,
            before_send_transaction=module.scrub_event,
            environment="test",
            release="release-sha",
            ca_certs="test-ca.pem",
        )


if __name__ == "__main__":
    unittest.main()
