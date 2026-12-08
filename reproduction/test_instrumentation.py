"""Regression tests use explicit fake results, never a real optimizer."""
import hashlib
import json
import tempfile
import unittest
import warnings
from pathlib import Path
from types import SimpleNamespace

from instrumentation import RTTrace, checkpoint, metadata, plain, record_warnings, recover_bo


class InstrumentationTests(unittest.TestCase):
    def test_observation_no_extra_evaluations_or_changed_settings(self):
        calls, captured = [], {}
        def objective(x):
            calls.append(list(x))
            return x[0]**2
        def fake_minimize(fun, x0, **kwargs):
            captured.update(kwargs)
            self.assertEqual(x0, [2.])
            fun([2.]); value = fun([1.])
            kwargs['callback']([1.])
            return SimpleNamespace(success=True, status=0, message='fixture', x=[1.],
                                   fun=value, jac=[2.], nit=1, nfev=2, njev=1)
        author = SimpleNamespace(minimize=fake_minimize)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'trace.jsonl'
            with RTTrace(author, path) as trace:
                result = author.minimize(objective, [2.], method='L-BFGS-B', bounds=[(0., 3.)])
            self.assertIs(author.minimize, fake_minimize)
            self.assertTrue(result.success)
            self.assertEqual(calls, [[2.], [1.]])
            self.assertEqual(captured['bounds'], [(0., 3.)])
            self.assertEqual(captured['method'], 'L-BFGS-B')
            self.assertNotIn('options', captured)
            rows = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]
            self.assertEqual([r['event'] for r in rows], ['start', 'evaluation', 'evaluation', 'accepted_iterate', 'termination'])
            self.assertEqual(trace.results[0]['nfev'], 2)

    def test_exception_restores_module_binding(self):
        def failed(*args, **kwargs):
            raise RuntimeError('fixture failure')
        author = SimpleNamespace(minimize=failed)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'trace.jsonl'
            with self.assertRaises(RuntimeError):
                with RTTrace(author, path):
                    author.minimize(lambda x: 0., [1.])
            self.assertIs(author.minimize, failed)
            self.assertIn('fixture failure', path.read_text(encoding='utf-8'))

    def test_failed_result_recorded_without_mutating_it(self):
        result = SimpleNamespace(success=False, status=2, message='abnormal', x=[1.], fun=3.)
        author = SimpleNamespace(minimize=lambda *a, **kw: result)
        with tempfile.TemporaryDirectory() as directory:
            with RTTrace(author, Path(directory)/'trace.jsonl') as trace:
                self.assertIs(author.minimize(lambda x: 3., [1.]), result)
            self.assertFalse(trace.results[0]['success'])
            self.assertEqual(trace.results[0]['status'], 2)

    def test_existing_callback_forwarded(self):
        accepted = []
        def fake(fun, x0, **kw):
            kw['callback']([1.])
            return SimpleNamespace(success=True)
        author = SimpleNamespace(minimize=fake)
        with tempfile.TemporaryDirectory() as directory:
            with RTTrace(author, Path(directory)/'trace.jsonl'):
                author.minimize(lambda x: 0, [1.], callback=lambda x: accepted.append(x))
        self.assertEqual(accepted, [[1.]])

    def test_checkpoint_hash_and_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'fitted.pkl'
            info = checkpoint(path, {'bounds': {0: [0., 1.]}})
            self.assertEqual(info['sha256'], hashlib.sha256(path.read_bytes()).hexdigest())
            with self.assertRaises(FileExistsError):
                checkpoint(path, {})
        self.assertEqual(metadata({'bounds': {0: [0., 1.]}}), {'bounds': {'0': [0., 1.]}})
        self.assertEqual(plain(float('nan')), {'nonfinite': 'nan'})

    def test_warning_capture_does_not_suppress_original(self):
        with tempfile.TemporaryDirectory() as directory, warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter('always')
            with record_warnings(Path(directory)/'warnings.jsonl'):
                warnings.warn('fixture warning', RuntimeWarning)
            self.assertEqual(len(captured), 1)
            row = json.loads((Path(directory)/'warnings.jsonl').read_text(encoding='utf-8'))
            self.assertEqual(row['message'], 'fixture warning')

    def test_recover_distinguishes_incumbent_from_batch_loss(self):
        history = [dict(thresholds=[[1.]]*4, losses=[.1, .2, .3, .4], incumbent=.1),
                   dict(thresholds=[[1.]]*4, losses=[.2, .3, .4, .5], incumbent=.1)]
        result = recover_bo({'history': history})
        self.assertEqual(result['evaluations'], 8)
        self.assertTrue(result['first_eligible_stop_is_final'])
        self.assertEqual(result['batch_statistics'][-1]['incumbent_change'], 0.)
        self.assertGreater(result['final_batch_best_change'], 1e-5)
        history[-1]['incumbent'] = .4
        with self.assertRaises(ValueError):
            recover_bo({'history': history})

    def test_saved_bo_evaluation_accounting(self):
        path = Path(__file__).resolve().parents[1]/'evidence/pilot/record.json'
        record = json.loads(path.read_text(encoding='utf-8'))
        recovered = [recover_bo(log) for log in record['bo_log']]
        self.assertEqual(sum(r['evaluations'] for r in recovered), 160)
        self.assertEqual(sum(r['batches'] == 2 for r in recovered), 14)
        self.assertEqual(sum(r['batches'] == 3 for r in recovered), 4)
        self.assertTrue(all(r['first_eligible_stop_is_final'] for r in recovered))


if __name__ == '__main__':
    unittest.main()
