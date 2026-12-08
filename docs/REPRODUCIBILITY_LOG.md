# Reproducibility chronology

1. Audited author commit 0d9c8610de48960420ec2352855555a8c1e2c52f and cache coverage.
2. Defined a disclosed deterministic balanced subset (27 rows), seed 20261205.
3. Initial Python/sandbox and dependency-resolution failures were preserved.
4. First MedMCQA 1B?3B optimization completed; strict quadrature gate failed.
5. Replaced numerical quadrature with equivalent exact linear-segment integration;
   metric regressions and independent breakpoint-aware quadrature agreed.
6. Instrumented rerun preserved all comparable numeric outputs, captured fitted
   state privately and observed all 18 RT success statuses and 160 BO evaluations.
7. Five-batch training-only HEBO stopping sensitivity at lambda=1e-10 did not
   improve its incumbent. Initialization dtype mismatch was repaired; four losses
   were reused after identical-route checks, then 16 fresh calls completed 20.
8. Training-only upper-bound diagnostic confirmed the known better region.
9. Publication preparation excluded original code/raw data/fitted state, redacted
   host paths, ported entry points, validated tests/help/links/AUC and checked
   licensing. No optimization, installation, Git repository creation, commit,
   push, data deletion or paid compute occurred during this preparation.

This chronology supports a limited independent reconstruction. The complete
Table 8 aggregate remains inconclusive; the published original protocol has
unresolved details. See evidence/MANIFEST.json for source and public-copy hashes.
