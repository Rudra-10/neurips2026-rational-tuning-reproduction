# Python provenance audit

Reviewed 2026-12-08. Inventory includes every current Python source/test and every archived `.py.txt` source. Independent expression was checked against assembly records, historical manifests and inspected source; this does not establish originality of published algorithms or a comprehensive legal similarity guarantee. No upstream/third-party implementation is bundled. Methodological adapters are explicitly identified.

| File | Classification / qualifications |
|---|---|
| `reproduction/auc.py` | independently authored; Independent exact linear-segment integral of the authors' metric convention; mathematical/methodological reuse. |
| `reproduction/cache.py` | independently authored; Independent cache/schema interoperability, restricted loading and balanced selection. |
| `reproduction/instrumentation.py` | independently authored; Independent non-invasive wrapper around module-local minimize; no SciPy optimizer implementation copied. |
| `reproduction/offline_pilot.py` | independently authored; Independent test/validation or orchestration code; external API/schema use only. |
| `reproduction/run.py` | independently authored; Independent implementation of reconstructed paper/notebook protocol; methodological adaptation, external RT/Niagara/HEBO APIs. No upstream optimizer implementation embedded. |
| `reproduction/test_auc.py` | independently authored; Independent test/validation or orchestration code; external API/schema use only. |
| `reproduction/test_instrumentation.py` | independently authored; Independent test/validation or orchestration code; external API/schema use only. |
| `reproduction/test_reconstruction.py` | independently authored; Independent test/validation or orchestration code; external API/schema use only. |
| `scripts/check_upstream.py` | independently authored; Independent test/validation or orchestration code; external API/schema use only. |
| `scripts/hebo_sensitivity.py` | independently authored; Independent driver adapting the reconstructed HEBO protocol; no HEBO internals vendored. |
| `scripts/publication_checks.py` | independently authored; Independent test/validation or orchestration code; external API/schema use only. |
| `scripts/recalculate_auc.py` | independently authored; Independent test/validation or orchestration code; external API/schema use only. |
| `scripts/release_audit.py` | independently authored; Independent publication audit utility, added 2026-12-08. |
| `scripts/upper_bound.py` | independently authored; Independent adapter; AST-loads two upstream author functions at runtime, which remain external and outside MIT. |
| `scripts/validate_publication.py` | independently authored; Independent test/validation or orchestration code; external API/schema use only. |
| `provenance/executed_independent_sources/auc.py.txt` | independently authored historical source; Archived reconstruction implementation; protocol/API adaptation where applicable. Preserved unchanged, not a current entry point. |
| `provenance/executed_independent_sources/cache.py.txt` | independently authored historical source; Archived reconstruction implementation; protocol/API adaptation where applicable. Preserved unchanged, not a current entry point. |
| `provenance/executed_independent_sources/instrumentation.py.txt` | independently authored historical source; Archived reconstruction implementation; protocol/API adaptation where applicable. Preserved unchanged, not a current entry point. |
| `provenance/executed_independent_sources/offline_pilot.py.txt` | independently authored historical source; Archived reconstruction implementation; protocol/API adaptation where applicable. Preserved unchanged, not a current entry point. |
| `provenance/executed_independent_sources/run.py.txt` | independently authored historical source; Archived reconstruction implementation; protocol/API adaptation where applicable. Preserved unchanged, not a current entry point. |
| `provenance/executed_independent_sources/sensitivity_continuation.py.txt` | independently authored historical source; Archived reconstruction implementation; protocol/API adaptation where applicable. Preserved unchanged, not a current entry point. |
| `provenance/executed_independent_sources/sensitivity_experiment.py.txt` | independently authored historical source; Archived reconstruction implementation; protocol/API adaptation where applicable. Preserved unchanged, not a current entry point. |
| `provenance/executed_independent_sources/sensitivity_precision_diagnostic.py.txt` | independently authored historical source; Archived reconstruction implementation; protocol/API adaptation where applicable. Preserved unchanged, not a current entry point. |

Hashes and prior-manifest comparisons are in SOURCE_AUDIT.json. Archived public-copy SHA values are authoritative; generic redaction labels can say sanitized even when source and public hashes happen to match. Evidence and archived sources were not edited.
