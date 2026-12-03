import http.client
import importlib.util
import os
from pathlib import Path
import socket
import subprocess
import sys
import types
import unittest
import urllib.request
from unittest.mock import MagicMock, Mock, call, mock_open, patch


ROOT = Path(__file__).resolve().parents[1]
NETWORK_TARGETS = (
    "socket.create_connection",
    "socket.socket.connect",
    "socket.socket.connect_ex",
    "socket.socket.sendto",
    "http.client.HTTPConnection.connect",
    "http.client.HTTPSConnection.connect",
    "urllib.request.urlopen",
)
_network_patchers = [patch(target, side_effect=AssertionError("offline test attempted network access")) for target in NETWORK_TARGETS]


def setUpModule():
    for patcher in _network_patchers:
        patcher.start()


def tearDownModule():
    for patcher in reversed(_network_patchers):
        patcher.stop()


def fake_sentry():
    module = types.ModuleType("sentry_sdk")
    module.init = Mock()
    return module


def load(path, name, sentry=None, environment=None):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    modules = {"sentry_sdk": sentry}
    with patch.dict(os.environ, environment or {}, clear=True), patch.dict(sys.modules, modules):
        spec.loader.exec_module(module)
    return module


class InitializerTests(unittest.TestCase):
    def test_initializers_are_optional_and_do_not_require_sentry_sdk(self):
        load("langgraph_server/src/__init__.py", "langgraph_without_sentry")
        load("ziaflow-hermes/cloud/sentry_bootstrap.py", "cloud_without_sentry")
        load("ziaflow-hermes/scripts/agent_dispatch.py", "dispatch_without_sentry")

    def test_all_initializers_disable_content_and_install_both_scrub_hooks(self):
        cases = (
            (
                "langgraph_server/src/__init__.py",
                "langgraph_with_sentry",
                {"SENTRY_DSN_AGENTS": "https://public@example.invalid/1"},
                0.2,
            ),
            (
                "ziaflow-hermes/cloud/sentry_bootstrap.py",
                "cloud_with_sentry",
                {"SENTRY_DSN_HERMES": "https://public@example.invalid/2"},
                0,
            ),
            (
                "ziaflow-hermes/scripts/agent_dispatch.py",
                "dispatch_with_sentry",
                {"SENTRY_DSN_HERMES": "https://public@example.invalid/3"},
                0.2,
            ),
        )
        for path, name, environment, expected_rate in cases:
            with self.subTest(path=path):
                sentry = fake_sentry()
                module = load(path, name, sentry, environment)
                options = sentry.init.call_args.kwargs
                self.assertEqual(options["traces_sample_rate"], expected_rate)
                self.assertLessEqual(options["traces_sample_rate"], 0.2)
                self.assertFalse(options["send_default_pii"])
                self.assertFalse(options["include_local_variables"])
                self.assertEqual(options["max_request_body_size"], "never")
                self.assertEqual(options["data_collection"], {"gen_ai": {"inputs": False, "outputs": False}})
                self.assertIs(options["before_send"], options["before_send_transaction"])
                self.assertNotIn("environment", options)
                self.assertNotIn("release", options)
                self.assertTrue(callable(options["before_send"]))

    def test_environment_and_release_are_used_only_when_supplied(self):
        sentry = fake_sentry()
        load(
            "ziaflow-hermes/cloud/sentry_bootstrap.py",
            "cloud_correlated",
            sentry,
            {
                "SENTRY_DSN_HERMES": "https://public@example.invalid/4",
                "HERMES_ENV": "qa",
                "HERMES_RELEASE": "release-sha",
                "HERMES_JOB_ID": "job-16",
                "HERMES_PROFILE": "triage",
                "HERMES_RUNTIME": "hermes",
            },
        )
        options = sentry.init.call_args.kwargs
        self.assertEqual(options["environment"], "qa")
        self.assertEqual(options["release"], "release-sha")
        self.assertEqual(
            options["initial_scope"],
            {"tags": {"job": "job-16", "profile": "triage", "runtime": "hermes"}},
        )


