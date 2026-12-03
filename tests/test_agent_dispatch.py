import builtins
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest import mock


MODULE_PATH = Path(__file__).parents[1] / "ziaflow-hermes" / "scripts" / "agent_dispatch.py"


def load_dispatcher():
    spec = importlib.util.spec_from_file_location("agent_dispatch_under_test", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    with mock.patch.dict(sys.modules, {"sentry_sdk": None}):
        spec.loader.exec_module(module)
    return module


agent_dispatch = load_dispatcher()


class AgentDispatchTests(unittest.TestCase):
    def test_invalid_timeouts_have_no_side_effects(self):
        calls = (
            lambda timeout: agent_dispatch.run_hermes_task("triage", "prompt", timeout),
            lambda timeout: agent_dispatch.run_orca_task("status", timeout=timeout),
            lambda timeout: agent_dispatch.run_antigravity_task("task-1", "prompt", timeout=timeout),
            lambda timeout: agent_dispatch.dispatch(
                "task-1", "system", "hermes", "triage", "triage", "prompt", timeout
            ),
        )
        invalid = (0, 91, True, 1.0, "1", None)

        for call in calls:
            for timeout in invalid:
                with self.subTest(call=call, timeout=timeout), \
                     mock.patch.object(agent_dispatch.subprocess, "run") as run, \
                     mock.patch.object(agent_dispatch.urllib.request, "urlopen") as urlopen, \
                     mock.patch.object(agent_dispatch, "get_supabase_client_config") as config, \
                     mock.patch.object(agent_dispatch, "record_handoff_state") as audit, \
                     mock.patch.object(agent_dispatch.os, "makedirs") as makedirs, \
                     mock.patch.object(builtins, "open", mock.mock_open()) as write:
                    with self.assertRaises((TypeError, ValueError)):
                        call(timeout)
                    run.assert_not_called()
                    urlopen.assert_not_called()
                    config.assert_not_called()
                    audit.assert_not_called()
                    makedirs.assert_not_called()
                    write.assert_not_called()

    def test_subprocess_timeout_and_exit_failure(self):
        with mock.patch.object(
            agent_dispatch.subprocess,
            "run",
            side_effect=subprocess.TimeoutExpired(["hermes"], 4),
        ):
            result = agent_dispatch.run_hermes_task("triage", "prompt", timeout=4)
        self.assertFalse(result["success"])
        self.assertEqual(-1, result["exit_code"])

        failed = subprocess.CompletedProcess(["orca"], 2, stdout="", stderr="failed")
        with mock.patch.object(agent_dispatch.shutil, "which", return_value="orca"), \
             mock.patch.object(agent_dispatch.subprocess, "run", return_value=failed):
            result = agent_dispatch.run_orca_task("status", timeout=4)
        self.assertFalse(result["success"])
        self.assertEqual(2, result["exit_code"])
        self.assertEqual("failed", result["error"])

    def test_antigravity_acceptance_is_queued_not_completed(self):
        with mock.patch.object(agent_dispatch, "get_supabase_client_config", return_value=(None, None)), \
             mock.patch.object(agent_dispatch.urllib.request, "urlopen") as urlopen, \
             mock.patch.object(agent_dispatch.os, "makedirs"), \
             mock.patch.object(builtins, "open", mock.mock_open()) as write:
            result = agent_dispatch.run_antigravity_task("task-1", "prompt", timeout=12)

        self.assertFalse(result["success"])
        self.assertTrue(result["accepted"])
        self.assertFalse(result["verified"])
        self.assertIsNone(result["exit_code"])
        self.assertEqual("queued", result["status"])
        self.assertFalse(result["completed"])
        self.assertEqual(3, result["task_envelope"]["max_turns"])
        self.assertEqual(12, result["task_envelope"]["timeout_seconds"])
        urlopen.assert_not_called()
        write.return_value.write.assert_called_once()

    def test_dispatch_audits_queue_acceptance_separately_from_completion(self):
        queued = {"success": False, "accepted": True, "status": "queued", "completed": False, "verified": False, "exit_code": None, "duration": 0.1}
        completed = {"success": True, "exit_code": 0, "duration": 0.1}

        with mock.patch.object(agent_dispatch, "record_handoff_state") as audit, \
             mock.patch.object(agent_dispatch, "run_antigravity_task", return_value=queued):
            result = agent_dispatch.dispatch(
                "task-1", "system", "antigravity", "code", "default", "prompt", 12
            )
        self.assertFalse(result["success"])
        self.assertTrue(result["accepted"])
        self.assertEqual(["running", "queued"], [call.kwargs["state"] for call in audit.call_args_list])

        with mock.patch.object(agent_dispatch, "record_handoff_state") as audit, \
             mock.patch.object(agent_dispatch, "run_hermes_task", return_value=completed):
            agent_dispatch.dispatch(
                "task-2", "system", "hermes", "triage", "triage", "prompt", 12
            )
        self.assertEqual(["running", "completed"], [call.kwargs["state"] for call in audit.call_args_list])

    def test_remote_ambiguous_outcomes_do_not_append_locally(self):
        responses = (TimeoutError("secret exception"), b"not json", b"[]", b"{}", b"[{}]", b'[{"task_id":"other"}]')
        for response in responses:
            with self.subTest(response=response), \
                 mock.patch.object(agent_dispatch, "get_supabase_client_config", return_value=("https://example.test", "key")), \
                 mock.patch.object(agent_dispatch.urllib.request, "urlopen") as urlopen, \
                 mock.patch.object(agent_dispatch.os, "makedirs") as makedirs, \
                 mock.patch.object(builtins, "open", mock.mock_open()) as write, \
                 mock.patch("sys.stderr", new_callable=io.StringIO) as stderr:
                if isinstance(response, Exception):
                    urlopen.side_effect = response
                else:
                    urlopen.return_value.__enter__.return_value.read.return_value = response
                result = agent_dispatch.run_antigravity_task("task-1", "secret payload")
                self.assertEqual("unknown", result["status"])
                self.assertFalse(result["success"])
                self.assertIsNone(result["accepted"])
                self.assertIn("reconcile", result["error"])
                self.assertNotIn("secret", str(result) + stderr.getvalue())
                makedirs.assert_not_called()
                write.assert_not_called()

    def test_configured_remote_acceptance_and_partial_configuration(self):
        with mock.patch.object(agent_dispatch, "get_supabase_client_config", return_value=("https://example.test", "key")), \
             mock.patch.object(agent_dispatch.urllib.request, "urlopen") as urlopen, \
             mock.patch.object(agent_dispatch.os, "makedirs") as makedirs:
            urlopen.return_value.__enter__.return_value.read.return_value = b'[{"task_id":"task-1"}]'
            result = agent_dispatch.run_antigravity_task("task-1", "prompt")
            self.assertEqual("queued", result["status"])
            self.assertTrue(result["accepted"])
            makedirs.assert_not_called()
        with mock.patch.object(agent_dispatch, "get_supabase_client_config", return_value=("https://example.test", None)), \
             mock.patch.object(agent_dispatch.urllib.request, "urlopen") as urlopen, \
             mock.patch.object(agent_dispatch.os, "makedirs") as makedirs:
            self.assertEqual("unknown", agent_dispatch.run_antigravity_task("task-1", "prompt")["status"])
            urlopen.assert_not_called()
            makedirs.assert_not_called()

    def test_unknown_dispatch_audit_and_cli(self):
        unknown = {"success": False, "status": "unknown", "error": "Remote queue outcome unknown; reconcile before retrying."}
        with mock.patch.object(agent_dispatch, "record_handoff_state") as audit, \
             mock.patch.object(agent_dispatch, "log_dispatch") as log, \
             mock.patch.object(agent_dispatch, "run_antigravity_task", return_value=unknown):
            agent_dispatch.dispatch("task-1", "system", "antigravity", "code", "default", "secret payload")
        self.assertEqual(["running", "unknown"], [call.kwargs["state"] for call in audit.call_args_list])
        self.assertEqual(mock.call("unknown", "antigravity"), log.call_args)
        self.assertNotIn("secret payload", str(audit.call_args_list))
        safe_log = agent_dispatch.sanitize_sentry_log({"body": "Agent dispatch lifecycle", "attributes": {"dispatch.state": "unknown"}}, {})
        self.assertEqual("unknown", safe_log["attributes"]["dispatch.state"])

        argv = ["agent_dispatch.py", "--task-id", "task-1", "--source", "system", "--target", "antigravity", "--type", "code", "--profile", "default", "--prompt", "secret payload"]
        for result, exit_code in ((unknown, 1), ({"success": False, "status": "queued", "task_envelope": {"payload": "secret payload"}}, 2)):
            with self.subTest(result=result), mock.patch.object(sys, "argv", argv), \
                 mock.patch.object(agent_dispatch, "dispatch", return_value=result), \
                 mock.patch("sys.stdout", new_callable=io.StringIO) as stdout:
                with self.assertRaises(SystemExit) as raised:
                    agent_dispatch.main()
                self.assertEqual(exit_code, raised.exception.code)
                self.assertNotIn("secret payload", stdout.getvalue())
                self.assertEqual(result["status"], json.loads(stdout.getvalue())["status"])


if __name__ == "__main__":
    unittest.main()
