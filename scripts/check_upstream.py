"""Read-only verification of a separately obtained original checkout/cache."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT/'reproduction'))
from cache import ROOT

PIN = '0d9c8610de48960420ec2352855555a8c1e2c52f'
if not (ROOT/'experiments/optimize_cascade.py').is_file():
    raise SystemExit('Set RATIONAL_TUNING_UPSTREAM to a trusted separately obtained upstream checkout; none is bundled.')
head = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
if head != PIN:
    raise SystemExit('Upstream HEAD differs from the audited pin')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
expected = '3eb995bf27941058d7ab4fbed8f679c9686ead86f9560a21979cab9943481f44'
if sha(ROOT/'experiments/optimize_cascade.py') != expected:
    raise SystemExit('Author optimizer source differs from the audited file')
audit = json.loads((PROJECT/'evidence/pilot/cache_audit.json').read_text(encoding='utf-8'))
for split in ('train','test'):
    base = ROOT/'benchmarks/data/medmcqa'
    for path, digest in ((base/'chain_results'/f'medmcqa_full_llama_chain_results_{split}.pkl',audit[split]['sha256']),
                         (base/f'medmcqa_{split}.pkl',audit[split]['source_sha256'])):
        if not path.is_file() or sha(path) != digest:
            raise SystemExit(f'Missing or different upstream input: {path.name}')
print('PASS: upstream pin, optimizer source and four MedMCQA input hashes match. No source was executed.')
