"""Optional NEW five-batch training-only HEBO experiment, not evidence replay."""
import argparse
import inspect
import json
import socket
import sys
from pathlib import Path

def deny(*a,**k):raise RuntimeError('Networking disabled')
socket.socket.connect=deny;socket.socket.connect_ex=deny;socket.create_connection=deny
PROJECT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PROJECT/'reproduction'))
from cache import ROOT
from run import seed_all

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot-output',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    if args.output.exists():p.error('Output directory must be new')
    import numpy as np
    from hebo.design_space.design_space import DesignSpace
    from hebo.optimizers.hebo import HEBO
    record=json.loads((args.pilot_output/'medmcqa_cascade_0_1.json').read_text(encoding='utf-8'))
    if record['benchmark']!='medmcqa' or record['cascade']!=[0,1]:raise ValueError('Wrong pilot')
    baseline=record['bo_log'][record['cost_sensitivities'].index(1e-10)]
    with np.load(args.pilot_output/'medmcqa_calibrated_arrays.npz') as arrays:
        train={'calib_conf':arrays['train'].copy(),'corr':arrays['training_labels'].copy()}
        if arrays['subset_indices'].tolist()!=record['subset_indices']:raise ValueError('Subset mismatch')
    sys.path.insert(0,str(ROOT/'experiments'))
    import optimize_cascade as author
    # Restore scalar types, not just bound values: HEBO infers tensor precision.
    low,high=map(np.float64,baseline['search_bounds'][0])
    seed_all(baseline['seed'])
    space=DesignSpace().parse([{'name':'t0','type':'num','lb':low,'ub':high}])
    kwargs={'model_name':'gp','rand_sample':baseline['initial_random_observation_target']}
    if 'scramble_seed' in inspect.signature(HEBO).parameters:kwargs['scramble_seed']=baseline['seed']%2**31
    opt=HEBO(space,**kwargs)
    if 'scramble_seed' not in kwargs:
        import torch
        opt.sobol=torch.quasirandom.SobolEngine(1,scramble=True,seed=baseline['seed']%2**31)
    if opt.model_config!=baseline['model_config']:raise ValueError('HEBO defaults changed')
    args.output.mkdir(parents=True)
    history=[];best=float('inf')
    for batch in range(1,6):
        candidates=opt.suggest(n_suggestions=4)
        if len(candidates)!=4:raise ValueError('Expected four suggestions')
        losses=[];metrics=[];prior=best
        for t in candidates[['t0']].to_numpy(dtype=float):
            score=author.score_cascade(t,[0,1],np.array(record['train_costs']),train)
            loss=1-score['expected_correctness_test']+1e-10*score['expected_cost_test']
            if not np.isfinite(loss):raise ValueError('Nonfinite loss')
            losses.append(float(loss));best=min(best,float(loss))
            metrics.append({'correctness':float(score['expected_correctness_test']),'cost':float(score['expected_cost_test'])})
        opt.observe(candidates,np.array(losses).reshape(-1,1))
        row={'batch':batch,'thresholds':candidates[['t0']].to_numpy().tolist(),'losses':losses,'incumbent':best,'training_replay_metrics':metrics}
        history.append(row)
        (args.output/'history.json').write_text(json.dumps(history,indent=2))
        if batch<=2 and row!=baseline['history'][batch-1]:raise ValueError('Prefix mismatch; stop before extending search')
        print(f'Batch {batch}: loss={best}; baseline_would_stop={batch>=2 and abs(prior-best)<1e-5}',flush=True)
    result={'scope':'new single-lambda training-only sensitivity','lambda':1e-10,'evaluations':20,
            'original_two_batch_incumbent':baseline['history'][-1]['incumbent'],'five_batch_incumbent':best,
            'first_two_batches_exact':history[:2]==baseline['history'],'termination':'fixed_five_batch_budget','test_auc_computed':False}
    (args.output/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
