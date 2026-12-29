"""Resolve retained materials from the two sealed runs."""
import hashlib
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
TURNS = HERE.parent
REPOS = HERE.parents[2]
T47 = Path(os.environ.get('NETTA_T47_MATERIAL', REPOS /
           'netta-astra-turn47-20261224/turns/turn47'))
T50 = Path(os.environ.get('NETTA_T50_MATERIAL', REPOS /
           'netta-astra-turn50-20261229/turns/turn50'))
CHAIN = T47/'.audit/chain/turns/turn44/.audit/turns/turn41/.replay/turns'
T46 = Path(os.environ.get('NETTA_T46', T47/'.audit/batch/turns/turn46'))
WORLDS = (348, 349, 352)
REGIMES = ('recombined', 'switched')
JOBS = [(w, r) for w in WORLDS for r in REGIMES]
BOOKS = ('pooled', 'coarse', 'learned', 'mirror')
ORDINARY = (0, 8, 16, 20, 24)
EPISODE = T50/'episode'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_bytes())

def save(name, value):
    with (HERE/name).open('x') as out:
        json.dump(value, out, indent=2, sort_keys=True, allow_nan=False)
        out.write('\n')

def source(world):
    n = 39 if world < 352 else 40
    return Path(os.environ.get(f'NETTA_T{n}', CHAIN/f'turn{n}'))

def material(world):
    src = source(world)
    return src, f'world{world}', 39 if world < 352 else 40

def target(world):
    src, folder, _ = material(world)
    keys = [r['prefix'] for r in read(src/f'memory/{folder}/BOOKS.json')['selected']]
    assert keys.count([0]) == 1
    return keys.index([0])

def inventory():
    files = {}

    def require(name, path, digest=None):
        actual = sha(path)
        if digest is not None:
            assert actual == digest, (name, actual, digest)
        files[name] = actual

    for name in ('PROTOCOL.md', 'inputs.py', 'experiment.py', 'verify.py'):
        require('turn51/'+name, HERE/name)
    for name in ('FREEZE.json', 'VERIFY.json', 'RESULT.json'):
        for turn in (46, 50):
            require(f'turn{turn}/{name}', TURNS/f'turn{turn}'/name)
    freeze50 = read(TURNS/'turn50/FREEZE.json')['files']
    require('turn50/early.c', TURNS/'turn50/early.c', freeze50['turns/turn50/early.c'])
    require('turn50/episode', EPISODE, freeze50['turns/turn50/episode'])
    for name in ('verify.py', 'reader_repair.py', 'READER_REPAIR.json'):
        require('turn50/'+name, TURNS/'turn50'/name)
    # Pin the inherited reader primitives used by Turn50's recount.
    for key, digest in freeze50.items():
        if key.startswith('turns/') and key.endswith('.py'):
            require(key, TURNS.parent/key, digest)
    baseline = read(TURNS/'turn46/RESULT.json')['lives']
    freeze46 = read(TURNS/'turn46/FREEZE.json')['files']
    for world in WORLDS:
        src, folder, turn = material(world)
        for kind in ('DATA', 'MEMORY', 'RESULTS'):
            path = TURNS/f'turn{turn}/{kind}_MANIFEST.json'
            key = f'turns/turn{turn}/{path.name}'
            require(key, path, freeze46[key])
            for rel, digest in read(path).items():
                if f'/{folder}/' in rel:
                    require(f'turn{turn}/{rel}', src/rel, digest)
        for reg in REGIMES:
            row, = [x for x in baseline if (x['world'], x['regime']) == (world, reg)]
            assert row['target'] == target(world)
            name = f'{world}-{reg}.tsv.gz'
            require('turn46/.replay/'+name, T46/'.replay'/name, row['trace'])
    return dict(base='9e2be0b3a00ee037f129e2136ecc6feff1d67994',
                worlds=list(WORLDS), regimes=list(REGIMES), files=files)

def check():
    assert read(HERE/'FREEZE.json') == inventory()
    return sha(HERE/'FREEZE.json')
