"""Turn49 inputs are addressed by content; local materialization paths are not receipts."""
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
    prior = read(HERE.parent/'turn48/FREEZE.json')
    expected = prior['files']
    files = {}
    for name in ('PROTOCOL.md','Makefile','memory_proposal.c','inputs.py','experiment.py','episode'):
        files[f'turns/turn49/{name}'] = sha(HERE/name)
    for name in ('FREEZE.json','RESULT.json','VERIFY.json'):
        path = HERE.parent/'turn48'/name
        files[f'turns/turn48/{name}'] = sha(path)
    for name in ('RESULT.json','VERIFY.json'):
        path = HERE.parent/'turn47'/name
        files[f'turns/turn47/{name}'] = sha(path)
        assert files[f'turns/turn47/{name}']==expected[f'turns/turn47/{name}'],name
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
    return dict(base='382b7ed8f6b5f026406e4dfdf16b211b2795f636',world=351,
                masks=list(range(8)),regimes=list(REGIMES),target=1,
                threshold_bits=2,floor_bits=-2,
                proposal='one-reinstatement-after-verdict',files=files)

def check():
    assert read(HERE/'FREEZE.json')==inventory()
    return sha(HERE/'FREEZE.json')
