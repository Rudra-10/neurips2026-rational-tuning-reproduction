# Licensing and redistribution review

Review date: 2026-12-08. Independent code: MIT, Copyright (c) 2026 Rudra Limbachiya; see [scope](../LICENSE_SCOPE.md).

| Material | Evidence checked | Distribution decision |
|---|---|---|
| Pinned author repository | Local `git ls-tree` has no LICENSE/COPYING/NOTICE at commit `0d9c8610de48960420ec2352855555a8c1e2c52f` | Excluded; use a separately obtained trusted checkout subject to its terms. Permission is needed before vendoring/sublicensing. |
| Original response/data caches | No explicit cache redistribution grant established | Excluded, including all questions, answers, prompts and per-example arrays. |
| MedMCQA | [Dataset card](https://huggingface.co/datasets/openlifescienceai/medmcqa/blob/main/README.md) declares Apache-2.0 | No dataset distributed. The dataset declaration does not establish rights to all separately generated response caches. |
| HEBO 0.3.6 | Installed distribution includes MIT license, Huawei copyright | Dependency reference only; no package source/wheels copied. |
| Niagara pinned dependency | Installed metadata declares a BSD license classifier; no complete license text found in its installed distribution | Dependency reference only; precise BSD variant/terms need confirmation before redistribution. |
| Paper | Link and citation only | No PDF, figures, full tables or paper text copied. |
| Independent code and aggregate analysis | Prepared from this reproduction work | MIT selected by Rudra Limbachiya; only inventoried independent code is covered. |

GitHub explains that public availability alone does not replace an explicit
[software license](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository).
This review identifies available evidence and exclusions; it is not legal clearance.
The pinned Niagara GitHub tree and pyproject were retrieved on 2026-12-08. No license file or exact BSD terms were found; README license search was empty. See [third-party notices](../THIRD_PARTY_NOTICES.md) and provenance evidence.

No third-party caches, fitted pickles, individual confidence/label arrays, model
weights or dependency binaries are included. Only independently produced aggregate
results, candidate histories, row-index selections and redacted logs are shared.
Owner review of derived artifacts remains appropriate; their redistribution is not granted by the independent-code MIT license. The six-benchmark datasets' separate redistribution terms have not been
exhaustively audited because none of those datasets is redistributed.
