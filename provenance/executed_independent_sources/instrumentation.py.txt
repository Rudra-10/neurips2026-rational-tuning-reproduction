"""Observation-only hooks for future authorized runs; no optimizer is imported."""
import hashlib
import json
import math
import pickle
import time
import warnings
from contextlib import contextmanager
from pathlib import Path


def plain(value):
    if hasattr(value, 'tolist'):
        return plain(value.tolist())
    if isinstance(value, dict):
        return {str(k): plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(v) for v in value]
    if isinstance(value, float) and not math.isfinite(value):
        return {'nonfinite': str(value)}
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return {'type': f'{type(value).__module__}.{type(value).__name__}'}


def save_json(path, value):
    Path(path).write_text(json.dumps(plain(value), indent=2, allow_nan=False))


def checkpoint(path, value):
    """Own trusted fitted objects only; never load pickles from unknown sources."""
    path = Path(path)
    with path.open('xb') as stream:
        pickle.dump(value, stream, protocol=5)
    return {'path': path.name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
            'bytes': path.stat().st_size}


def metadata(value, depth=0):
    if hasattr(value, 'shape'):
        return {'type': type(value).__name__, 'shape': list(value.shape), 'dtype': str(value.dtype)}
    if isinstance(value, dict):
        return {str(k): metadata(v, depth+1) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [metadata(v, depth+1) for v in value]
    if hasattr(value, 'dist') and hasattr(value, 'args'):
        return {'type': type(value).__name__, 'distribution': getattr(value.dist, 'name', None),
                'args': plain(value.args), 'kwargs': plain(value.kwds)}
    if value is None or isinstance(value, (str, int, float, bool)):
        return plain(value)
    return {'type': f'{type(value).__module__}.{type(value).__name__}',
            'parameters': {key: metadata(getattr(value, key), depth+1) for key in
                           ('theta', 'copula', 'marginals') if hasattr(value, key)}}


@contextmanager
def record_warnings(path):
    """Forward warnings normally while writing an additional durable copy."""
    previous = warnings.showwarning
    with Path(path).open('x', encoding='utf-8') as stream:
        def show(message, category, filename, lineno, file=None, line=None):
            stream.write(json.dumps({'category': category.__name__, 'message': str(message),
                                     'filename': filename, 'lineno': lineno})+'\n')
            stream.flush()
            previous(message, category, filename, lineno, file, line)
        warnings.showwarning = show
        try:
            yield
        finally:
            warnings.showwarning = previous


class RTTrace:
    """Temporarily wrap only author's module-local minimize binding.

    No extra objective calls; no changed tolerances, initial values or bounds.
    Callback records accepted iterate locations without reevaluating the loss.
    Single-threaded use only. Original binding is restored on every exit path.
    """
    def __init__(self, author, path):
        self.author, self.path, self.results = author, Path(path), []

    def emit(self, kind, **fields):
        self.stream.write(json.dumps(plain({'event': kind, **fields}), allow_nan=False)+'\n')
        self.stream.flush()

    def __enter__(self):
        self.original = self.author.minimize
        self.stream = self.path.open('x', encoding='utf-8')
        self.author.minimize = self.minimize
        return self

    def __exit__(self, *exc):
        self.author.minimize = self.original
        self.stream.close()

    def minimize(self, fun, x0, *args, **kwargs):
        solve = len(self.results)
        self.results.append({'pending': True})
        start = time.perf_counter()
        self.emit('start', solve=solve, x0=x0, method=kwargs.get('method'),
                  bounds=kwargs.get('bounds'), options=kwargs.get('options', {}))
        count = 0

        def objective(x, *fargs):
            nonlocal count
            result = fun(x, *fargs)
            count += 1
            self.emit('evaluation', solve=solve, evaluation=count, x=x, objective=result)
            return result

        original_callback = kwargs.get('callback')
        def callback(xk):
            self.emit('accepted_iterate', solve=solve, x=xk)
            if original_callback is not None:
                return original_callback(xk)
        kwargs = dict(kwargs, callback=callback)
        try:
            result = self.original(objective, x0, *args, **kwargs)
        except BaseException as error:
            self.results[solve] = {'exception': repr(error)}
            self.emit('exception', solve=solve, error=repr(error))
            raise
        summary = {key: getattr(result, key, None) for key in
                   ('success', 'status', 'message', 'x', 'fun', 'jac', 'nit', 'nfev', 'njev')}
        summary.update({'observed_objective_calls': count, 'wall_seconds': time.perf_counter()-start})
        self.results[solve] = plain(summary)
        self.emit('termination', solve=solve, **summary)
        return result


def recover_bo(log, tolerance=1e-5):
    history = log['history']
    incumbent, rows = float('inf'), []
    for i, batch in enumerate(history):
        if len(batch['losses']) != 4 or len(batch['thresholds']) != 4:
            raise ValueError('Expected four HEBO evaluations per batch')
        previous = incumbent
        incumbent = min(incumbent, *batch['losses'])
        if incumbent != batch['incumbent']:
            raise ValueError('Saved incumbent does not match cumulative minimum')
        rows.append({'batch': i+1, 'batch_best': min(batch['losses']),
                     'batch_mean': sum(batch['losses'])/4, 'incumbent': incumbent,
                     'incumbent_change': None if i == 0 else abs(incumbent-previous)})
    eligible = [i for i, row in enumerate(rows) if i and row['incumbent_change'] < tolerance]
    return {'batches': len(rows), 'evaluations': 4*len(rows), 'batch_statistics': rows,
            'first_eligible_stop_is_final': bool(eligible and eligible[0] == len(rows)-1),
            'final_batch_best_change': None if len(rows) < 2 else abs(rows[-1]['batch_best']-rows[-2]['batch_best']),
            'final_batch_mean_change': None if len(rows) < 2 else abs(rows[-1]['batch_mean']-rows[-2]['batch_mean'])}
