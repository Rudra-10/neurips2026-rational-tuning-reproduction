"""Run local tests/help/evidence checks only; no optimizer or installer."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

PROJECT=Path(__file__).resolve().parents[1]
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
env.pop('RATIONAL_TUNING_UPSTREAM',None)
commands={
    'publication-tests.log':['-m','unittest','discover','-s','reproduction','-p','test_*.py','-v'],
    'evidence-replay.log':['scripts/recalculate_auc.py'],
    'runner-help.txt':['reproduction/run.py','--help'],
    'sensitivity-help.txt':['scripts/hebo_sensitivity.py','--help'],
    'upper-bound-help.txt':['scripts/upper_bound.py','--help'],
}
report={'python':sys.version.split()[0], 'scope':'unit tests, CLI help and saved aggregate replay only; no optimization or installation', 'checks':{}}
for name,args in commands.items():
    completed=subprocess.run([sys.executable,*args],cwd=PROJECT,env=env,text=True,encoding='utf-8',errors='replace',stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    text=completed.stdout.replace(str(PROJECT),'<PUBLICATION_ROOT>')
    text=re.sub(r'(?i)[A-Z]:[\\/]+Users[\\/]+[^\\/\r\n"\']+', '<USER_HOME>',text)
    (PROJECT/'docs'/name).write_text(text,encoding='utf-8')
    report['checks'][name]={'returncode':completed.returncode,'command':['python',*args]}
    if completed.returncode:
        (PROJECT/'docs/publication-checks.json').write_text(json.dumps(report,indent=2))
        print(text);raise SystemExit(completed.returncode)
tests=(PROJECT/'docs/publication-tests.log').read_text(encoding='utf-8')
report['test_total']=int(re.search(r'Ran (\d+) tests',tests).group(1))
report['test_skipped']=int(re.search(r'OK \(skipped=(\d+)\)',tests).group(1)) if 'OK (skipped=' in tests else 0
report['test_passed']=report['test_total']-report['test_skipped']
(PROJECT/'docs/publication-checks.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
scan=subprocess.run([sys.executable,'scripts/validate_publication.py'],cwd=PROJECT,env=env,text=True,encoding='utf-8',stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
(PROJECT/'docs/publication-scan.log').write_text(scan.stdout,encoding='utf-8')
print(json.dumps(report,indent=2));print(scan.stdout)
raise SystemExit(scan.returncode)
