import importlib.util
import json
import os
from pathlib import Path
import runpy
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

from ruamel.yaml import YAML
from hermes_cli.config import _expand_env_vars
from plugins.dashboard_auth import basic

ROOT = Path(__file__).parent / 'ziaflow-hermes'

class SecurityCandidateTest(unittest.TestCase):
    def config(self, name):
        return YAML(typ='safe').load((ROOT / 'profiles' / name / 'config.yaml').read_text(encoding='utf-8'))

    def test_coordinator_hermes_header_reference(self):
        cfg = self.config('coordinator')
        value = cfg['mcp_servers']['composio']['headers']['x-consumer-api-key']
        self.assertEqual(value, '${COMPOSIO_API_KEY}')
        with patch.dict(os.environ, {'COMPOSIO_API_KEY': 'synthetic-only-key'}):
            self.assertEqual(_expand_env_vars(value), 'synthetic-only-key')
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(_expand_env_vars(value), '${COMPOSIO_API_KEY}')

    def test_dashboard_uses_environment_and_fails_closed_without_password(self):
        env = {'HERMES_DASHBOARD_BASIC_AUTH_PASSWORD_HASH': basic.hash_password('synthetic-password'),
               'HERMES_DASHBOARD_BASIC_AUTH_SECRET': 'synthetic-signing-secret!'}
        for name in ('copywriter', 'seo-bot'):
            section = self.config(name)['dashboard']['basic_auth']
            self.assertFalse(section['password_hash'])
            self.assertFalse(section['secret'])
            with patch.object(basic, '_load_config_basic_auth_section', return_value=section):
                with patch.dict(os.environ, env, clear=True):
                    settings = basic._settings()
                    self.assertEqual(settings['password_hash'], env['HERMES_DASHBOARD_BASIC_AUTH_PASSWORD_HASH'])
                    self.assertTrue(settings['secret'])
                with patch.dict(os.environ, {}, clear=True):
                    with self.assertRaises(basic.SkipRegistration):
                        basic._settings()

    def test_sync_preserves_existing_composio_without_writing_secret(self):
        script = ROOT / 'scripts' / 'sync_mcp_and_prune.py'
        with patch.dict(sys.modules, {'yaml': types.ModuleType('yaml')}):
            scope = runpy.run_path(str(script), run_name='candidate_test')
        self.assertEqual(scope['SHARED_MCPS']['composio']['headers']['x-consumer-api-key'], '${COMPOSIO_API_KEY}')
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'mcp.json'
            initial = {'mcpServers': {'composio': {'marker': 'existing-synthetic'}}}
            path.write_text(json.dumps(initial), encoding='utf-8')
            fn = scope['sync_orca_mcps']
            fn.__globals__['ORCA_CONFIG_DIR'] = temp
            with patch.dict(os.environ, {'COMPOSIO_API_KEY': 'synthetic-only-key'}):
                fn()
            written = path.read_text(encoding='utf-8')
            self.assertNotIn('synthetic-only-key', written)
            self.assertEqual(json.loads(written)['mcpServers']['composio'], initial['mcpServers']['composio'])

if __name__ == '__main__':
    unittest.main()
