import importlib.util
import json
import sqlite3
import subprocess
import sys
import threading
import unittest
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest import mock

path = Path(__file__).parents[1] / "ziaflow-hermes" / "scripts" / "agent_dispatch.py"
spec = importlib.util.spec_from_file_location("acceptance_dispatcher", path)
dispatcher = importlib.util.module_from_spec(spec)
with mock.patch.dict(sys.modules, {"sentry_sdk": None}):
    spec.loader.exec_module(dispatcher)


class Store:
    def __init__(self):
        self.db = sqlite3.connect(":memory:", check_same_thread=False)
        self.db.execute("create table handoffs (id text primary key, row text not null)")
        self.lock = threading.Lock()

    def request(self, method, query, data=None):
        with self.lock:
            if method == "POST":
                try:
                    self.db.execute("insert into handoffs values (?, ?)", (data["id"], json.dumps(data)))
                    self.db.commit()
                except sqlite3.IntegrityError:
                    raise urllib.error.HTTPError("", 409, "conflict", {}, None)
                return [dict(data)]
            filters = dict(part.split("=eq.", 1) for part in query[1:].split("&") if "=eq." in part)
            item = self.db.execute("select row from handoffs where id=?", (filters["id"],)).fetchone()
            if not item:
                return []
            row = json.loads(item[0])
            for key, expected in filters.items():
                actual = row.get("payload", {}).get("writeback") if key == "payload->>writeback" else row.get(key)
                if str(actual) != expected:
                    return []
            if method == "PATCH":
                row.update(data)
                self.db.execute("update handoffs set row=? where id=?", (json.dumps(row), row["id"]))
                self.db.commit()
            return [row]

    def row(self):
        return json.loads(self.db.execute("select row from handoffs").fetchone()[0])


