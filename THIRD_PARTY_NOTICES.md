# Attribution and third-party notices

The paper and pinned author source are credited in [ATTRIBUTION.md](ATTRIBUTION.md). Author code is obtained separately and is not covered by this project's MIT grant. `scripts/upper_bound.py` loads two author functions at runtime from that separate checkout; their ownership and terms remain upstream's.

HEBO 0.3.6 is an external dependency. Its inspected installed distribution supplies an MIT license with Copyright (c) 2019 Huawei Technologies Co., Ltd. No HEBO implementation or binary is redistributed here. Preserve its complete license if subsequently vendoring it.

Niagara 0.1.0 is an external VCS dependency pinned to `8f7299a5aa9e4af44feaf780356b24c304011abc` at https://github.com/mzelling/niagara. Environment records and direct-URL metadata agree. Its pinned pyproject declares the classifier `License :: OSI Approved :: BSD License`, but does not identify a BSD variant or provide license terms. The complete pinned tree contains no LICENSE, COPYING or NOTICE file; the README has no license statement. Do not infer BSD-2-Clause or BSD-3-Clause permissions. No Niagara implementation is bundled. Exact permission/notice terms require upstream clarification before redistributing it.

Other external packages retain their respective licenses; the lock file is a dependency reference, not a license grant. No mandatory third-party source notice was identified as missing for the independent-only source inventory. Dataset and response-cache redistribution permission has not been established; these inputs are excluded. Aggregate evidence is outside the code license scope.
