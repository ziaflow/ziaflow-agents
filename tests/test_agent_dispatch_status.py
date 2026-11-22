import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('dispatcher', Path(__file__).resolve().parents[1] / 'ziaflow-hermes' / 'scripts' / 'agent_dispatch.py')
dispatcher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dispatcher)


class DispatchStates(unittest.TestCase):
    def run_dispatch(self, target, success):
        worker = {'hermes': 'run_hermes_task', 'orca': 'run_orca_task',
                  'antigravity': 'run_antigravity_task'}[target]
        with patch.object(dispatcher, 'record_handoff_state') as record, \
             patch.object(dispatcher, worker, return_value={'success': success, 'exit_code': 0 if success else 1}):
            result = dispatcher.dispatch('fixture-1', 'system', target, 'test', 'fixture', 'synthetic')
        return result, record.call_args_list[-1].kwargs['state']

    def test_queue_acceptance_is_not_completion(self):
        result, state = self.run_dispatch('antigravity', True)
        self.assertEqual((result['handoff_state'], state), ('queued', 'queued'))

    def test_successful_direct_execution_remains_completed(self):
        for target in ('hermes', 'orca'):
            with self.subTest(target=target):
                result, state = self.run_dispatch(target, True)
                self.assertEqual((result['handoff_state'], state), ('completed', 'completed'))

    def test_failure_remains_failed(self):
        for target in ('antigravity', 'hermes', 'orca'):
            with self.subTest(target=target):
                result, state = self.run_dispatch(target, False)
                self.assertEqual((result['handoff_state'], state), ('failed', 'failed'))


if __name__ == '__main__':
    unittest.main()
