"""Change only which archived counters enter the original ordinary life."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
T = HERE/'.replay/turns'
P = T/'turn39'
spec = importlib.util.spec_from_file_location('ordinary',HERE.parent/'turn38/experiment.py')
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
old.HERE = T/'turn38'
read = lambda p: json.loads(p.read_bytes())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def save(name,value):
    with (HERE/name).open('x') as f:
        json.dump(value,f,indent=2,sort_keys=True,allow_nan=False)
        f.write('\n')

def inputs():
    files = {name:sha(HERE/name) for name in
             ('PROTOCOL.md','experiment.py','verify.py','audit/AUDIT40.md',
              'audit/RECOUNT.json','audit/inspect40.py','audit/replay.py')}
    for name in ('FREEZE','VERIFY','MEMORY_MANIFEST','DATA_MANIFEST','RESULTS_MANIFEST'):
        f = HERE.parent/'turn39'/(name+'.json')
        assert sha(P/f.name)==sha(f)
        files['../turn39/'+f.name] = sha(f)
    for name,h in read(P/'FREEZE.json')['files'].items():
        assert sha(T.parent/name)==h
        if (ROOT/name).is_file():
            assert sha(ROOT/name)==h
    for part in ('MEMORY','DATA','RESULTS'):
        for name,h in read(P/(part+'_MANIFEST.json')).items():
            assert sha(P/name)==h
    return dict(files=files,worlds=list(range(344,352)),regime='switched',key=[0])

def transplant(src,dst,background,index):
    banks = [(src/(a+'.bin')).read_bytes() for a in ('learned','mirror')]
    dst.mkdir(parents=True)
    for a in ('pooled','coarse'):
        (dst/(a+'.bin')).write_bytes((src/(a+'.bin')).read_bytes())
    for local,slot in enumerate(old.BANKS):
        bank = bytearray(banks[background])
        assert len(bank)==1584
        if index is not None:
            for parent in (0,1):
                start = 144 + index*60 + 4 + parent*28
                source = banks[(local>>parent)&1]
                bank[start:start+28] = source[start:start+28]
        (dst/(slot+'.bin')).write_bytes(bank)

def life(pair):
    w,b = pair
    src = P/f'memory/world{w}'
    keys = [r['prefix'] for r in read(src/'BOOKS.json')['selected']]
    index = keys.index([0]) if [0] in keys else None
    dst = HERE/'.replay/cube'/f'{w}-{b}'
    transplant(src,dst,b,index)
    scores = old.run(w,'switched',P/f'data/world{w}',dst,dst/'trace.tsv.gz')
    print(w,b,'complete',flush=True)
    return dict(world=w,background=b,index=index,scores=scores,
                hashes={f.name:sha(f) for f in sorted(dst.iterdir())})

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    if sys.argv[1:]==['freeze']:
        assert not (HERE/'.replay/cube').exists()
        save('FREEZE.json',inputs())
    elif sys.argv[1:]==['run']:
        frozen = read(HERE/'FREEZE.json')
        assert frozen==inputs()
        with ThreadPoolExecutor(max_workers=4) as pool:
            lives = list(pool.map(life,[(w,b) for w in frozen['worlds'] for b in (0,1)]))
        y = [l['scores'][a]['tail'] for l in lives if l['world']==351 for a in old.BANKS]
        save('RESULT.json',dict(freeze=sha(HERE/'FREEZE.json'),lives=lives,
             A1=abs(y[3]-y[7])<=1,A2=abs(y[4]-y[0])<=1))
    else:
        raise SystemExit('use freeze or run')
