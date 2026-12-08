"""Small contract checks; never fits models or runs an optimizer."""
import importlib.util
import unittest

from cache import BENCHMARKS, ROOT, audit, select
from run import CASCADES


class CacheContracts(unittest.TestCase):
    def test_complete_cascade_set(self):
        self.assertEqual(len(CASCADES), 26)
        self.assertEqual(len({tuple(c) for c in CASCADES}), 26)
        self.assertTrue(all(c == sorted(set(c)) for c in CASCADES))

    @unittest.skipUnless((ROOT/'benchmarks/data/medmcqa/chain_results/medmcqa_full_llama_chain_results_train.pkl').is_file(), 'External upstream caches are deliberately not distributed')
    def test_selection_and_known_cache_anomalies(self):
        for name in ('medmcqa',):
            data, report = audit(name)
            chosen = select(name, data['train'])
            self.assertEqual(chosen, select(name, data['train']))
            self.assertTrue(20 <= len(chosen['indices']) <= 30)
            self.assertTrue(all(0 < n < len(chosen['indices']) for n in chosen['correct_counts']))
            self.assertEqual(report['train_test_prompt_overlap'], [[51, 154]] if name == 'mmlu' else [])
            self.assertEqual(report['train']['distinct_responses'], report['train']['rows'])


@unittest.skipUnless(importlib.util.find_spec('scipy') and importlib.util.find_spec('numpy'), 'Scientific dependencies not installed')
class MetricContracts(unittest.TestCase):
    def test_known_area_and_unit_invariance(self):
        from run import paired_auc
        curves = {'rt': [[2, .8], [4, .8]], 'bo': [[1, .7], [5, .7]]}
        bounds, metrics = paired_auc(curves)
        self.assertEqual(bounds, [2., 4.])
        self.assertAlmostEqual(metrics['rt']['auc'], .2)
        self.assertAlmostEqual(metrics['bo']['auc'], .3)
        _, scaled = paired_auc({m: [[x/1e6, y] for x, y in p] for m, p in curves.items()})
        self.assertAlmostEqual(scaled['rt']['auc'], .2)

    def test_conflicting_duplicate_cost_fails(self):
        from run import paired_auc
        with self.assertRaises(ValueError):
            paired_auc({'rt': [[1, .5], [1, .6], [2, .8]], 'bo': [[1, .4], [2, .7]]})

    def test_incomplete_summary_has_no_p_value(self):
        from run import summarize
        result = summarize([{'benchmark': 'pilot', 'cascade': [0, 1],
                             'metrics': {'rt': {'auc': .2}, 'bo': {'auc': .3}}}])
        self.assertIsNone(result['pilot']['one_sided_signed_rank_p'])


if __name__ == '__main__':
    unittest.main()
