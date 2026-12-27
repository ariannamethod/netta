"""Resolve artifacts by content. Paths never enter the receipts."""
import hashlib, json, os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CHAIN = HERE/'.audit/chain/turns/turn44/.audit/turns/turn41/.replay'
CUBE = Path(os.environ.get('NETTA_CUBE',CHAIN/'cube'))
SRC = Path(os.environ.get('NETTA_T39',CHAIN/'turns/turn39'))
DON = Path(os.environ.get('NETTA_T46',HERE/'.audit/batch/turns/turn46'))
NAMES = ('learned','mirror','oracle','scrambled')
REGIMES = ('recombined','switched')
read = lambda path: json.loads(path.read_bytes())
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()

def save(name,value):
    with (HERE/name).open('x') as f:
        json.dump(value,f,indent=2,sort_keys=True,allow_nan=False)
        f.write('\n')

def inventory():
    assert __debug__
    files = {}
    def require(key,path,expected=None):
        digest = sha(path)
        if expected is not None:
            assert digest==expected,key
        files[key] = digest
    for name in ('PROTOCOL.md','inputs.py','experiment.py','verify.py','inspect_traces.py',
                 'audit/REPLAY.json','audit/AUDIT46.md','audit/replay.py','audit/price.py','audit/compare.py'):
        require(name,HERE/name)
    for key,h in read(HERE/'audit/REPLAY.json').items():
        require(key,ROOT/key,h)
    for key,h in read(HERE.parent/'turn46/FREEZE.json')['files'].items():
        if key.endswith('.py') or key.endswith('.c'):
            if '/.build/' not in key:
                require(key,ROOT/key,h)
        if key=='turns/turn46/episode':
            require(key,DON/'episode',h)
    assert 'turns/turn46/episode' in files
    for group in ('DATA','MEMORY','RESULTS'):
        path = HERE.parent/f'turn39/{group}_MANIFEST.json'
        require('turns/turn39/'+path.name,path)
        for key,h in read(path).items():
            if '/world351/' in key:
                require('turns/turn39/'+key,SRC/key,h)
    for regime in REGIMES:
        assert f'turns/turn39/data/world351/{regime}.bin' in files
        assert f'turns/turn39/results/world351/{regime}.tsv.gz' in files
    for life in read(HERE.parent/'turn46/RESULT.json')['lives']:
        if life['world']==351:
            name = '351-'+life['regime']+'.tsv.gz'
            require('turns/turn46/.replay/'+name,DON/'.replay'/name,life['trace'])
    sealed = HERE.parent/'turn41/RESULT.json'
    require('turns/turn41/RESULT.json',sealed,
            read(HERE.parent/'turn44/audit/REPLAY.json')['receipts']['turns/turn41/RESULT.json'])
    for life in read(sealed)['lives']:
        if life['world']==351:
            folder = '351-'+str(life['background'])
            assert life['index']==1
            for name,h in life['hashes'].items():
                require('cube/'+folder+'/'+name,CUBE/folder/name,h)
    return dict(base='23bdde50c855c95b4b47a8f9793af16aa8bdae2a',world=351,
                target=1,masks=list(range(8)),regimes=list(REGIMES),tolerance_bits=1,files=files)

def check():
    assert read(HERE/'FREEZE.json')==inventory()
    return sha(HERE/'FREEZE.json')
