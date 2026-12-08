# Results and scientific status

## Reconstructed pilot

| Metric | Rational Tuning | HEBO |
|---|---:|---:|
| Normalized test error-cost AUC | 0.570344382022472 | 0.570811235955056 |

Same 27 training rows, same two models and 1,000 held-out MedMCQA examples.
Shared cost interval: [17.4786352, 32.4957832] dollars per million queries.
Exact piecewise-linear integration agrees with breakpoint-aware quadrature to
floating-point precision. Twenty-five existing tests passed before the instrumented
run. Both AUCs and all comparable recorded histories matched the prior pilot.

All 18 RT solves reported status 0: 17 projected-gradient stops and one relative
objective-reduction stop. Final returned raw finite-difference gradient ~.08193
crosses an interpolation-grid corner; saved left/right slopes indicate a local
minimum. This is not a proof of global optimality. Three beta-fit warnings remain.
HEBO used 160 training evaluations across 18 sensitivities, stopping after 2–3 batches.
Primary instrumented run: 609.05 s wall, 408.92 s CPU, 478.11 MiB peak working set.
Recording overhead and machine variability preclude a clean speed comparison.

## Training-only HEBO diagnostics (lambda=1e-10)

| Candidate | Training correct | Training loss |
|---|---:|---:|
| Original two-batch incumbent | 10/27 | 0.6296296313157751 |
| Five-batch incumbent | 10/27 | 0.6296296313157751 |
| Known lambda=0 threshold, scored at lambda=1e-10 | 14/27 | 0.4814814845526749 |
| Allowed upper bound | 14/27 | 0.4814814845526749 |

The corrected sensitivity prefix matched the original two batches exactly.
Twenty distinct proposals generated only two routing patterns. The known better
cell occupies the top ~1.06% of the domain, and the allowed upper bound has the
same training routing as that known threshold. No incorrect objective/bound
mapping was found. Saved GP posteriors/acquisition pools were unavailable, so
the exact internal cause of poor exploration remains uncertain.

No held-out AUC was used to choose these diagnostic thresholds or stopping rules.
Endpoint-aware initialization would reveal a better training candidate, but its
later BO behavior and held-out performance have not been tested. This is evidence
of baseline search-adequacy limitations in this reconstruction, not a paper-level
comparison. The Table 8 aggregate is neither established nor refuted here.
