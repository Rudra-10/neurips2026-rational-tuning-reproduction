"""One optional training-only score from a private local pilot output."""
import argparse
import ast
import json
import socket
import sys
from pathlib import Path

def deny(*a,**k):raise RuntimeError('Networking disabled')
socket.socket.connect=deny;socket.socket.connect_ex=deny;socket.create_connection=deny
PROJECT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PROJECT/'reproduction'))
from cache import ROOT

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot-output',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    if args.output.exists():p.error('Output already exists')
    import numpy as np
    record=json.loads((args.pilot_output/'medmcqa_cascade_0_1.json').read_text(encoding='utf-8'))
    if record['benchmark']!='medmcqa' or record['cascade']!=[0,1]:raise ValueError('Wrong pilot')
    log=record['bo_log'][record['cost_sensitivities'].index(1e-10)]
    with np.load(args.pilot_output/'medmcqa_calibrated_arrays.npz') as arrays:
        train={'calib_conf':arrays['train'].copy(),'corr':arrays['training_labels'].copy()}
        if arrays['subset_indices'].tolist()!=record['subset_indices']:raise ValueError('Subset mismatch')
    source=ROOT/'experiments/optimize_cascade.py'
    nodes=[n for n in ast.parse(source.read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef) and n.name in ('score_cascade','route_and_score_query')]
    if len(nodes)!=2:raise ValueError('Scorer definitions not found')
    scope={'np':np};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(source),'exec'),scope)
    t=log['search_bounds'][0][1]
    score=scope['score_cascade'](np.array([t]),[0,1],np.array(record['train_costs']),train)
    result={'scope':'training-only upper-bound diagnostic','threshold':t,'training_correctness':float(score['expected_correctness_test']),
            'training_cost':float(score['expected_cost_test']), 'lambda':1e-10,
            'loss':float(1-score['expected_correctness_test']+1e-10*score['expected_cost_test'])}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
