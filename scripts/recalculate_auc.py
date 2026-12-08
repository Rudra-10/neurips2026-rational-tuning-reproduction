"""Recalculate aggregate saved-curve AUC; no dataset or optimizer required."""
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT/'reproduction'))
from auc import paired_auc

record = json.loads((PROJECT/'evidence/pilot/record.json').read_text(encoding='utf-8'))
bounds, metrics = paired_auc(record['points'])
print(json.dumps({'scope': 'reconstructed single-cascade pilot; Table 8 remains inconclusive',
                  'cost_interval': bounds, 'methods': metrics}, indent=2))
