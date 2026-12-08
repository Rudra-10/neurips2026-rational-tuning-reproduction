# Failed-attempt evidence

These redacted artifacts are retained to avoid hiding unsuccessful steps:

- [Python preflight failure](python_preflight_failure.txt): launcher/sandbox issue before a working environment was verified.
- [Dependency resolution conflict](dependency_resolution_failure.log): corrected before installation.
- [Original AUC failure](auc_integration_failure.log) and [failed manifest](auc_failure_manifest.json): optimization completed, numerical integration gate failed.
- [Float32 attempt](float32_attempt.log), [manifest](float32_manifest.json), [four-candidate history](float32_history.json) and [precision diagnosis](precision_diagnostic.json): stopped at prefix mismatch, then repaired with demonstrated route-equivalent memoization.

The later sensitivity manifest's preservation flag included its own live log;
[separate preservation review](../sensitivity/preservation_review.json) explains
that false positive. No historical result was silently relabeled.
Redacted path placeholders and original artifact paths in logs are provenance,
not executable file locations in this distribution.
