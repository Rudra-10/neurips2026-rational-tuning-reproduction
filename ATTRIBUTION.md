# Attribution

This is an independent reproduction study, not an official release or endorsement
by the paper authors. The original research is:

Michael J. Zellinger and Matt Thomson, **Rational Tuning of LLM Cascades via
Probabilistic Modeling**, arXiv:2501.09345v4 (2025).
[Paper v4](https://arxiv.org/abs/2501.09345v4).

Original repository: [mzelling/rational-llm-cascades](https://github.com/mzelling/rational-llm-cascades).
Audited source commit: `0d9c8610de48960420ec2352855555a8c1e2c52f`.
Original optimizer source SHA-256: `3eb995bf27941058d7ab4fbed8f679c9686ead86f9560a21979cab9943481f44`.
Original code is obtained separately; none is vendored in this bundle.

The independent runner reuses that implementation at runtime. Calibration uses
[Niagara](https://github.com/mzelling/niagara), pinned to
`8f7299a5aa9e4af44feaf780356b24c304011abc`. Bayesian optimization uses
[HEBO](https://github.com/huawei-noah/HEBO), version 0.3.6.
Dataset provenance: [MedMCQA](https://huggingface.co/datasets/openlifescienceai/medmcqa).
No dataset, model weights, generated responses or third-party package code is bundled.

```bibtex
@article{zellinger2025rational,
  title={Rational Tuning of LLM Cascades via Probabilistic Modeling},
  author={Zellinger, Michael J and Thomson, Matt},
  journal={arXiv preprint arXiv:2501.09345},
  year={2025}
}
```
