"""Metric-only regressions; no imports of RT or HEBO."""
import json
import math
import unittest
from pathlib import Path

from auc import canonical_curve, linear_area, paired_auc


class LinearIntegration(unittest.TestCase):
    def test_unsorted_and_identical_duplicates(self):
        curves = {'rt': [[4, .8], [2, .8], [2, .8]], 'bo': [[5, .7], [1, .7]]}
        bounds, m = paired_auc(curves)
        self.assertEqual(bounds, [2., 4.])
        self.assertAlmostEqual(m['rt']['auc'], .2)
        self.assertAlmostEqual(m['bo']['auc'], .3)

    def test_conflicting_duplicates_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Conflicting'):
            canonical_curve([[1, .5], [1, .6], [2, .7]])

    def test_clipped_linear_segment(self):
        area, auc = linear_area(canonical_curve([[0, 0], [4, 1]]), 1, 3)
        self.assertAlmostEqual(area, 1)
        self.assertAlmostEqual(auc, .5)

    def test_interior_knots(self):
        area, auc = linear_area(canonical_curve([[0, 0], [1, 1], [2, 0]]), 0, 2)
        self.assertAlmostEqual(area, 1)
        self.assertAlmostEqual(auc, .5)

    def test_near_duplicates_not_merged(self):
        x = math.nextafter(1., 2.)
        self.assertEqual(len(canonical_curve([[1, .2], [x, .8], [2, .9]])), 3)

    def test_degenerate_curves(self):
        for curve in ([], [[1, .5]], [[1, .5], [1, .5]]):
            with self.subTest(curve=curve), self.assertRaises(ValueError):
                canonical_curve(curve)

    def test_invalid_values_and_shapes(self):
        for bad in ([[1, float('nan')], [2, .5]], [[float('inf'), .5], [2, .5]],
                    [[-1, .5], [2, .5]], [[1, 1.1], [2, .5]], [[1, .2, 3], [2, .5]]):
            with self.subTest(curve=bad), self.assertRaises(ValueError):
                canonical_curve(bad)

    def test_invalid_intervals(self):
        curve = canonical_curve([[1, .5], [2, .8]])
        for a, b in ((1, 1), (2, 1), (0, 2), (1, 3), (float('nan'), 2)):
            with self.subTest(bounds=(a, b)), self.assertRaises(ValueError):
                linear_area(curve, a, b)

    def test_disjoint_and_touching_bounds(self):
        for start in (2, 3):
            with self.assertRaises(ValueError):
                paired_auc({'rt': [[0, .5], [2, .6]], 'bo': [[start, .5], [4, .6]]})

    def test_correctness_endpoints(self):
        for correctness in (0, 1):
            _, auc = linear_area(canonical_curve([[1, correctness], [2, correctness]]), 1, 2)
            self.assertEqual(auc, 1-correctness)

    def test_units_and_large_offset(self):
        base = {'rt': [[1, .2], [2, .7], [3, .9]], 'bo': [[1, .4], [3, .8]]}
        _, expected = paired_auc(base)
        for scale, offset in ((1e-6, 0), (1e6, 0), (1, 1e12)):
            _, actual = paired_auc({m: [[x*scale+offset, y] for x, y in p] for m, p in base.items()})
            for m in base:
                self.assertAlmostEqual(actual[m]['auc'], expected[m]['auc'], places=14)

    def test_saved_pilot_regression(self):
        path = Path(__file__).resolve().parents[1]/'evidence/pilot/record.json'
        record = json.loads(path.read_text(encoding='utf-8'))
        bounds, metrics = paired_auc(record['points'])
        self.assertAlmostEqual(bounds[0], 17.4786352)
        self.assertAlmostEqual(bounds[1], 32.4957832)
        self.assertAlmostEqual(metrics['rt']['auc'], .570344382022472, places=14)
        self.assertAlmostEqual(metrics['bo']['auc'], .5708112359550562, places=14)


if __name__ == '__main__':
    unittest.main()
