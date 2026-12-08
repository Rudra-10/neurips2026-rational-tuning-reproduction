"""Local release checks; no network, package installation or optimization."""
import ast
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import unquote

PROJECT = Path(__file__).resolve().parents[1]
findings = []
patterns = {
    'AWS access key': re.compile(r'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b'),
    'Hugging Face token': re.compile(r'\bhf_[A-Za-z0-9]{20,}\b'),
    'API token': re.compile(r'\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b'),
    'GitHub token': re.compile(r'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})\b'),
    'private key': re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
    'credentialed URL': re.compile(r'https?://[^\s/@:]+:[^\s/@]+@'),
    'personal filesystem path': re.compile(r'(?i)(?:[A-Z]:[\\/]+Users[\\/]+[A-Za-z0-9_.-]+|/c/Users/[A-Za-z0-9_.-]+)'),
}
excluded = {'.git','.venv','outputs','external','private_artifacts','__pycache__'}
files = [p for p in PROJECT.rglob('*') if p.is_file() and not set(p.relative_to(PROJECT).parts)&excluded]
for path in files:
    if path.suffix.lower() in ('.pkl','.pickle','.npz','.npy','.pt','.pth','.ckpt','.whl','.parquet'):
        findings.append({'file':str(path.relative_to(PROJECT)),'problem':'excluded binary/data artifact'})
        continue
    text=path.read_text(encoding='utf-8')
    for name,regex in patterns.items():
        if regex.search(text):
            findings.append({'file':str(path.relative_to(PROJECT)),'problem':name})
    if path.suffix=='.py':
        ast.parse(text,filename=str(path))
    if path.suffix=='.md':
        for target in re.findall(r'\]\(([^)]+)\)',text):
            target=target.strip('<>').split('#')[0]
            if not target or re.match(r'^[A-Za-z]+:',target):
                continue
            if not (path.parent/unquote(target)).is_file():
                findings.append({'file':str(path.relative_to(PROJECT)),'problem':'broken Markdown link','target':target})
required=['reproduction/run.py','reproduction/offline_pilot.py','scripts/recalculate_auc.py','scripts/check_upstream.py',
          'scripts/hebo_sensitivity.py','scripts/upper_bound.py','requirements.lock.txt','evidence/pilot/record.json','evidence/pilot/subset.json']
for name in required:
    if not (PROJECT/name).is_file():findings.append({'file':name,'problem':'missing documented entry point/input'})
readme=(PROJECT/'README.md').read_text(encoding='utf-8')
if re.search(r'(?i)Table 8\s+(?:is|was|has been)\s+(?:verified|falsified)',readme):
    findings.append({'file':'README.md','problem':'unsupported definitive Table 8 claim'})
print(json.dumps({'files_scanned':len(files),'findings':findings,'limitations':'Pattern-based scan is not a guarantee against every possible secret. External URLs are references, not fetched. Licensing gates are separate.'},indent=2))
if findings:raise SystemExit(1)
