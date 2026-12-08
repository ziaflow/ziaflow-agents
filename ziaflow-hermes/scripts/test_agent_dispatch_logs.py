import importlib.util
import os
import pathlib
import json
import subprocess
import tempfile
import sys
import time
import unittest
from unittest import mock


PATH = pathlib.Path(__file__).with_name("agent_dispatch.py")


def load_dispatch(env):
    spec = importlib.util.spec_from_file_location("dispatcher_under_test", PATH)
    module = importlib.util.module_from_spec(spec)
    with mock.patch.dict(os.environ, env, clear=True):
        spec.loader.exec_module(module)
    return module


class DispatchLogsTest(unittest.TestCase):
    def test_opt_in_uses_sdk_logs_without_network(self):
        import sentry_sdk
        from sentry_sdk import logger

        with mock.patch.object(sentry_sdk, "init") as init:
            module = load_dispatch({"SENTRY_DSN_HERMES": "https://public@example.invalid/1", "ZIAFLOW_SENTRY_LOGS": "1"})
        self.assertTrue(init.call_args.kwargs["enable_logs"])
        self.assertFalse(init.call_args.kwargs["default_integrations"])
        self.assertFalse(init.call_args.kwargs["auto_enabling_integrations"])
        self.assertEqual(init.call_args.kwargs["traces_sample_rate"], 0)
        secret = "person@example.com secret prompt response"
        claim = {"id": "claim", "state": "running", "retry_count": 0, "payload": {}}
        with mock.patch.object(logger, "info") as log, mock.patch.object(module, "claim_assignment", return_value=(claim, "claimed")), mock.patch.object(module, "update_claim", side_effect=lambda row, state, payload: dict(row, state=state, payload=payload)), mock.patch.object(module, "run_hermes_task", return_value={"success": False, "error": secret}):
            module.dispatch(secret, secret, "hermes", secret, secret, secret, authorized=True)
        self.assertEqual(log.call_count, 2)
        self.assertEqual([call.kwargs["attributes"] for call in log.call_args_list], [
            {"dispatch.state": "running", "dispatch.target": "hermes"},
            {"dispatch.state": "failed", "dispatch.target": "hermes"},
        ])
        self.assertNotIn(secret, repr(log.call_args_list))
        with mock.patch.object(logger, "info") as log:
            module.log_dispatch(secret, secret)
        self.assertEqual(log.call_args.kwargs["attributes"], {"dispatch.state": "other", "dispatch.target": "other"})

    def test_real_sdk_emits_log_to_memory_transport(self):
        import sentry_sdk
        from sentry_sdk.transport import Transport

        envelopes = []

        class MemoryTransport(Transport):
            def capture_envelope(self, envelope):
                envelopes.append(envelope)

        original_init = sentry_sdk.init

        def offline_init(**kwargs):
            kwargs.update(transport=MemoryTransport(), default_integrations=False, shutdown_timeout=0)
            return original_init(**kwargs)

        with mock.patch.object(sentry_sdk, "init", side_effect=offline_init):
            module = load_dispatch({"SENTRY_DSN_HERMES": "https://public@example.invalid/1", "ZIAFLOW_SENTRY_LOGS": "1"})
            module.log_dispatch("queued", "antigravity")
            with sentry_sdk.new_scope() as scope:
                scope.set_extra("nested", {"value": ["sensitive-value"]})
                scope.add_attachment(bytes=b"sensitive-value", filename="sensitive.txt")
                sentry_sdk.capture_message("Agent handoff failed", level="error")
                sentry_sdk.capture_message("sensitive-value", level="error")
            sentry_sdk.flush(timeout=2)
            sentry_sdk.get_client().close()
        items = [item for envelope in envelopes for item in envelope.items if item.type == "log"]
        self.assertEqual(len(items), 1)
        payload = items[0].get_bytes().decode("utf-8")
        entry = json.loads(payload)["items"][0]
        self.assertEqual(entry["body"], "Agent dispatch lifecycle")
        self.assertEqual(entry["level"], "info")
        self.assertLess(abs(entry["timestamp"] - time.time()), 30)
        self.assertRegex(entry["trace_id"], r"^[0-9a-f]{32}$")
        self.assertNotIn("span_id", entry)
        self.assertEqual(entry["attributes"]["dispatch.state"], {"type": "string", "value": "queued"})
        self.assertEqual(entry["attributes"]["dispatch.target"], {"type": "string", "value": "antigravity"})
        self.assertEqual(set(entry["attributes"]), {"dispatch.state", "dispatch.target", "sentry.severity_number", "sentry.severity_text"})
        all_items = [item for envelope in envelopes for item in envelope.items]
        events = [item.get_bytes().decode("utf-8") for item in all_items if item.type == "event"]
        self.assertEqual(len(events), 1)
        self.assertIn("Agent handoff failed", events[0])
        self.assertNotIn("sensitive-value", repr([item.get_bytes() for item in all_items]))
        self.assertNotIn("attachment", [item.type for item in all_items])

    def test_privacy_filters_and_local_audit(self):
        module = load_dispatch({})
        secret = "private@example.com arbitrary value"
        nested = {"message": "Agent handoff failed", "extra": {"nested": [secret]},
                  "exception": {"values": [{"value": secret}]}, "tags": {"task_id": secret},
                  "request": {"url": secret}, "user": {"id": secret}, "breadcrumbs": [secret]}
        event = module.sanitize_sentry_event(nested, {})
        self.assertEqual(event["message"], "Agent handoff failed")
        self.assertNotIn(secret, json.dumps(event))
        self.assertIsNone(module.sanitize_sentry_event({"message": secret}, {}))
        log = module.sanitize_sentry_log({"body": "Agent dispatch lifecycle", "time_unix_nano": 1,
            "attributes": {"dispatch.state": {"value": [secret]}, "dispatch.target": {"value": "orca"},
                           "nested": {"value": {"x": [secret]}}}, "other": secret}, {})
        self.assertNotIn(secret, json.dumps(log))
        self.assertEqual(log["attributes"]["dispatch.state"], "other")
        self.assertEqual(log["attributes"]["dispatch.target"], "other")
        for timestamp in (None, 0, -1, True, "bad", 10**100):
            cleaned = module.sanitize_sentry_log({"body": "Agent dispatch lifecycle", "time_unix_nano": timestamp,
                "attributes": {"dispatch.state": "completed", "dispatch.target": "orca"}, "trace_id": secret}, {})
            self.assertLess(abs(cleaned["time_unix_nano"] / 1e9 - time.time()), 30)
            self.assertEqual(cleaned["attributes"], {"dispatch.state": "completed", "dispatch.target": "orca"})
            self.assertRegex(cleaned["trace_id"], r"^[0-9a-f]{32}$")
            self.assertNotIn(secret, json.dumps(cleaned))
        self.assertIsNone(module.sanitize_sentry_log({"body": secret}, {}))
        with tempfile.TemporaryDirectory() as directory:
            module.LOCAL_DB_DIR = directory
            module.sentry_sdk = mock.Mock()
            with mock.patch.object(module, "get_supabase_client_config", return_value=(None, None)):
                module.record_handoff_state(secret, secret, secret, secret, "failed", {"data": secret}, secret)
            module.sentry_sdk.capture_message.assert_called_once_with("Agent handoff failed", level="error")
            record = json.loads((pathlib.Path(directory) / "agent_handoffs_local.jsonl").read_text())
            self.assertEqual(record["error_message"], secret)
            module.sentry_sdk.capture_message.side_effect = RuntimeError(secret)
            with mock.patch.object(module, "get_supabase_client_config", return_value=(None, None)):
                self.assertIsNotNone(module.record_handoff_state(secret, secret, secret, secret, "failed", {}, secret))

    def test_cli_exit_flushes_real_sdk_logs(self):
        with tempfile.TemporaryDirectory() as directory:
            output = pathlib.Path(directory) / "envelopes.jsonl"
            code = """
import json, os, runpy, sys
import sentry_sdk
from sentry_sdk.transport import Transport
class FileTransport(Transport):
    def capture_envelope(self, envelope):
        with open(os.environ['TEST_OUTPUT'], 'a', encoding='utf-8') as f:
            for item in envelope.items:
                f.write(json.dumps({'type': item.type, 'payload': item.get_bytes().decode('utf-8')}) + '\\n')
original_init = sentry_sdk.init
def offline_init(**kwargs):
    kwargs['transport'] = FileTransport()
    return original_init(**kwargs)
sentry_sdk.init = offline_init
sys.argv = [sys.argv[1], '--task-id', 'id', '--source', 'system', '--target', 'antigravity', '--type', 'test', '--profile', 'test', '--prompt', 'private', '--authorized']
runpy.run_path(sys.argv[0], run_name='__main__')
"""
            env = {key: value for key, value in os.environ.items() if key in ("SYSTEMROOT", "WINDIR", "PATH", "TEMP", "TMP")}
            env.update(SENTRY_DSN_HERMES="https://public@example.invalid/1", ZIAFLOW_SENTRY_LOGS="1",
                       HERMES_DATA_DIR=directory, TEST_OUTPUT=str(output))
            result = subprocess.run([sys.executable, "-c", code, str(PATH)], env=env, capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 1, result.stderr)
            response = json.loads(result.stdout[result.stdout.index("{\n"):])
            self.assertEqual(response["error"], "Durable execution claim could not be established")
            self.assertFalse(response["success"])
            self.assertFalse(output.exists())

    def test_disabled_or_missing_dsn_and_missing_sdk(self):
        import sentry_sdk
        with mock.patch.object(sentry_sdk, "init") as init:
            module = load_dispatch({"SENTRY_DSN_HERMES": "https://public@example.invalid/1"})
            self.assertNotIn("enable_logs", init.call_args.kwargs)
            module.log_dispatch("running", "hermes")
            init.reset_mock()
            module = load_dispatch({"ZIAFLOW_SENTRY_LOGS": "1"})
            module.log_dispatch("running", "hermes")
            init.assert_not_called()
        with mock.patch.dict(sys.modules, {"sentry_sdk": None}):
            module = load_dispatch({"ZIAFLOW_SENTRY_LOGS": "1", "SENTRY_DSN_HERMES": "https://public@example.invalid/1"})
            module.log_dispatch("running", "hermes")

    def test_queued_and_completed_and_logging_failure(self):
        module = load_dispatch({})
        for target, result, expected in [("orca", {"success": True}, "completed"), ("antigravity", {"success": True, "status": "queued"}, "queued"), ("unexpected secret", {"success": False}, "failed")]:
            claim = {"id": "claim", "state": "running", "retry_count": 0, "payload": {}}
            with self.subTest(target=target), mock.patch.object(module, "claim_assignment", return_value=(claim, "claimed")), mock.patch.object(module, "update_claim", side_effect=lambda row, state, payload: dict(row, state=state, payload=payload)), mock.patch.object(module, "log_dispatch") as log, mock.patch.object(module, "run_orca_task", return_value=result), mock.patch.object(module, "run_antigravity_task", return_value=result):
                module.dispatch("id", "system", target, "type", "profile", "prompt", authorized=True)
                self.assertEqual(log.call_args_list[-1].args, (expected, target))
        module.sentry_sdk = object()
        module.sentry_logs_enabled = True
        module.sentry_logger = mock.Mock()
        module.sentry_logger.info.side_effect = RuntimeError("failure")
        module.log_dispatch("running", "orca")


if __name__ == "__main__":
    unittest.main()

