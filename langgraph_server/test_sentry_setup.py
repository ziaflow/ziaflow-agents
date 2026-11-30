import importlib
import os
import sys
import unittest
from unittest.mock import patch


class SentrySetupTest(unittest.TestCase):
    def test_enables_langchain_agent_monitoring(self):
        langgraph_server_dir = os.path.dirname(os.path.abspath(__file__))
        if langgraph_server_dir not in sys.path:
            sys.path.insert(0, langgraph_server_dir)

        sys.modules.pop("src", None)
        with patch.dict(
            os.environ,
            {
                "SENTRY_DSN_AGENTS": "https://public@example.invalid/1",
                "SSL_CERT_FILE": "test-ca.pem",
            },
        ):
            with patch("sentry_sdk.init") as init:
                importlib.import_module("src")

        init.assert_called_once_with(
            dsn="https://public@example.invalid/1",
            traces_sample_rate=1.0,
            send_default_pii=False,
            data_collection={"gen_ai": {"inputs": True, "outputs": True}},
            ca_certs="test-ca.pem",
        )


if __name__ == "__main__":
    unittest.main()