class DispatchAcceptance(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        self.addCleanup(self.store.db.close)
        self.request = mock.patch.object(dispatcher, "handoff_request", side_effect=self.store.request)
        self.request_mock = self.request.start()
        self.addCleanup(self.request.stop)
        self.execution = mock.patch.object(dispatcher, "run_hermes_task", return_value={
            "success": True, "exit_code": 0, "output": "READY", "duration": 0})
        self.execute = self.execution.start()
        self.addCleanup(self.execution.stop)

    def dispatch(self, **kwargs):
        kwargs.setdefault("authorized", True)
        return dispatcher.dispatch("ZIA-12", "system", "hermes", "read-only",
                                   "coordinator", "echo READY", **kwargs)

    def test_repeated_assignment_executes_once_and_persists_output(self):
        self.dispatch()
        self.dispatch()
        self.assertEqual(self.execute.call_count, 1)
        self.assertEqual(self.store.row()["payload"]["output"], "READY")

    def test_completed_output_is_in_handoff_evidence(self):
        self.dispatch()
        self.assertEqual(self.store.row()["payload"]["output"], "READY")

    def test_concurrent_claims_have_one_owner(self):
        with ThreadPoolExecutor(max_workers=8) as pool:
            list(pool.map(lambda _: self.dispatch(), range(8)))
        self.assertEqual(self.execute.call_count, 1)

    def test_failed_execution_is_limited_to_two_attempts(self):
        self.execute.return_value = {"success": False, "exit_code": 1, "output": "", "duration": 0}
        for _ in range(4):
            self.dispatch()
        self.assertEqual(self.execute.call_count, 2)
        self.assertEqual(self.store.row()["retry_count"], 1)

    def test_nonzero_child_exit_is_uncertain_and_never_reexecuted(self):
        self.execution.stop()  # Exercise the actual runner, not its mocked result.
        for target, execution in (("hermes", "hermes-fixture"), ("orca", "orca-fixture")):
            with self.subTest(target=target), mock.patch.object(dispatcher, "IS_WINDOWS", False), \
                 mock.patch.object(dispatcher.subprocess, "run", return_value=
                                   subprocess.CompletedProcess([], 1, "", "late failure")) as child:
                args = ("ZIA-12", "system", target, "read-only", "fixture", "synthetic")
                first = dispatcher.dispatch(*args, authorized=True, execution=execution)
                second = dispatcher.dispatch(*args, authorized=True, execution=execution)
                child.assert_called_once()
                self.assertEqual("uncertain", first["status"])
                self.assertEqual("uncertain", second["status"])

    def test_ambiguous_child_error_is_not_reexecuted(self):
        self.execution.stop()
        with mock.patch.object(dispatcher, "IS_WINDOWS", False), \
             mock.patch.object(dispatcher.subprocess, "run", side_effect=UnicodeError("decode failure")) as child:
            first = self.dispatch()
            second = self.dispatch()
        child.assert_called_once()
        self.assertEqual("uncertain", first["status"])
        self.assertEqual("uncertain", second["status"])

    def test_timeout_is_not_automatically_retried(self):
        self.execute.return_value = {"success": False, "exit_code": -1, "output": "", "duration": 0}
        self.dispatch()
        self.dispatch()
        self.assertEqual(self.execute.call_count, 1)

    def test_ambiguous_queue_response_is_uncertain_and_not_retried(self):
        uncertain = {"success": False, "accepted": None, "status": "uncertain", "exit_code": None}
        with mock.patch.object(dispatcher, "run_antigravity_task", return_value=uncertain) as enqueue:
            args = ("ZIA-12", "system", "antigravity", "code", "fixture", "synthetic")
            first = dispatcher.dispatch(*args, authorized=True)
            second = dispatcher.dispatch(*args, authorized=True)
        self.assertEqual("uncertain", first["status"])
        self.assertEqual("uncertain", second["status"])
        self.assertEqual("uncertain", self.store.row()["state"])
        enqueue.assert_called_once()

    def test_comment_event_does_not_dispatch(self):
        self.dispatch(event_type="comment")
        self.assertEqual(self.execute.call_count, 0)

    def test_missing_authorization_does_not_claim_or_execute(self):
        result = self.dispatch(authorized=False)
        self.assertFalse(result["success"])
        self.request_mock.assert_not_called()
        self.execute.assert_not_called()

    def test_missing_claim_store_fails_closed(self):
        self.request.stop()
        with mock.patch.object(dispatcher, "handoff_request", side_effect=OSError()):
            self.assertFalse(self.dispatch()["success"])
        self.execute.assert_not_called()

    def test_authorized_new_execution_has_separate_claim(self):
        self.dispatch()
        self.dispatch(execution="authorized-rerun-1")
        self.assertEqual(self.execute.call_count, 2)

    def test_writeback_retry_does_not_rerun_execution(self):
        unconfirmed = {"ok": False, "error": {"code": "linear_write_unconfirmed", "data": {"writeId": "write-1"}}}
        responses = [
            subprocess.CompletedProcess([], 1, json.dumps(unconfirmed), ""),
            subprocess.CompletedProcess([], 0, json.dumps({"ok": True, "result": {"id": "comment-1"}}), ""),
        ]
        with mock.patch.object(dispatcher.subprocess, "run", side_effect=responses) as write:
            self.dispatch(linear_issue="ZIA-12")
            self.assertEqual(self.store.row()["payload"]["writeback"], "retryable")
            self.dispatch(linear_issue="ZIA-12")
            self.dispatch(linear_issue="ZIA-12")
        self.assertEqual(self.execute.call_count, 1)
        self.assertEqual(write.call_count, 2)
        self.assertIn("--write-id", write.call_args.args[0])
        self.assertIn("ZIA-12", write.call_args.args[0])
        self.assertIn("READY", write.call_args.kwargs["input"])
        self.assertEqual(self.store.row()["payload"]["writeback"], "sent")

    def test_ambiguous_write_without_replay_id_stops(self):
        response = {"ok": False, "error": {"code": "linear_write_unconfirmed", "data": {}}}
        with mock.patch.object(dispatcher.subprocess, "run", return_value=subprocess.CompletedProcess([], 1, json.dumps(response), "")) as write:
            self.dispatch(linear_issue="ZIA-12")
            self.dispatch(linear_issue="ZIA-12")
        self.assertEqual(write.call_count, 1)
        self.assertEqual(self.execute.call_count, 1)
        self.assertEqual(self.store.row()["payload"]["writeback"], "unconfirmed")

    def test_arbitrary_output_and_unapproved_fields_are_not_persisted(self):
        self.execute.return_value.update(output="private@example.com unlabeled-sensitive-value", extra="private")
        self.dispatch()
        payload = self.store.row()["payload"]
        self.assertIsNone(payload["output"])
        self.assertNotIn("extra", payload)
        self.assertNotIn("private", json.dumps(payload))


if __name__ == "__main__":
    unittest.main()

