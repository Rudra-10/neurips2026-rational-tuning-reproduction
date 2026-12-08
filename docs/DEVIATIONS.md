# Reconstruction choices and failed attempts

The complete Table 8 claim remains inconclusive. The original low-sample indices,
sampling seed, calibration allocation and HEBO implementation were unavailable.

- One MedMCQA 1B→3B cascade only; not 26 cascades across six benchmarks. No grid-search comparator or 26-cascade Wilcoxon result.
- Base seed 20261205; three rounds of correct/incorrect selection for each of five models, unioned to 27 rows. A top-up rule was defined but not used. Calibration and fitting use those same rows; the original allocation is unknown.
- HEBO uses a GP, four suggestions, fresh seeded optimizer per sensitivity, initial random-observation target two, absolute incumbent change <1e-5, cap 50 batches. The paper's exact loss statistic/defaults are unresolved.
- Shared RT-derived sensitivity schedule and interior confidence bounds inset by .001; midpoint RT starts; probability-mass infilling .1. Hard-label BO error versus fitted RT expected error.
- Selected-subset token means for training, held-out mean token costs for final scoring, historical prices and cumulative mean costs. Extension of the author's RT/GS overlap interval to RT/BO is reconstructed.
- Deterministic integration is mathematically equivalent to the author's linear interpolant integral; conflicting equal-cost points fail instead of choosing a test-label envelope.
- Dependency versions are reconstructed, not an original environment lockfile.

## Preserved failures

The initial environment launcher was inaccessible/broken from the agent sandbox;
unsandboxed verification later established a working Python 3.11.9 installation.
Dependency resolution had a duplicate-URL conflict and a download timeout.

The first pilot completed optimization but failed its strict quadrature-warning
gate. Piecewise-linear integration repaired the metric without refitting.

The five-batch sensitivity attempt initially reloaded float64 bounds as Python
floats, causing float32 Sobol arithmetic. It stopped after four scores. Restoring
the original NumPy scalar types reproduced proposals exactly. Identical training
routes justified reuse of those four losses; 16 further score calls completed
20 actual calls in total. This is documented memoization, not 24 new evaluations.

The continuation's raw preservation flag falsely included its own live tee log.
The separately scoped pre-experiment inventory verified historical outputs unchanged.
Raw flags and the explanation are preserved in evidence.

Publication code is a portable adaptation, not byte-identical executed code.
Historical independent source snapshots are textual provenance, not current entry
points. Public tests and saved-evidence replay are checked; the ported optimizer
entry points have not been rerun during publication preparation.
