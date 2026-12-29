"""Turn50 inputs are addressed by content; local materialization paths are not receipts."""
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

DON = Path(os.environ['NETTA_T49'])

def inventory():
    assert __debug__
    prior = read(HERE.parent/'turn47/FREEZE.json')['files']
    files = {}
    for name in ('PROTOCOL.md','Makefile','early.c','episode','audit49.py','AUDIT49.json',
                 'experiment.py','inputs.py','verify.py'):
        files['turns/turn50/'+name] = sha(HERE/name)
    for key,h in prior.items():
        if key.startswith('cube/'):
            path = CUBE/key[5:]
        elif key.startswith('turns/turn39/') and '/world351/' in key:
            path = SRC/key.removeprefix('turns/turn39/')
        elif key.endswith(('.py','.c','.h')):
            if key.endswith('.py') and not key.startswith('turns/'):
                key='turns/turn47/'+key
            path = ROOT/key
        else:
            continue
        assert sha(path)==h,key
        files[key]=h
    for t in (47,48,49):
        for name in ('FREEZE.json','RESULT.json','VERIFY.json'):
            key=f'turns/turn{t}/{name}'
            files[key]=sha(ROOT/key)
    assert read(HERE/'AUDIT49.json')['verify']==files['turns/turn49/VERIFY.json']
    for row in read(HERE.parent/'turn49/RESULT.json')['lives']:
        name = f"{row['mask']}-{row['regime']}.tsv.gz"
        assert sha(DON/'.replay'/name)==row['trace']
        files['turns/turn49/.replay/'+name]=row['trace']
    return dict(base='198c8345b2cfe7a4f60a91e1b4abccf83e7303b5',world=351,
                masks=list(range(8)),regimes=list(REGIMES),target=1,
                threshold_bits=2,floors=[-2,-2,0],files=files)

def check():
    assert read(HERE/'FREEZE.json')==inventory()
    return sha(HERE/'FREEZE.json')
