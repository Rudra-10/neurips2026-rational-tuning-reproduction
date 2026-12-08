# Independent Rational Tuning reproduction

An independent ML reproduction study prepared for NeurIPS 2026 reproduction work.
**Status: reconstructed MedMCQA 1B→3B pilot completed; the complete Table 8 claim
remains inconclusive.** This is not an official author release or endorsement.

Paper: Michael J. Zellinger and Matt Thomson, [Rational Tuning of LLM Cascades via
Probabilistic Modeling, arXiv:2501.09345v4](https://arxiv.org/abs/2501.09345v4).
Original source commit: `0d9c8610de48960420ec2352855555a8c1e2c52f`.
See [attribution](ATTRIBUTION.md), [results](docs/RESULTS.md),
[deviations](docs/DEVIATIONS.md) and [licensing review](docs/LICENSING.md).

## What was reproduced

The experiment replays cached responses from Llama 3.2 1B→3B on MedMCQA, using
27 deterministic balanced training rows and 1,000 held-out examples. It reuses
the pinned authors' Rational Tuning implementation and reconstructs a HEBO
baseline. Only this one cascade/benchmark has been executed. The paper's Table 8
uses 26 cascades and six benchmarks; its reported aggregate AUCs cannot be
directly compared with this single-cascade result. Table 8 reports aggregate AUCs
of 0.325 for Rational Tuning and 0.338 for BO; this project has not reproduced
that aggregate.

| Reconstructed pilot | Error-cost AUC ↓ |
|---|---:|
| Rational Tuning | **0.570344382022472** |
| HEBO | **0.570811235955056** |

AUC integration and instrumentation regressions pass. Nevertheless, HEBO missed
a better feasible training threshold—even after five batches at lambda=1e-10.
An explicit upper-bound diagnostic gives 14/27 correct versus HEBO's 10/27.
This limits conclusions about comparative optimizer quality. The source study's
sampling and BO details remain partially unknown, and RT probability fitting
emitted warnings. No statistical claim follows from one cascade.

## Inspect results without datasets or optimization

Use Python 3.11.9 for the recorded environment. From this folder on Windows:

```powershell
py -3.11 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.lock.txt
.venv/Scripts/python.exe -m unittest discover -s reproduction -p "test_*.py" -v
.venv/Scripts/python.exe scripts/recalculate_auc.py
.venv/Scripts/python.exe scripts/validate_publication.py
```

On POSIX systems use `python3.11 -m venv .venv` and `.venv/bin/python`; this exact
lock was tested on Windows and POSIX compatibility is not claimed. HEBO's older
`pymoo` may build from source; missing compiled speedups affect runtime. No model
weights, GPU, API key or paid inference is needed. Package installation commands
are for the reader; no installation is performed by the analysis scripts.

The raw-cache integration test is explicitly skipped when external caches are
absent. The aggregate AUC/history tests do not need those caches. Evidence files
are independent aggregate outputs, not raw dataset/response redistribution.

## Re-run the reconstructed pilot (optional, local CPU)

First review the [licensing restrictions](docs/LICENSING.md). Obtain a trusted
upstream checkout separately, subject to its terms; the original implementation
and caches are deliberately not included or automatically downloaded.

```powershell
# Example for a separately obtained checkout; not executed by this project:
git clone https://github.com/mzelling/rational-llm-cascades.git external/rational-llm-cascades
git -C external/rational-llm-cascades checkout 0d9c8610de48960420ec2352855555a8c1e2c52f
$env:RATIONAL_TUNING_UPSTREAM = (Resolve-Path external/rational-llm-cascades).Path
.venv/Scripts/python.exe scripts/check_upstream.py
.venv/Scripts/python.exe reproduction/offline_pilot.py outputs/pilot
```

Git Bash equivalent: `export RATIONAL_TUNING_UPSTREAM="$PWD/external/rational-llm-cascades"`.
The wrapper fixes the seed at 20261205 and verifies the bundled 27-row subset.
Only MedMCQA [0,1] is executed. It blocks outbound socket connections, writes
new private outputs under `outputs/`, and preserves upstream files. Never run
untrusted pickle files. The restricted input reader supports these historical
caches, while trusted fitted checkpoints remain private and version-sensitive.
Allow roughly 10 minutes for the measured pilot, with hardware-dependent time.

Optional *new* training-only diagnostics, after an authorized local pilot:

```powershell
.venv/Scripts/python.exe scripts/hebo_sensitivity.py --pilot-output outputs/pilot --output outputs/sensitivity
.venv/Scripts/python.exe scripts/upper_bound.py --pilot-output outputs/pilot --output outputs/upper-bound.json
```

Those commands execute additional training scores/search and are distinct from
the evidence-only commands above. They do not rerun RT or compute test AUC.
The portable sensitivity runner restores original NumPy float64 bound types and
makes 20 fresh calls; the historical recovery reused four route-equivalent calls.
Do not overwrite the preserved evidence or tune settings against held-out AUC.

## Evidence and release readiness

- [Pilot record](evidence/pilot/record.json), [RT diagnostics](evidence/pilot/rt_diagnostics.json), [training subset](evidence/pilot/subset.json).
- [Sensitivity result](evidence/sensitivity/result.json), [upper-bound result](evidence/upper_bound/result.json), [all 20 candidates](evidence/diagnostic/all-20-candidates.csv).
- [Evidence provenance/redaction manifest](evidence/MANIFEST.json) and [failed-attempt guide](evidence/failed_attempts/README.md).
- [Publication review](docs/PUBLICATION_REVIEW.md), including exclusions, checks and remaining release gates.

Personal filesystem paths are redacted; original and public-copy hashes are
distinctly recorded. Raw questions, responses, per-example labels/confidences,
fitted models, credentials, environments and package caches are excluded.
No GitHub repository has been created, committed or pushed by this preparation.
Independent source and tests are licensed under [MIT](LICENSE), copyright 2026 Rudra Limbachiya; see [scope](LICENSE_SCOPE.md), [source provenance](provenance/SOURCE_AUDIT.md) and [third-party notices](THIRD_PARTY_NOTICES.md). Niagara's exact BSD terms remain unresolved; dependency code is excluded. See [command validation](docs/COMMAND_VALIDATION.md) for commands not fully tested and the [publication dry run](docs/release-audit/WOULD_TRACK.txt).
