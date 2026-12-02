"""Offline regression tests for execution-completion claims."""
import builtins
import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "langgraph_server"))
with mock.patch.dict(sys.modules, {"sentry_sdk": None}):
    spec = importlib.util.spec_from_file_location("dispatch_contract", ROOT / "ziaflow-hermes/scripts/agent_dispatch.py")
    dispatch = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dispatch)
from src import fleet_graph, coordinator_graph
from langchain_core.messages import HumanMessage


class CompletionContractTests(unittest.TestCase):
    def test_queue_acceptance_is_not_execution_success(self):
        with mock.patch.object(dispatch, "get_supabase_client_config", return_value=(None, None)), mock.patch.object(dispatch.os, "makedirs"), mock.patch.object(builtins, "open", mock.mock_open()):
            result = dispatch.run_antigravity_task("test", "test")
        self.assertEqual(result["status"], "queued")
        self.assertFalse(result["success"])
        self.assertFalse(result["verified"])
        self.assertIsNone(result["exit_code"])
        self.assertTrue(result["accepted"])

    def test_fleet_model_output_is_not_verified_execution(self):
        model = mock.Mock()
        model.invoke.return_value.content = "Done, verified, exit code 0"
        with mock.patch.object(fleet_graph, "get_llm", return_value=model):
            result = fleet_graph.make_specialist_node("coordinator")({"messages": [HumanMessage(content="task")]})
        self.assertNotEqual(result["status"], "completed")
        self.assertFalse(result["evidence"]["verified"])
        self.assertNotIn("exit_code", result["evidence"])

    def test_fleet_fallback_failure_and_timeout_are_not_verified(self):
        for effect, status in ((None, "fallback"), (RuntimeError("failed"), "failed"), (TimeoutError("timeout"), "timed_out")):
            model = None
            if effect is not None:
                model = mock.Mock()
                model.invoke.side_effect = effect
            with self.subTest(status=status), mock.patch.object(fleet_graph, "get_llm", return_value=model):
                result = fleet_graph.make_specialist_node("coordinator")({"messages": [HumanMessage(content="task")]})
            self.assertEqual(result["status"], status)
            self.assertFalse(result["evidence"]["verified"])
            self.assertNotIn("exit_code", result["evidence"])
            self.assertNotIn("Task completed", result["messages"][0].content)

    def test_coordinator_fallback_does_not_claim_staged_or_verified(self):
        with mock.patch.object(coordinator_graph, "get_llm", return_value=None):
            result = coordinator_graph.coordinator_node({"messages": [HumanMessage(content="task")]})
        self.assertFalse(result["evidence"]["verified"])
        self.assertNotIn("exit_code", result["evidence"])
        self.assertNotIn("validation", result["evidence"])
        self.assertNotIn("Staged", result["messages"][0].content)

    def test_timeout_and_failure_are_never_verified(self):
        for effect in (subprocess.TimeoutExpired(["hermes"], 4), subprocess.CompletedProcess(["hermes"], 2, "", "failure")):
            with self.subTest(effect=effect), mock.patch.object(dispatch.subprocess, "run") as run:
                if isinstance(effect, BaseException):
                    run.side_effect = effect
                else:
                    run.return_value = effect
                result = dispatch.run_hermes_task("triage", "task", 4)
            self.assertFalse(result["success"])
            self.assertFalse(result.get("verified", False))


if __name__ == "__main__":
    unittest.main()
