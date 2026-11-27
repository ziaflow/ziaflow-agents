"""Opt-in integration check against an explicitly disposable local PostgREST."""
import concurrent.futures
import importlib.util
import os
from pathlib import Path
import unittest
import urllib.request
from unittest import mock
from urllib.parse import urlparse
import uuid

path = Path(__file__).parents[1] / "ziaflow-hermes" / "scripts" / "agent_dispatch.py"
spec = importlib.util.spec_from_file_location("integration_dispatcher", path)
dispatcher = importlib.util.module_from_spec(spec)
with mock.patch.dict("sys.modules", {"sentry_sdk": None}):
    spec.loader.exec_module(dispatcher)


@unittest.skipUnless(os.environ.get("ZIA12_LOCAL_POSTGREST") == "1", "local integration explicitly disabled")
class LocalPostgrestTest(unittest.TestCase):
    def test_atomic_claim(self):
        url = os.environ["SUPABASE_URL"]
        parsed = urlparse(url)
        self.assertEqual(parsed.scheme, "http")
        self.assertIn(parsed.hostname, ("127.0.0.1", "localhost", "::1"))
        self.assertEqual(parsed.port, 55433)
        issue = "synthetic-" + str(uuid.uuid4())
        result = {"success": True, "exit_code": 0, "output": "READY", "duration": 0}
        open_url = urllib.request.urlopen

        def local_postgrest(request, **kwargs):
            # Standalone PostgREST has no Supabase proxy or API-key authentication.
            request.full_url = request.full_url.replace('/rest/v1/', '/', 1)
            request.remove_header('Authorization')
            return open_url(request, **kwargs)

        with mock.patch.object(dispatcher, "get_supabase_client_config", return_value=(url, "synthetic")), \
             mock.patch.object(dispatcher.urllib.request, "urlopen", side_effect=local_postgrest), \
             mock.patch.object(dispatcher, "run_hermes_task", return_value=result) as execute:
            def submit(_):
                return dispatcher.dispatch(issue, "system", "hermes", "read-only",
                                           "coordinator", "echo READY", authorized=True)
            with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
                list(pool.map(submit, range(8)))
            self.assertEqual(execute.call_count, 1)
            claim_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"ziaflow-dispatch:{issue}:initial"))
            rows = dispatcher.handoff_request("GET", f"?id=eq.{claim_id}&select=*")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["state"], "completed")
        self.assertEqual(rows[0]["payload"]["output"], "READY")
        print(f"isolated_claim_id={claim_id} executions=1 rows=1")

