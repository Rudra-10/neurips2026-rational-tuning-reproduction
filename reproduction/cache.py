"""Read-only cache inspection; no third-party imports or research execution."""
import collections
import os
import hashlib
import math
import pickle
import random
import struct
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ROOT = Path(os.environ.get('RATIONAL_TUNING_UPSTREAM', str(PROJECT_ROOT/'external/rational-llm-cascades'))).expanduser().resolve()
BENCHMARKS = ('mmlu', 'medmcqa', 'triviaqa', 'xsum', 'gsm8k', 'truthfulqa')
MODELS = ('llama3.2-1b', 'llama3.2-3b', 'llama3.1-8b', 'llama3.1-70b', 'llama3.1-405b')
EXPECTED = {'mmlu': (285, 1531), 'truthfulqa': (300, 517)}


class Response:
    """Inert replacement for historical response objects."""


class DType:
    def __init__(self, code, *args):
        self.code, self.endian = code, '<'

    def __setstate__(self, state):
        self.endian = state[1]


def scalar(dtype, data):
    formats = {'f8': 'd', 'f4': 'f', 'i8': 'q', 'i4': 'i', 'u8': 'Q', 'u4': 'I', 'b1': '?'}
    return struct.unpack(('>' if dtype.endian == '>' else '<') + formats[dtype.code], data)[0]


class Reader(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) == ('hcma.chain', 'ChainResponse'):
            return Response
        if (module, name) == ('numpy', 'dtype'):
            return DType
        if module in ('numpy.core.multiarray', 'numpy._core.multiarray') and name == 'scalar':
            return scalar
        raise ValueError(f'Unsupported pickle global: {module}.{name}')


def load(path):
    with path.open('rb') as stream:
        return Reader(stream).load()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def labels(data):
    return [[sum(v.values()) >= 20 if isinstance(v, dict) else v
             for v in data['model_correctness'][m]] for m in MODELS]


def missing(value):
    if value is None or isinstance(value, float) and math.isnan(value):
        return 1
    if isinstance(value, dict):
        return sum(missing(v) for v in value.values())
    if isinstance(value, (tuple, list)):
        return sum(missing(v) for v in value)
    return 0


def audit(name):
    data, report = {}, {}
    for j, split in enumerate(('train', 'test')):
        folder = ROOT / 'benchmarks' / 'data' / name
        path = folder / 'chain_results' / f'{name}_full_llama_chain_results_{split}.pkl'
        d = load(path)
        examples = load(folder / f'{name}_{split}.pkl')
        n = EXPECTED.get(name, (300, 1000))[j]
        if len(examples) != n or len(d['user_prompts']) != n or len(d['system_prompts']) != n:
            raise ValueError(f'{name}/{split}: wrong row count')
        for field in ('model_answers', 'model_costs', 'model_latencies', 'model_tokens',
                      'model_correctness', 'raw_confidences', 'eval_audits'):
            if tuple(d[field]) != MODELS or any(len(v) != n for v in d[field].values()):
                raise ValueError(f'{name}/{split}: incomplete or reordered {field}')
            if missing(d[field]):
                raise ValueError(f'{name}/{split}: missing values in {field}')
        if missing(d['user_prompts']) or missing(d['system_prompts']):
            raise ValueError('Missing prompts')
        key = 'document' if name == 'xsum' else 'question'
        if any(e[key].strip() not in p for e, p in zip(examples, d['user_prompts'])):
            raise ValueError('Source example/prompt alignment mismatch')
        for m in MODELS:
            if any(not isinstance(a, str) or not a.strip() for a in d['model_answers'][m]):
                raise ValueError('Missing answer')
            for v in d['model_correctness'][m]:
                if name == 'xsum':
                    if not isinstance(v, dict) or set(v) != {'coherence', 'consistency', 'fluency', 'relevance'} or any(type(x) is not int or not 1 <= x <= 5 for x in v.values()):
                        raise ValueError('Invalid XSum label')
                elif type(v) is not bool:
                    raise ValueError('Invalid binary label')
            if any(not isinstance(x, (int, float)) or not math.isfinite(x) or x > 0 for x in d['raw_confidences'][m]):
                raise ValueError('Invalid raw log confidence')
            for t in d['model_tokens'][m]:
                if set(t) != {'in', 'out'} or any(not isinstance(x, (int, float)) or not math.isfinite(x) or x < 0 for x in t.values()):
                    raise ValueError('Invalid tokens')
        responses = d['chain_responses']
        repeated = len(responses) == 5*n and all(len({id(x) for x in responses[i:i+5]}) == 1 for i in range(0, 5*n, 5))
        if not repeated:
            raise ValueError('Historical response-reference pattern changed')
        for i in range(n):
            r = responses[5*i]
            if tuple(r.all_model_names) != MODELS:
                raise ValueError('Response model order mismatch')
            for field, attr in (('model_answers', 'all_answers'), ('raw_confidences', 'all_confidences'), ('model_tokens', 'all_tokens')):
                if any(d[field][m][i] != getattr(r, attr)[k] for k, m in enumerate(MODELS)):
                    raise ValueError('Response alignment mismatch')
        counts = collections.Counter(d['user_prompts'])
        report[split] = {'rows': n, 'shape': [n, 5], 'sha256': digest(path),
                         'source_sha256': digest(folder / f'{name}_{split}.pkl'),
                         'response_references': len(responses), 'distinct_responses': len({id(x) for x in responses}),
                         'duplicate_prompt_groups': [[i for i, p in enumerate(d['user_prompts']) if p == text] for text, count in counts.items() if count > 1],
                         'correct_counts': [sum(v) for v in labels(d)]}
        data[split] = d
    positions = collections.defaultdict(list)
    for i, p in enumerate(data['test']['user_prompts']):
        positions[p].append(i)
    report['train_test_prompt_overlap'] = [[i, j] for i, p in enumerate(data['train']['user_prompts']) for j in positions[p]]
    return data, report


def select(name, data, seed=20261205):
    """Three balanced rounds, then deterministic top-up to at least 20 rows."""
    derived = int.from_bytes(hashlib.sha256(f'{seed}:{name}'.encode()).digest()[:8], 'big')
    rng = random.Random(derived)
    ys = labels(data)
    draws = []
    for _ in range(3):
        for y in ys:
            for target in (False, True):
                candidates = [i for i, value in enumerate(y) if value == target]
                if not candidates:
                    raise ValueError('Cannot balance a model with one label class')
                draws.append(rng.choice(candidates))
    chosen = set(draws)
    remaining = [i for i in range(len(ys[0])) if i not in chosen]
    rng.shuffle(remaining)
    topup = remaining[:max(0, 20-len(chosen))]
    chosen.update(topup)
    indices = sorted(chosen)
    if not 20 <= len(indices) <= 30:
        raise ValueError('Invalid subset size')
    return {'seed': seed, 'derived_seed': derived, 'draws': draws, 'topup': topup,
            'indices': indices, 'correct_counts': [sum(y[i] for i in indices) for y in ys]}
