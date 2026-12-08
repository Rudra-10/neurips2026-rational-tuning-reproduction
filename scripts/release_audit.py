"""Independent release audit: metadata, source inventory and read-only checks; no optimizers."""
import ast, fnmatch, hashlib, json, os, re, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,t): (ROOT/p).write_text(t,encoding='utf-8')
def dump(p,x): write(p,json.dumps(x,indent=2)+'\n')
old=json.loads((ROOT/'PUBLICATION_MANIFEST.json').read_text(encoding='utf-8'))
backup=ROOT/'provenance/publication-manifest-before-license.json'
if not backup.exists(): backup.write_bytes((ROOT/'PUBLICATION_MANIFEST.json').read_bytes())
old=json.loads(backup.read_text(encoding='utf-8'))
evidence={p.relative_to(ROOT).as_posix():sha(p) for p in (ROOT/'evidence').rglob('*') if p.is_file()}
license_text='''MIT License

Copyright (c) 2026 Rudra Limbachiya

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
'''
write('LICENSE',license_text)
write('LICENSE_SCOPE.md','''# MIT scope

Copyright (c) 2026 Rudra Limbachiya. The standard [MIT license](LICENSE) covers only the independently authored Python implementations and tests inventoried in [the provenance audit](provenance/SOURCE_AUDIT.md), including the archived independent `.py.txt` sources. It does not grant rights to third-party code, dependencies, externally loaded author functions, the paper, datasets, model responses or experimental evidence. No blanket relicensing of this distribution is intended.

Independent expression can implement a published method: protocol adaptations and API adapters are identified separately in the inventory. Citation and external package requirements remain applicable. No third-party implementation was identified as vendored in these sources. This is a provenance review based on available development records and source inspection, not a legal similarity guarantee.
''')
write('THIRD_PARTY_NOTICES.md','''# Attribution and third-party notices

The paper and pinned author source are credited in [ATTRIBUTION.md](ATTRIBUTION.md). Author code is obtained separately and is not covered by this project's MIT grant. `scripts/upper_bound.py` loads two author functions at runtime from that separate checkout; their ownership and terms remain upstream's.

HEBO 0.3.6 is an external dependency. Its inspected installed distribution supplies an MIT license with Copyright (c) 2019 Huawei Technologies Co., Ltd. No HEBO implementation or binary is redistributed here. Preserve its complete license if subsequently vendoring it.

Niagara 0.1.0 is an external VCS dependency pinned to `8f7299a5aa9e4af44feaf780356b24c304011abc` at https://github.com/mzelling/niagara. Environment records and direct-URL metadata agree. Its pinned pyproject declares the classifier `License :: OSI Approved :: BSD License`, but does not identify a BSD variant or provide license terms. The complete pinned tree contains no LICENSE, COPYING or NOTICE file; the README has no license statement. Do not infer BSD-2-Clause or BSD-3-Clause permissions. No Niagara implementation is bundled. Exact permission/notice terms require upstream clarification before redistributing it.

Other external packages retain their respective licenses; the lock file is a dependency reference, not a license grant. No mandatory third-party source notice was identified as missing for the independent-only source inventory. Dataset and response-cache redistribution permission has not been established; these inputs are excluded. Aggregate evidence is outside the code license scope.
''')
write('LICENSE_SELECTION_REQUIRED.txt','Historical release gate resolved on 2026-12-08: Rudra Limbachiya selected MIT for independently authored code, copyright year 2026. See LICENSE, LICENSE_SCOPE.md and THIRD_PARTY_NOTICES.md. Third-party permission uncertainties remain separate.\n')
p=ROOT/'README.md'; s=p.read_text(encoding='utf-8'); s=s.replace('**The owner must select the independent code\'s license before an open-source\nrelease.** See [license-selection gate](LICENSE_SELECTION_REQUIRED.txt).','Independent source and tests are licensed under [MIT](LICENSE), copyright 2026 Rudra Limbachiya; see [scope](LICENSE_SCOPE.md), [source provenance](provenance/SOURCE_AUDIT.md) and [third-party notices](THIRD_PARTY_NOTICES.md). Niagara\'s exact BSD terms remain unresolved; dependency code is excluded. See [command validation](docs/COMMAND_VALIDATION.md) for commands not fully tested and the [publication dry run](docs/release-audit/WOULD_TRACK.txt).'); p.write_text(s,encoding='utf-8')
p=ROOT/'docs/LICENSING.md';s=p.read_text(encoding='utf-8');s=s.replace('Review date: 2026-12-07. **Publication draft; owner license selection remains open.**','Review date: 2026-12-08. Independent code: MIT, Copyright (c) 2026 Rudra Limbachiya; see [scope](../LICENSE_SCOPE.md).');s=s.replace('Owner must select a license; no license is assigned on their behalf. Review attribution before release.','MIT selected by Rudra Limbachiya; only inventoried independent code is covered.');s=s.replace('The checked GitHub license API/raw Niagara license URL could not be retrieved;\nthe upstream-license finding rests on the pinned local tree and installed metadata.','The pinned Niagara GitHub tree and pyproject were retrieved on 2026-12-08. No license file or exact BSD terms were found; README license search was empty. See [third-party notices](../THIRD_PARTY_NOTICES.md) and provenance evidence.');s=s.replace('Owner review of those derived artifacts and the independent code license is still\nrequired.','Owner review of derived artifacts remains appropriate; their redistribution is not granted by the independent-code MIT license.');p.write_text(s,encoding='utf-8')
p=ROOT/'docs/PUBLICATION_REVIEW.md';s=p.read_text(encoding='utf-8').replace("Choose the independent contributions' license before presenting this as open-source.",'Independent code is now MIT licensed by Rudra Limbachiya (2026); see [scope](../LICENSE_SCOPE.md).');p.write_text(s,encoding='utf-8')
notes={
'run.py':'Independent implementation of reconstructed paper/notebook protocol; methodological adaptation, external RT/Niagara/HEBO APIs. No upstream optimizer implementation embedded.',
'upper_bound.py':'Independent adapter; AST-loads two upstream author functions at runtime, which remain external and outside MIT.',
'hebo_sensitivity.py':'Independent driver adapting the reconstructed HEBO protocol; no HEBO internals vendored.',
'instrumentation.py':'Independent non-invasive wrapper around module-local minimize; no SciPy optimizer implementation copied.',
'auc.py':'Independent exact linear-segment integral of the authors\' metric convention; mathematical/methodological reuse.',
'cache.py':'Independent cache/schema interoperability, restricted loading and balanced selection.',
'release_audit.py':'Independent publication audit utility, added 2026-12-08.'}
rows=[]
for p in sorted(ROOT.rglob('*.py')):
    rel=p.relative_to(ROOT).as_posix();ast.parse(p.read_text(encoding='utf-8'))
    rows.append({'file':rel,'origin':'independently authored','details':notes.get(p.name,'Independent test/validation or orchestration code; external API/schema use only.'),'sha256':sha(p),'matches_previous_manifest':sha(p)==old.get('file_sha256',{}).get(rel) if rel in old.get('file_sha256',{}) else None})
