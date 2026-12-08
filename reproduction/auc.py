"""Exact integration of the authors' linear correctness-versus-cost interpolant.

No threshold selection, curve envelope, smoothing or extrapolation is performed.
"""
from bisect import bisect_right
from math import fsum, isfinite


def canonical_curve(points):
    rows = []
    for point in points:
        if len(point) != 2:
            raise ValueError('Each curve point must contain cost and correctness')
        x, y = map(float, point)
        if not isfinite(x) or not isfinite(y) or x < 0 or not 0 <= y <= 1:
            raise ValueError('Costs must be finite/nonnegative and correctness in [0,1]')
        rows.append((x, y))
    rows.sort(key=lambda p: p[0])
    unique = []
    for x, y in rows:
        if unique and x == unique[-1][0]:
            if y != unique[-1][1]:
                raise ValueError('Conflicting correctness at duplicate cost')
        else:
            unique.append((x, y))
    if len(unique) < 2:
        raise ValueError('At least two distinct cost coordinates are required')
    return unique


def linear_area(curve, a, b):
    """Return raw correctness area and normalized error area on [a,b]."""
    a, b = float(a), float(b)
    if not isfinite(a) or not isfinite(b) or not a < b:
        raise ValueError('A finite positive-width interval is required')
    xs = [p[0] for p in curve]
    if a < xs[0] or b > xs[-1]:
        raise ValueError('Integration interval would require extrapolation')

    def value(t):
        if t == xs[-1]:
            return curve[-1][1]
        i = bisect_right(xs, t)-1
        left, right = curve[i], curve[i+1]
        fraction = (t-left[0])/(right[0]-left[0])
        return (1-fraction)*left[1] + fraction*right[1]

    clipped = [(a, value(a))] + [(x, y) for x, y in curve if a < x < b] + [(b, value(b))]
    width = b-a
    # Each trapezoid is the exact integral of its affine segment, up to floating
    # arithmetic. Sum in normalized coordinates to preserve the cost-unit invariant.
    normalized_correctness = fsum((right[0]-left[0])/width * (left[1]+right[1])/2
                                  for left, right in zip(clipped, clipped[1:]))
    return normalized_correctness*width, 1-normalized_correctness


def paired_auc(points):
    if len(points) < 2:
        raise ValueError('A paired comparison requires at least two curves')
    curves = {method: canonical_curve(values) for method, values in points.items()}
    a = max(c[0][0] for c in curves.values())
    b = min(c[-1][0] for c in curves.values())
    if b <= a:
        raise ValueError('No positive shared observed cost interval')
    result = {}
    for method, curve in curves.items():
        area, error_auc = linear_area(curve, a, b)
        result[method] = {'auc': error_auc, 'correctness_area': area,
                          'integration_method': 'exact_piecewise_linear',
                          'quadrature_error': None, 'unique_cost_count': len(curve)}
    return [a, b], result
