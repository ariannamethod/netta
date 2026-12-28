"""Turn48 inputs are addressed by content; local materialization paths are not receipts."""
import hashlib
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MATERIAL = Path(os.environ.get(
    'NETTA_T47_MATERIAL',
    '/Users/ataeff/arianna-codex/repos/netta-astra-turn47-20261224/turns/turn47'))
CHAIN = MATERIAL/'.audit/chain/turns/turn44/.audit/turns/turn41/.replay'
SRC = Path(os.environ.get('NETTA_T39',CHAIN/'turns/turn39'))
CUBE = Path(os.environ.get('NETTA_CUBE',CHAIN/'cube'))
REGIMES = ('recombined','switched')
NAMES = ('learned','mirror','oracle','scrambled')
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
read = lambda path: json.loads(path.read_bytes())

def save(name,value):
    with (HERE/name).open('x') as out:
        json.dump(value,out,indent=2,sort_keys=True,allow_nan=False)
        out.write('\n')

def inventory():
    prior = read(HERE.parent/'turn47/FREEZE.json')
    expected = prior['files']
    files = {}
    for name in ('PROTOCOL.md','Makefile','dual_impression.c','inputs.py','experiment.py','episode'):
        files[f'turns/turn48/{name}'] = sha(HERE/name)
    for name in ('FREEZE.json','RESULT.json','VERIFY.json','RAW.json','EXPOSURE.json'):
        path = HERE.parent/'turn47'/name
        files[f'turns/turn47/{name}'] = sha(path)
    for regime in REGIMES:
        key = f'turns/turn39/data/world351/{regime}.bin'
        path = SRC/f'data/world351/{regime}.bin'
        assert sha(path)==expected[key],key
        files[key] = expected[key]
    for folder in ('351-0','351-1'):
        for name in ('pooled','coarse',*NAMES):
            key = f'cube/{folder}/{name}.bin'
            path = CUBE/folder/f'{name}.bin'
            assert sha(path)==expected[key],key
            files[key] = expected[key]
    return dict(base='42e5f8a9229d38d99854036c7c568b55fdb48398',world=351,
                masks=list(range(8)),regimes=list(REGIMES),target=1,
                threshold_bits=2,floor_bits=-2,combiner='harmonic-excess-mass',files=files)

def check():
    assert read(HERE/'FREEZE.json')==inventory()
    return sha(HERE/'FREEZE.json')
