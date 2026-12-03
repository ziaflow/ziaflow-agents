import builtins
import importlib.util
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
    def test_windows_wrappers_are_rejected_without_starting_a_process(self):
        with mock.patch.object(agent_dispatch, "IS_WINDOWS", True), \
             mock.patch.object(agent_dispatch, "HERMES_BIN", "hermes.cmd"), \
             mock.patch.object(agent_dispatch.shutil, "which", return_value="orca.cmd"), \
             mock.patch.object(agent_dispatch.subprocess, "run") as run:
            self.assertFalse(agent_dispatch.run_hermes_task("triage", "synthetic")["success"])
            self.assertFalse(agent_dispatch.run_orca_task("status")["success"])
            claim = {"payload": {"writeback": "pending"}}
            self.assertEqual(claim, agent_dispatch.linear_writeback(claim, "ZIA-12"))
            run.assert_not_called()

    def test_hermes_receives_claim_correlation_without_prompt_metadata(self):
        completed = subprocess.CompletedProcess(["hermes"], 0, stdout="ok", stderr="")
        with mock.patch.object(agent_dispatch, "IS_WINDOWS", False), \
             mock.patch.object(agent_dispatch.subprocess, "run", return_value=completed) as run:
            agent_dispatch.run_hermes_task("triage", "private instruction", job_id="claim-id")
        self.assertFalse(run.call_args.kwargs["shell"])
        env = run.call_args.kwargs["env"]
        self.assertEqual(("claim-id", "triage", "hermes"), (env["HERMES_JOB_ID"], env["HERMES_PROFILE"], env["HERMES_RUNTIME"]))
        self.assertNotIn("private instruction", str({key: env[key] for key in ("HERMES_JOB_ID", "HERMES_PROFILE", "HERMES_RUNTIME")}))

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
             mock.patch.object(builtins, "open", mock.mock_open()):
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

    def test_dispatch_audits_queue_acceptance_separately_from_completion(self):
        queued = {"success": False, "accepted": True, "status": "queued", "completed": False, "verified": False, "exit_code": None, "duration": 0.1}
        completed = {"success": True, "exit_code": 0, "duration": 0.1}

        claim = {"id": "claim", "state": "running", "retry_count": 0, "payload": {}}
        def update(row, state, payload):
            return dict(row, state=state, payload=payload)
        with mock.patch.object(agent_dispatch, "claim_assignment", return_value=(claim, "claimed")), \
             mock.patch.object(agent_dispatch, "update_claim", side_effect=update) as audit, \
             mock.patch.object(agent_dispatch, "run_antigravity_task", return_value=queued):
            result = agent_dispatch.dispatch(
                "task-1", "system", "antigravity", "code", "default", "prompt", 12, authorized=True
            )
        self.assertFalse(result["success"])
        self.assertTrue(result["accepted"])
        self.assertEqual("queued", audit.call_args.args[1])

        with mock.patch.object(agent_dispatch, "claim_assignment", return_value=(claim, "claimed")), \
             mock.patch.object(agent_dispatch, "update_claim", side_effect=update) as audit, \
             mock.patch.object(agent_dispatch, "run_hermes_task", return_value=completed):
            agent_dispatch.dispatch(
                "task-2", "system", "hermes", "triage", "triage", "prompt", 12, authorized=True
            )
        self.assertEqual("completed", audit.call_args.args[1])

    def test_remote_queue_uncertainty_never_falls_back(self):
        responses = (TimeoutError("sensitive"), b"not json", b"[]", b"{}", b"[{}]", b'[{"task_id":"other"}]')
        for response in responses:
            with self.subTest(response=type(response).__name__), \
                 mock.patch.object(agent_dispatch, "get_supabase_client_config", return_value=("https://example.test", "key")), \
                 mock.patch.object(agent_dispatch.urllib.request, "urlopen") as urlopen, \
                 mock.patch.object(agent_dispatch.os, "makedirs") as makedirs, \
                 mock.patch.object(builtins, "open", mock.mock_open()) as write:
                if isinstance(response, Exception):
                    urlopen.side_effect = response
                else:
                    urlopen.return_value.__enter__.return_value.read.return_value = response
                result = agent_dispatch.run_antigravity_task("task-1", "synthetic")
                self.assertEqual("uncertain", result["status"])
                self.assertIsNone(result["accepted"])
                self.assertNotIn("sensitive", str(result))
                makedirs.assert_not_called()
                write.assert_not_called()

    def test_remote_queue_confirmed_and_partial_configuration(self):
        with mock.patch.object(agent_dispatch, "get_supabase_client_config", return_value=("https://example.test", "key")), \
             mock.patch.object(agent_dispatch.urllib.request, "urlopen") as urlopen:
            urlopen.return_value.__enter__.return_value.read.return_value = b'[{"task_id":"task-1"}]'
            result = agent_dispatch.run_antigravity_task("task-1", "synthetic")
            self.assertEqual("queued", result["status"])
            self.assertIn(b'"idempotency_key": "task-1:ag"', urlopen.call_args.args[0].data)
        with mock.patch.object(agent_dispatch, "get_supabase_client_config", return_value=("https://example.test", None)), \
             mock.patch.object(agent_dispatch.urllib.request, "urlopen") as urlopen, \
             mock.patch.object(builtins, "open", mock.mock_open()) as write:
            self.assertEqual("uncertain", agent_dispatch.run_antigravity_task("task-1", "synthetic")["status"])
            urlopen.assert_not_called()
            write.assert_not_called()


if __name__ == "__main__":
    unittest.main()

