"""Locations can move. Receipt keys are relative to the repo or retained turn."""
import hashlib
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WORLDS = range(344,360)
REGIMES = ('recombined','switched')
BANKS = ('learned','mirror')
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
read = lambda path: json.loads(path.read_bytes())

def save(name,value):
    with (HERE/name).open('x') as out:
        json.dump(value,out,indent=2,sort_keys=True,allow_nan=False)
        out.write('\n')

def source(w):
    n = 39 if w<352 else 40
    return Path(os.environ.get(f'NETTA_T{n}',HERE/f'.audit/turns/turn41/.replay/turns/turn{n}'))

def inventory():
    assert __debug__
    own = ['PROTOCOL.md','Makefile','credit.c','episode','.build/turn38_core.c',
           'inputs.py','experiment.py','verify.py','audit/AUDIT45.md']
    files = {f'turns/turn46/{s}':sha(HERE/s) for s in own}
    prior = read(HERE.parent/'turn38/FREEZE.json')['files']
    for k,h in prior.items():
        assert sha(ROOT/k)==h,k
    files.update(prior)
    files['turns/turn34/.build/turn33_core.c']=sha(ROOT/'turns/turn34/.build/turn33_core.c')
    files['turns/turn43/VERIFY.json']=sha(ROOT/'turns/turn43/VERIFY.json')
    for turn in (44,45):
        for name in ('FREEZE','RESULT','VERIFY','RAW','INTERVALS'):
            rel = f'turns/turn{turn}/{name}.json'
            files[rel] = sha(ROOT/rel)
    files['turns/turn45/selective.c']=sha(ROOT/'turns/turn45/selective.c')
    for n in (39,40):
        for kind in ('DATA','MEMORY','RESULTS'):
            name = f'turns/turn{n}/{kind}_MANIFEST.json'
            files[name] = sha(ROOT/name)
            for rel,digest in read(ROOT/name).items():
                assert sha(source(344 if n==39 else 352)/rel)==digest,rel
    return dict(files=files,worlds=list(WORLDS),regimes=REGIMES,key=[0],bits=2,floor=-2,
                selector='leave-one-out-one-winner',debt_invalidation='both-after-reset',
                base='0c4cc17474fd8d7bdca8b25c8412f9c07a9694d2')

def check():
    assert json.loads(json.dumps(inventory()))==read(HERE/'FREEZE.json')
    return sha(HERE/'FREEZE.json')