for p in sorted((ROOT/'provenance/executed_independent_sources').glob('*.py.txt')):
    ast.parse(p.read_text(encoding='utf-8'))
    rows.append({'file':p.relative_to(ROOT).as_posix(),'origin':'independently authored historical source','details':'Archived reconstruction implementation; protocol/API adaptation where applicable. Preserved unchanged, not a current entry point.','sha256':sha(p),'matches_previous_manifest':sha(p)==old.get('file_sha256',{}).get(p.relative_to(ROOT).as_posix())})
dump('provenance/SOURCE_AUDIT.json',rows)
write('provenance/SOURCE_AUDIT.md','# Python provenance audit\n\nReviewed 2026-12-08. Inventory includes every current Python source/test and every archived `.py.txt` source. Independent expression was checked against assembly records, historical manifests and inspected source; this does not establish originality of published algorithms or a comprehensive legal similarity guarantee. No upstream/third-party implementation is bundled. Methodological adapters are explicitly identified.\n\n| File | Classification / qualifications |\n|---|---|\n'+''.join('| `'+r['file']+'` | '+r['origin']+'; '+r['details']+' |\n' for r in rows)+'\nHashes and prior-manifest comparisons are in SOURCE_AUDIT.json. Archived public-copy SHA values are authoritative; generic redaction labels can say sanitized even when source and public hashes happen to match. Evidence and archived sources were not edited.\n')
write('docs/COMMAND_VALIDATION.md','''# Command validation, 2026-12-08

The existing Python 3.11.9 environment is used only to run unit tests, CLI help, static validation and saved aggregate AUC replay. No installer or optimization is executed. Current outputs are in `release-audit/`.

| README command | Validation scope |
|---|---|
| unittest discovery | Executed against publication source; optional raw-cache test skips without external inputs. |
| recalculate_auc.py | Executed on saved aggregate curves; no threshold search/test tuning. |
| validate_publication.py | Executed: syntax, local Markdown links, referenced entry points and pattern scan. |
| venv creation / pip install lock | Not executed in a fresh publication environment; existing recorded Python 3.11.9 environment used. Installation and fresh resolution remain untested. |
| clone / checkout / environment-variable assignment / check_upstream.py | Current portable workflow not executed end to end. Historical external checks are retained separately. |
| offline_pilot.py | Source reviewed; portable invocation not run; historical pilot is not proof that this packaging command runs end to end. |
| hebo_sensitivity.py / upper_bound.py | CLI help only executed; actual portable commands not run. |
| POSIX / Git Bash equivalents | Not executed or claimed compatible end to end. |

All referenced local entry points exist. Help success proves argument parsing only. No scientific acceptance or Table 8 verification follows from release checks.
''')
out=ROOT/'docs/release-audit';out.mkdir(exist_ok=True)
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env.pop('RATIONAL_TUNING_UPSTREAM',None)
checks={}
for name,args in {'tests':['-m','unittest','discover','-s','reproduction','-p','test_*.py','-v'],'auc':['scripts/recalculate_auc.py'],'runner-help':['reproduction/run.py','--help'],'sensitivity-help':['scripts/hebo_sensitivity.py','--help'],'upper-bound-help':['scripts/upper_bound.py','--help']}.items():
    r=subprocess.run([sys.executable,*args],cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
    text=r.stdout.replace(str(ROOT),'<PUBLICATION_ROOT>');text=re.sub(r'(?i)[A-Z]:[\\/]+Users[\\/]+[^\\/\r\n"\']+','<USER_HOME>',text)
    write('docs/release-audit/'+name+'.log',text); checks[name]={'command':['python',*args],'exit_code':r.returncode}
    if r.returncode: raise RuntimeError(name+' failed; stopped')
dump('docs/release-audit/checks.json',{'python':sys.version.split()[0],'checks':checks})
assert evidence=={p.relative_to(ROOT).as_posix():sha(p) for p in (ROOT/'evidence').rglob('*') if p.is_file()},'Evidence changed'
write('docs/release-audit/EVIDENCE_INTEGRITY.txt','All evidence files retain their pre-audit SHA-256 values. No scientific records, archived sources or original author files were modified.\n')
for n in ['WOULD_TRACK.txt','WOULD_IGNORE.txt','scan.json']:
    if not (out/n).exists(): write('docs/release-audit/'+n,'')
patterns=[s.strip() for s in (ROOT/'.gitignore').read_text().splitlines() if s.strip() and not s.startswith('#')]
tracked=[];ignored=[]
for p in sorted(ROOT.rglob('*')):
    if p.is_symlink(): raise RuntimeError('Symlink requires review')
    if not p.is_file():continue
    rel=p.relative_to(ROOT).as_posix();parts=p.relative_to(ROOT).parts
    ignore='.git' in parts or any(any(fnmatch.fnmatchcase(part,pat.rstrip('/')) for part in (parts[:-1] if pat.endswith('/') else parts)) for pat in patterns)
    (ignored if ignore else tracked).append(rel)
write('docs/release-audit/WOULD_TRACK.txt','\n'.join(tracked)+'\n')
write('docs/release-audit/WOULD_IGNORE.txt','\n'.join(ignored)+'\n')
r=subprocess.run([sys.executable,'scripts/validate_publication.py'],cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8')
write('docs/release-audit/scan.json',r.stdout)
if r.returncode: raise RuntimeError('Static scan failed: '+r.stdout)
dump('PUBLICATION_MANIFEST.json',{'status':'local_dry_run_not_published','scientific_status':'complete_Table_8_claim_inconclusive','license':'MIT only for independently authored code; see LICENSE_SCOPE.md','release_cautions':['Exact Niagara BSD terms unresolved; dependency implementation excluded','Upstream implementation/caches permission not established; excluded','Fresh install and portable optimization commands not fully tested','Pattern scan is not a guarantee against every possible secret'],'tracking_preview':'docs/release-audit/WOULD_TRACK.txt; simulated repository .gitignore only, no git index or global excludes examined','file_sha256':{s:sha(ROOT/s) for s in tracked if s!='PUBLICATION_MANIFEST.json'}})
print(json.dumps({'current_python_files':sum(r['file'].endswith('.py') for r in rows),'archived_sources':sum(r['file'].endswith('.py.txt') for r in rows),'eligible_files':len(tracked),'ignored_files':len(ignored),'checks':checks,'evidence_unchanged':True,'scan':json.loads(r.stdout)},indent=2))