class ScrubbingTests(unittest.TestCase):
    def test_error_transaction_and_spans_are_scrubbed_but_usage_and_correlation_remain(self):
        modules = (
            load("langgraph_server/src/__init__.py", "langgraph_scrubber", fake_sentry()),
            load("ziaflow-hermes/cloud/sentry_bootstrap.py", "cloud_scrubber", fake_sentry()),
            load("ziaflow-hermes/scripts/agent_dispatch.py", "dispatch_scrubber", fake_sentry()),
        )
        event = {
            "user": {"id": "customer-1", "email": "person@example.com"},
            "request": {"headers": {"Authorization": "Bearer secret"}, "data": "prompt"},
            "response": {"nested": {"arbitrary": "nested private response"}},
            "auth": "Basic private-auth",
            "api_key": "private-api-key",
            "message": "provider returned private response",
            "exception": {"values": [{
                "type": "ProviderError",
                "value": "secret customer prompt",
                "stacktrace": {"frames": [{"module": "worker", "vars": {"api_secret": "secret"}}]},
            }]},
            "transaction": "customer-specific transaction",
            "spans": [{
                "op": "gen_ai.invoke_agent",
                "description": "prompt and response content",
                "data": {
                    "gen_ai.usage.input_tokens": 13,
                    "output_tokens": 8,
                    "cached_tokens": 5,
                    "total_tokens": 26,
                    "prompt": "private prompt",
                    "response": "private response",
                    "access_token": "secret",
                    "prompt_tokens": True,
                    "completion_tokens": float("inf"),
                    "cache_write_tokens": float("nan"),
                },
            }],
            "tags": {
                "job": "job-17",
                "profile": "triage",
                "runtime": "hermes",
                "release": "release-sha",
                "user_email": "person@example.com",
                "customer_id": 123456,
            },
        }
        for module in modules:
            with self.subTest(module=module.__name__):
                scrub = getattr(module, "scrub_event", getattr(module, "sanitize_sentry_event", None))
                clean = scrub(event, None)
                rendered = repr(clean)
                for forbidden in (
                    "person@example.com", "private prompt", "private response", "nested private response",
                    "Bearer secret", "private-auth", "private-api-key", "api_secret",
                ):
                    self.assertNotIn(forbidden, rendered)
                self.assertEqual(clean["message"], "[REDACTED]")
                self.assertEqual(clean["transaction"], "[REDACTED]")
                self.assertEqual(clean["exception"]["values"][0]["value"], "[REDACTED]")
                self.assertEqual(clean["spans"][0]["description"], "[REDACTED]")
                self.assertEqual(
                    clean["spans"][0]["data"],
                    {
                        "gen_ai.usage.input_tokens": 13,
                        "output_tokens": 8,
                        "cached_tokens": 5,
                        "total_tokens": 26,
                    },
                )
                self.assertEqual(
                    clean["tags"],
                    {"job": "job-17", "profile": "triage", "runtime": "hermes", "release": "release-sha"},
                )


class DispatchBoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dispatch = load("ziaflow-hermes/scripts/agent_dispatch.py", "dispatch_boundaries", fake_sentry())
        cls.dispatch.IS_WINDOWS = False
        cls.dispatch.HERMES_BIN = "hermes"

    def test_missing_credential_and_unavailable_model_are_subprocess_failures(self):
        cases = (
            (1, "missing provider credential"),
            (2, "requested model is unavailable"),
        )
        for returncode, stderr in cases:
            with self.subTest(stderr=stderr), patch.object(
                self.dispatch.subprocess,
                "run",
                return_value=subprocess.CompletedProcess([], returncode, stdout="", stderr=stderr),
            ) as run:
                result = self.dispatch.run_hermes_task("triage", "status only")
                self.assertFalse(result["success"])
                self.assertEqual(result["exit_code"], returncode)
                self.assertEqual(result["error"], stderr)
                command = run.call_args.args[0]
                self.assertEqual(command[-2:], ["--max-turns", "3"])
                self.assertEqual(command[5], "status only")
                self.assertFalse(run.call_args.kwargs["shell"])

    def test_orca_keeps_untrusted_command_parts_out_of_a_shell(self):
        with patch.object(self.dispatch.shutil, "which", return_value=None), patch.object(
            self.dispatch.subprocess,
            "run",
            return_value=subprocess.CompletedProcess([], 0, stdout="ok", stderr=""),
        ) as run:
            result = self.dispatch.run_orca_task('run "; echo unsafe"')
        self.assertTrue(result["success"])
        self.assertFalse(run.call_args.kwargs["shell"])
        self.assertEqual(run.call_args.kwargs["timeout"], 90)
        self.assertEqual(run.call_args.args[0], ["orca", "run", "; echo unsafe"])

    def test_default_timeout_success_and_timeout_expiry_are_bounded(self):
        success = subprocess.CompletedProcess([], 0, stdout="ok", stderr="")
        with patch.object(self.dispatch.subprocess, "run", return_value=success) as run:
            self.assertTrue(self.dispatch.run_hermes_task("triage", "status")["success"])
            self.assertEqual(run.call_args.kwargs["timeout"], 90)
        with patch.object(
            self.dispatch.subprocess, "run", side_effect=subprocess.TimeoutExpired(["hermes"], 90)
        ):
            result = self.dispatch.run_hermes_task("triage", "status")
        self.assertFalse(result["success"])
        self.assertEqual(result["exit_code"], -1)
        self.assertEqual(result["duration"], 90)
        with patch.object(
            self.dispatch.subprocess, "run", side_effect=subprocess.TimeoutExpired(["orca"], 90)
        ):
            result = self.dispatch.run_orca_task("status")
        self.assertFalse(result["success"])
        self.assertEqual(result["exit_code"], -1)
        self.assertEqual(result["duration"], 90)

    def test_hermes_propagates_correlation_in_a_copied_child_environment(self):
        with patch.dict(
            self.dispatch.os.environ,
            {"HERMES_ENV": "qa", "SENTRY_RELEASE": "release-sha"},
            clear=True,
        ), patch.object(
            self.dispatch.subprocess,
            "run",
            return_value=subprocess.CompletedProcess([], 0, stdout="ok", stderr=""),
        ) as run:
            self.dispatch.run_hermes_task("triage", "status", job_id="job-19")
        child_env = run.call_args.kwargs["env"]
        self.assertEqual(child_env["HERMES_JOB_ID"], "job-19")
        self.assertEqual(child_env["HERMES_PROFILE"], "triage")
        self.assertEqual(child_env["HERMES_RUNTIME"], "hermes")
        self.assertEqual(child_env["HERMES_ENV"], "qa")
        self.assertEqual(child_env["SENTRY_RELEASE"], "release-sha")
        self.assertFalse(run.call_args.kwargs["shell"])

    def test_dispatch_supplies_job_id_without_state_writes(self):
        with patch.object(self.dispatch, "record_handoff_state") as record, patch.object(
            self.dispatch, "run_hermes_task", return_value={"success": True, "exit_code": 0, "duration": 0}
        ) as run:
            self.dispatch.dispatch("job-20", "system", "hermes", "triage", "triage", "status")
        self.assertEqual(record.call_count, 2)
        run.assert_called_once_with(profile="triage", prompt="status", timeout=90.0, job_id="job-20")

    def test_windows_script_wrappers_are_rejected_without_a_shell(self):
        self.dispatch.IS_WINDOWS = True
        try:
            for suffix in ("cmd", "bat"):
                with self.subTest(suffix=suffix), patch.object(self.dispatch.subprocess, "run") as run:
                    self.dispatch.HERMES_BIN = f"hermes.{suffix}"
                    result = self.dispatch.run_hermes_task("triage", "status")
                    self.assertFalse(result["success"])
                    self.assertIn("native executable", result["error"])
                    run.assert_not_called()
        finally:
            self.dispatch.IS_WINDOWS = False
            self.dispatch.HERMES_BIN = "hermes"

    def test_invalid_timeouts_are_rejected_before_process_creation(self):
        invalid = (0, -1, 90.1, float("inf"), float("nan"), "not-a-number", True)
        with patch.object(self.dispatch.subprocess, "run") as run:
            for timeout in invalid:
                with self.subTest(timeout=timeout), self.assertRaises(ValueError):
                    self.dispatch.run_hermes_task("triage", "status", timeout=timeout)
                with self.subTest(timeout=timeout), self.assertRaises(ValueError):
                    self.dispatch.run_orca_task("status", timeout=timeout)
        run.assert_not_called()

    def test_dispatch_rejects_invalid_timeout_before_state_or_process_work(self):
        with patch.object(self.dispatch, "record_handoff_state") as record, patch.object(
            self.dispatch.subprocess, "run"
        ) as run, self.assertRaises(ValueError):
            self.dispatch.dispatch("job-1", "system", "hermes", "triage", "triage", "status", timeout=91)
        record.assert_not_called()
        run.assert_not_called()

    def test_failed_handoff_sets_privacy_safe_correlation_without_real_state(self):
        scope = Mock()
        pushed_scope = MagicMock()
        pushed_scope.__enter__.return_value = scope
        sdk = types.SimpleNamespace(push_scope=Mock(return_value=pushed_scope), capture_message=Mock())
        with patch.object(self.dispatch, "get_supabase_client_config", return_value=(None, None)), patch.object(
            self.dispatch.os, "makedirs"
        ), patch("builtins.open", mock_open()), patch.object(self.dispatch, "sentry_sdk", sdk), patch.dict(
            os.environ, {"HERMES_RELEASE": "release-sha", "HERMES_ENV": "qa"}, clear=True
        ):
            self.dispatch.record_handoff_state(
                "job-18",
                "system",
                "hermes",
                "triage",
                "failed",
                {"profile": "triage", "runtime": "hermes"},
                error_message="mocked provider failure",
            )

        self.assertEqual(
            scope.set_tag.call_args_list,
            [
                call("job", "job-18"),
                call("profile", "triage"),
                call("runtime", "hermes"),
                call("release", "release-sha"),
                call("environment", "qa"),
            ],
        )


if __name__ == "__main__":
    unittest.main()
