"""Offline reconstruction. Default command only audits and selects cached rows."""
import argparse
import hashlib
import importlib.metadata
import itertools
import json
import os
import platform
import random
import subprocess
import sys
import time
import warnings
from pathlib import Path

from cache import BENCHMARKS, MODELS, ROOT, PROJECT_ROOT, audit, digest, labels, select

PIN = '0d9c8610de48960420ec2352855555a8c1e2c52f'
CASCADES = [list(c) for k in range(2, 6) for c in itertools.combinations(range(5), k)]


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False), encoding='utf-8')


def seed_all(seed):
    import numpy as np
    import torch
    random.seed(seed)
    np.random.seed(seed % 2**32)
    torch.manual_seed(seed % 2**63)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)


def calibrate(name, data, indices, active=None, artifact_dir=None):
    import numpy as np
    from niagara import LogisticRegressionCalibrator, OneSidedAsymptoticLog, TwoSidedAsymptoticLog
    out = {'train': [], 'test': []}
    calibrators = {}
    y = np.array(labels(data['train']), dtype=float).T[indices]
    for j, m in enumerate(MODELS):
        if active is not None and j not in active:
            continue
        transform = OneSidedAsymptoticLog() if name in ('mmlu', 'medmcqa') else TwoSidedAsymptoticLog()
        x = transform.transform_confidence_signal(np.array(data['train']['raw_confidences'][m])[indices])
        c = LogisticRegressionCalibrator()
        c.calibrate({'correctness': y[:, j], 'transformed_confidence': x})
        calibrators[m] = c
        if hasattr(c, 'logreg') and not c.logreg.mle_retvals.get('converged', False):
            raise ValueError('Calibration failed to converge; no automatic fallback')
        out['train'].append(c.calibrate_confidence_signal(x))
        out['test'].append(c.calibrate_confidence_signal(transform.transform_confidence_signal(data['test']['raw_confidences'][m])))
    result = {k: np.array(v).T for k, v in out.items()}
    if any(not np.isfinite(v).all() for v in result.values()):
        raise ValueError('Nonfinite calibrated confidence')
    if artifact_dir is not None:
        from instrumentation import checkpoint, save_json
        artifact = checkpoint(artifact_dir/f'{name}_calibrators.pkl', calibrators)
        save_json(artifact_dir/f'{name}_calibration.json', {'indices': indices, 'active': active,
                  'calibrators': artifact, 'training_only_fit': True})
    return result, y


def infill(points, train, indices):
    import numpy as np
    points = [np.array(p, dtype=float) for p in points]
    values = train[:, indices[:-1]]
    for _ in range(10000):
        for i in range(len(points)-1):
            lo, hi = np.minimum(points[i], points[i+1]), np.maximum(points[i], points[i+1])
            if np.any(np.mean((values > lo) & (values < hi), axis=0) > .1):
                points.insert(i+1, (points[i]+points[i+1])/2)
                break
        else:
            return points
    raise ValueError('Infilling did not terminate')


def bo_one(author, indices, costs, train, sensitivity, bounds, seed, max_batches):
    import inspect
    import numpy as np
    from hebo.design_space.design_space import DesignSpace
    from hebo.optimizers.hebo import HEBO
    seed_all(seed)
    names = [f't{i}' for i in range(len(indices)-1)]
    space = DesignSpace().parse([{'name': n, 'type': 'num', 'lb': a, 'ub': b} for n, (a, b) in zip(names, bounds)])
    kwargs = {'model_name': 'gp', 'rand_sample': max(2, len(names)+1)}
    if 'scramble_seed' in inspect.signature(HEBO).parameters:
        kwargs['scramble_seed'] = seed % 2**31
    opt = HEBO(space, **kwargs)
    # Older HEBO versions do not expose a Sobol seed in their constructor.
    if 'scramble_seed' not in kwargs:
        import torch
        opt.sobol = torch.quasirandom.SobolEngine(len(names), scramble=True, seed=seed % 2**31)
    history, best, best_t = [], float('inf'), None
    for batch in range(max_batches):
        suggestions = opt.suggest(n_suggestions=4)
        if len(suggestions) != 4:
            raise ValueError('HEBO did not return four suggestions')
        losses = []
        replay_metrics = []
        for t in suggestions[names].to_numpy(dtype=float):
            scores = author.score_cascade(t, indices, costs, train)
            loss = 1-scores['expected_correctness_test'] + sensitivity*scores['expected_cost_test']
            if not np.isfinite(loss):
                raise ValueError('Nonfinite BO objective')
            losses.append(loss)
            replay_metrics.append({'correctness': float(scores['expected_correctness_test']),
                                   'cost': float(scores['expected_cost_test'])})
            if loss < best:
                best, best_t = float(loss), t.copy()
        opt.observe(suggestions, np.array(losses).reshape(-1, 1))
        history.append({'batch': batch+1, 'thresholds': suggestions[names].to_numpy().tolist(), 'losses': losses, 'incumbent': best,
                        'training_replay_metrics': replay_metrics})
        diagnostic = {'seed': seed, 'history': history, 'model_config': opt.model_config,
                      'search_bounds': bounds, 'initial_random_observation_target': kwargs['rand_sample'],
                      'batch_size': 4, 'model_name': 'gp', 'tolerance': 1e-5,
                      'stopping_statistic': 'absolute_change_in_incumbent_between_batches',
                      'max_batches': max_batches, 'cost_sensitivity': sensitivity,
                      'objective': '1 - empirical_training_correctness + lambda * training_mean_cost'}
        if len(history) >= 2 and abs(history[-2]['incumbent']-best) < 1e-5:
            return best_t, diagnostic | {'converged': True, 'termination': 'incumbent_change_below_tolerance'}
    return best_t, diagnostic | {'converged': False, 'termination': 'batch_cap'}


