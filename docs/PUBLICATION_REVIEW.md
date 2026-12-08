# Publication preparation review

Status: prepared for local review, not published. No GitHub repository, commit or
push was created. The original author checkout and historical outputs are read-only.

## Scope and exclusions

Included: independent source/tests; environment lock; aggregate curves, candidate
histories, subset indices, convergence diagnostics and redacted logs; original/private
and public-copy hashes; evidence of failed attempts and methodological deviations.
Excluded: original author code/notebooks, datasets/prompts/answers, per-example
labels/confidences/routing arrays, fitted models, binary checkpoints, model weights,
virtual environments, package caches, .git state, credentials and machine-local files.

## Licensing release gates

Independent code is now MIT licensed by Rudra Limbachiya (2026); see [scope](../LICENSE_SCOPE.md).
No upstream license was found in the pinned local author tree; do not vendor its
implementation/data without permission. Niagara's metadata names BSD but the full
terms were not established. No dependency package code is bundled. MedMCQA's
Apache-2.0 card is not a blanket license for generated response caches. See
[licensing review](LICENSING.md). Owner review of aggregate derived evidence remains
necessary; no legal clearance is asserted.

## Checks

Publication-copy validation completed: 25 tests ran, 24 passed and the external-cache
test was explicitly skipped without distributed inputs. That optional test also
passed separately against the existing pinned checkout. Saved AUC replay matched
both published pilot values; command help, syntax and local links passed. The
pattern scan found no recognized credentials or personal filesystem paths. See
[checks](publication-checks.json), [test log](publication-tests.log),
[external hash check](external-input-check.log), [external cache test](external-cache-test.log)
and [scan](publication-scan.log). No new optimization
or dependency installation is used for these checks. The portable RT/HEBO entry
points have not been experimentally rerun during preparation; their execution
requires external licensed/trusted inputs. Historical execution evidence is
separate from current ported source.

Pattern scans do not guarantee absence of every possible secret. Redacted logs
retain placeholders and source-relative provenance paths; these are not claimed
as current executable file paths. Only actual Markdown file links and current
entry points are required to resolve within this distribution.

## Remaining scientific limits

One reconstructed cascade/benchmark, unknown original subset/BO protocol, probability
fit warnings and inadequate HEBO training search coverage. Complete Table 8 remains
inconclusive. Endpoint-aware BO behavior and held-out diagnostic generalization have
not been tested. See [results](RESULTS.md) and [deviations](DEVIATIONS.md).

Packaging validation caught a quoted-string syntax issue and Windows default-text-encoding issue; both were corrected in the publication copy before final checks. No original research implementation was edited.