def paired_auc(points):
    from auc import paired_auc as integrate_saved_curve
    return integrate_saved_curve(points)


def summarize(records):
    import numpy as np
    from scipy.stats import wilcoxon
    summaries = {}
    for name in sorted({r['benchmark'] for r in records}):
        rows = [r for r in records if r['benchmark'] == name]
        rt = np.array([r['metrics']['rt']['auc'] for r in rows])
        bo = np.array([r['metrics']['bo']['auc'] for r in rows])
        if np.any(bo == 0):
            raise ValueError('Zero BO AUC: percentage change undefined')
        full = len(rows) == 26 and {tuple(r['cascade']) for r in rows} == {tuple(c) for c in CASCADES}
        p = None
        if full:
            p = 1.0 if np.all(bo == rt) else float(wilcoxon(bo, rt, alternative='greater', zero_method='wilcox', correction=False, method='auto').pvalue)
        summaries[name] = {'n_pairs': len(rows), 'complete_26': full, 'rt_auc': float(rt.mean()), 'bo_auc': float(bo.mean()), 'mean_percent_change': float(np.mean(100*(rt-bo)/bo)), 'one_sided_signed_rank_p': p}
    return summaries


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('command', choices=['prepare', 'pilot'])
    p.add_argument('--output', type=Path, required=True, help='New directory; existing directories are refused')
    p.add_argument('--seed', type=int, default=20261205)
    p.add_argument('--max-bo-batches', type=int, default=50)
    p.add_argument('--subset-manifest', type=Path, help='Reuse and verify an existing MedMCQA subset manifest')
    args = p.parse_args()
    if args.max_bo_batches < 2:
        p.error('--max-bo-batches must be at least 2')
    if not (ROOT/'experiments/optimize_cascade.py').is_file():
        raise ValueError('Set RATIONAL_TUNING_UPSTREAM to a separately obtained trusted upstream checkout')
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    if head != PIN:
        raise ValueError('Repository HEAD differs from audited commit')
    # Only new outputs under reproduction/ are allowed.
    output = args.output.resolve()
    if PROJECT_ROOT / 'outputs' not in output.parents:
        raise ValueError('Output must be below this publication project outputs directory')
    output.mkdir(parents=True, exist_ok=False)
    snapshot = output/'source_snapshot'
    snapshot.mkdir()
    source_hashes = {}
    for filename in ('run.py', 'cache.py', 'auc.py', 'instrumentation.py', 'offline_pilot.py', 'requirements.txt', 'constraints-py311.txt'):
        source = Path(__file__).with_name(filename) if filename.endswith('.py') else PROJECT_ROOT/filename
        (snapshot/filename).write_bytes(source.read_bytes())
        source_hashes[filename] = digest(source)
    manifest = {'status': 'preparing', 'reconstruction': True, 'head': head, 'python': sys.version,
                'platform': platform.platform(), 'argv': sys.argv, 'config': vars(args) | {'output': str(output),
                    'subset_manifest': str(args.subset_manifest) if args.subset_manifest is not None else None},
                'author_sha256': digest(ROOT/'experiments'/'optimize_cascade.py'),
                'runner_sha256': digest(Path(__file__)), 'cache_reader_sha256': digest(Path(__file__).with_name('cache.py')),
                'source_snapshot_sha256': source_hashes}
    write(output/'manifest.json', manifest)
    start = time.perf_counter()
    try:
        prepared = {}
        for name in ('medmcqa',):
            data, report = audit(name)
            subset = select(name, data['train'], args.seed)
            if args.subset_manifest is not None:
                if name != 'medmcqa':
                    raise ValueError('Frozen subset manifest is supported only for MedMCQA')
                frozen = json.loads(args.subset_manifest.read_text(encoding='utf-8'))
                if frozen != subset:
                    raise ValueError('Frozen subset differs from deterministic seed selection')
                subset = frozen
                manifest['frozen_subset_sha256'] = digest(args.subset_manifest)
            write(output/f'{name}_audit.json', report)
            write(output/f'{name}_subset.json', subset)
            if args.command != 'prepare' and (args.command == 'full' or name == 'medmcqa'):
                prepared[name] = (data, subset)
        if args.command == 'prepare':
            manifest['status'] = 'prepared_only'
            return
        import numpy as np
        sys.path.insert(0, str(ROOT/'experiments'))
        import optimize_cascade as author
        seed_all(args.seed)
        manifest['packages'] = {d.metadata['Name']: d.version for d in importlib.metadata.distributions()}
        manifest['direct_urls'] = {d.metadata['Name']: d.read_text('direct_url.json') for d in importlib.metadata.distributions() if d.read_text('direct_url.json')}
        records = []
        for name, (data, subset) in prepared.items():
            import inspect
            from instrumentation import RTTrace, checkpoint, metadata, record_warnings, save_json
            from scipy.optimize._lbfgsb_py import _minimize_lbfgsb
            benchmark_seed = int.from_bytes(hashlib.sha256(f'{args.seed}:fit:{name}'.encode()).digest()[:4], 'big')
            seed_all(benchmark_seed)
            with record_warnings(output/f'{name}_calibration_warnings.jsonl'):
                conf, y = calibrate(name, data, subset['indices'], active=[0, 1] if args.command == 'pilot' else None, artifact_dir=output)
            np.savez_compressed(output/f'{name}_calibrated_arrays.npz', train=conf['train'], test=conf['test'],
                                training_labels=y, subset_indices=np.array(subset['indices']))
            train = {'calib_conf': conf['train'], 'corr': y}
            test = {'calib_conf': conf['test'], 'corr': np.array(labels(data['test']), dtype=float).T}
            prices = {m: {'in': v, 'out': v} for m, v in zip(MODELS, [.1, .1, .2, .9, 3.])}
            train_tokens = {'model_tokens': {m: [data['train']['model_tokens'][m][i] for i in subset['indices']] for m in MODELS}}
            costs = author.get_expected_uncumulated_costs(prices, train_tokens)
            test_costs = author.get_expected_uncumulated_costs(prices, data['test'])
            # Fit only models needed by pilot; full run fits all five once per benchmark.
            active = [0, 1] if args.command == 'pilot' else list(range(5))
            with record_warnings(output/f'{name}_fit_warnings.jsonl'):
                prob = author.train_probability_model(conf['train'][:, active])
            model_artifact = checkpoint(output/f'{name}_probability_model.pkl', prob)
            save_json(output/f'{name}_model_metadata.json', {'artifact': model_artifact, 'metadata': metadata(prob),
                      'subset_indices': subset['indices'], 'fit_seed': benchmark_seed,
                      'active_models': active, 'fit_defaults': {key: p.default for key, p in
                       inspect.signature(author.train_probability_model).parameters.items() if p.default is not inspect.Parameter.empty}})
            cascades = [[0, 1]] if args.command == 'pilot' else CASCADES
            for cascade in cascades:
                t0 = time.perf_counter()
                stem = f'{name}_{"_".join(map(str,cascade))}'
                with RTTrace(author, output/f'{stem}_rt_objective.jsonl') as trace, record_warnings(output/f'{stem}_rt_warnings.jsonl'):
                    rt = author.profile_cascade_adaptively(cascade, costs, prob,
                        start_sensitivities=[0, 1e-10, 1e-8, 1e-6], cost_threshold_multiplier=1.25,
                        stop_val=1000, max_iterations=24, sensitivity_increase_factor=2.)
                save_json(output/f'{stem}_rt_diagnostics.json', {'profile': rt, 'optimizer_results': trace.results,
                          'objective': '1 - fitted_expected_correctness + lambda * training_mean_cost',
                          'bounds': [(prob['bounds'][i][0]+.001, prob['bounds'][i][1]-.001) for i in cascade[:-1]],
                          'lbfgsb_defaults': {key: p.default for key, p in inspect.signature(_minimize_lbfgsb).parameters.items()
                                             if p.default is not inspect.Parameter.empty and key not in ('fun', 'args', 'jac', 'callback')},
                          'instrumentation': 'no extra evaluations; callback logs x only; no tolerance changes'})
                if not trace.results or any(not result.get('success', False) for result in trace.results):
                    raise ValueError('RT optimizer did not report success; diagnostics preserved')
                rt_seconds = time.perf_counter()-t0
                if any(not np.isfinite(np.array(t)).all() for t in rt['optimal_thresholds']):
                    raise ValueError('Nonfinite RT thresholds')
                sensitivities = [float(c) for c in rt['cost_sensitivity']]
                bounds = [(prob['bounds'][i][0]+.001, prob['bounds'][i][1]-.001) for i in cascade[:-1]]
                if any(a >= b for a, b in bounds):
                    raise ValueError('Degenerate calibrated-confidence bounds')
                bo_points, bo_log = [], []
                t0 = time.perf_counter()
                with record_warnings(output/f'{stem}_bo_warnings.jsonl'):
                    for k, sensitivity in enumerate(sensitivities):
                        seed = int.from_bytes(hashlib.sha256(f'{args.seed}:{name}:{cascade}:{k}'.encode()).digest()[:4], 'big')
                        t, log = bo_one(author, cascade, costs, train, sensitivity, bounds, seed, args.max_bo_batches)
                        bo_points.append(t)
                        bo_log.append(log)
                        save_json(output/f'{stem}_bo_completed_solves.json', bo_log)
                bo_seconds = time.perf_counter()-t0
                thresholds = {'rt': infill(rt['optimal_thresholds'], conf['train'], cascade), 'bo': infill(bo_points, conf['train'], cascade)}
                points = {}
                for method, ts in thresholds.items():
                    scores = [author.score_cascade(t, cascade, test_costs, test) for t in ts]
                    points[method] = [[float(s['expected_cost_test']), float(s['expected_correctness_test'])] for s in scores]
                record = {'benchmark': name, 'cascade': cascade, 'subset_indices': subset['indices'],
                          'cost_sensitivities': sensitivities, 'train_costs': costs.tolist(), 'test_costs': test_costs.tolist(),
                          'thresholds': {m: [t.tolist() for t in ts] for m, ts in thresholds.items()},
                          'points': points, 'bo_log': bo_log, 'rt_profile_loss': [float(x) for x in rt['loss']],
                          'timing_seconds': {'rt_profile': rt_seconds, 'bo_profile': bo_seconds},
                          'all_bo_converged': all(l['converged'] for l in bo_log)}
                # Preserve expensive diagnostics even if integration or convergence fails.
                record_path = output/f'{name}_cascade_{"_".join(map(str,cascade))}.json'
                write(record_path, record)
                record['auc_bounds'], record['metrics'] = paired_auc(points)
                if not record['all_bo_converged']:
                    raise ValueError('BO budget exhausted; comparison not accepted')
                records.append(record)
                write(record_path, record)
                write(output/'summary.json', summarize(records))
        if args.command == 'full':
            summary = summarize(records)
            if len(summary) != 6 or not all(s['complete_26'] for s in summary.values()):
                raise ValueError('Incomplete full comparison')
            summary['average'] = {key: float(np.mean([s[key] for s in summary.values()]))
                                  for key in ('rt_auc', 'bo_auc', 'mean_percent_change')}
            write(output/'summary.json', summary)
        manifest['status'] = 'pilot_complete' if args.command == 'pilot' else 'reconstruction_complete'
    except Exception as error:
        manifest['status'] = 'failed'
        manifest['error'] = repr(error)
        raise
    finally:
        manifest['wall_seconds'] = time.perf_counter()-start
        manifest['cpu_seconds'] = time.process_time()
        if sys.platform == 'win32':
            import ctypes
            from ctypes import wintypes
            class MemoryCounters(ctypes.Structure):
                _fields_ = [('cb', wintypes.DWORD), ('PageFaultCount', wintypes.DWORD)] + [
                    (name, ctypes.c_size_t) for name in ('PeakWorkingSetSize', 'WorkingSetSize',
                    'QuotaPeakPagedPoolUsage', 'QuotaPagedPoolUsage', 'QuotaPeakNonPagedPoolUsage',
                    'QuotaNonPagedPoolUsage', 'PagefileUsage', 'PeakPagefileUsage')]
            counters = MemoryCounters()
            counters.cb = ctypes.sizeof(counters)
            ctypes.windll.kernel32.GetCurrentProcess.restype = wintypes.HANDLE
            ctypes.windll.psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(MemoryCounters), wintypes.DWORD]
            if ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.windll.kernel32.GetCurrentProcess(), ctypes.byref(counters), counters.cb):
                manifest['peak_working_set_bytes'] = counters.PeakWorkingSetSize
        write(output/'manifest.json', manifest)


if __name__ == '__main__':
    main()
