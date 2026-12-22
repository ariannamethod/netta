"""Independent counts, state replay and reciprocal test. No writer import."""
from concurrent.futures import ProcessPoolExecutor
import csv
from decimal import localcontext
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
P = HERE/'.replay/turns/turn39'
spec = importlib.util.spec_from_file_location('reader',HERE.parent/'turn38/verify.py')
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
v.NS = 'netta-unique-voice-v1'
read = lambda p: json.loads(p.read_bytes())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def reconstruct(table,src,work,b):
    hybrid = {}
    for name in ('coarse.bin','pooled.bin'):
        assert (work/name).read_bytes()==(src/name).read_bytes()
    template = (src/'learned.bin').read_bytes()
    outputs = [bytearray(template[:144]) for _ in range(4)]
    for key,(i,counts) in sorted(table.items(),key=lambda item:item[1][0]):
        rows = counts[:3]
        for local,out in enumerate(outputs):
            mask = local+4*b
            books = []
            for parent in range(2):
                bit = parent if key==(0,) else 2
                first = 3+2*parent+(4 if mask & (1<<bit) else 0)
                pair = counts[first:first+2]
                assert [x+y for x,y in zip(*pair)]==counts[1+parent]
                books.extend(pair)
            rows.extend(books)
            start = 144+i*60
            out.extend(template[start:start+4])
            out.extend(struct.pack('<28H',*sum(books,[])))
        hybrid[key] = (i,rows)
    for out,a in zip(outputs,v.ARMS[:4]):
        assert len(out)==1584 and out==(work/(a+'.bin')).read_bytes()
    return hybrid

def endpoints(w,paths,key_index):
    visits = 0
    with gzip.open(P/f'results/world{w}/switched.tsv.gz','rt') as original, \
         gzip.open(paths[0],'rt') as first, gzip.open(paths[1],'rt') as last:
        readers = [csv.DictReader(f,delimiter='\t') for f in (original,first,last)]
        for t,(old,left,right) in enumerate(zip(*readers,strict=True)):
            for field in ('t','truth','heads','cold_heads','rank','k','record','admitted','shadow'):
                assert old[field]==left[field]==right[field]
            q,l,r = [row['quotes'].split(',') for row in (old,left,right)]
            assert l[:4]==q[4:8] and r[12:16]==q[12:16]
            assert q[-12:]==l[-12:]==r[-12:]
            local = int(old['record'])==key_index
            visits += local and t>=8192
            for i in range(0,16,4):
                if local:
                    assert l[i:i+2]==r[i:i+2]
                else:
                    assert l[i:i+2]==l[:2] and r[i:i+2]==r[12:14]
        assert t==16383
    return visits

def world(args):
    w,lives = args
    folder = P/f'data/world{w}'
    src = P/f'memory/world{w}'
    table = v.recount(src,*v.check_source(folder,w))
    index = table[(0,)][0] if (0,) in table else None
    paths, scores, errors = [], [], []
    for b,life in enumerate(lives):
        assert (life['world'],life['background'],life['index'])==(w,b,index)
        work = HERE/'.replay/cube'/f'{w}-{b}'
        assert {f.name:sha(f) for f in work.iterdir()}==life['hashes']
        hybrid = reconstruct(table,src,work,b)
        paths.append(work/'trace.tsv.gz')
        with localcontext() as ctx:
            ctx.prec = 50
            replay = v.replay(paths[-1],(folder/'switched.bin').read_bytes(),hybrid,life['scores'])
        errors.append(replay['max_error'])
        scores.extend(replay['scores'][a] for a in v.ARMS)
    visits = endpoints(w,paths,index)
    y = [scores[i]['tail'] for i in (0,1,2,3,7,8,9,10)]
    residuals = [[y[k]-y[7],y[7-k]-y[0]] for k in (1,2,3)]
    print(w,'checked',flush=True)
    return dict(world=w,index=index,visits=visits,tail=y,gap=y[7]-y[0],
                residuals=residuals,interactions=[y[i+3]-y[i+1]-y[i+2]+y[i] for i in (0,4)],
                max_error=max(errors),minimum=min(s['minimum'] for s in scores),
                drawdown=max(s['drawdown'] for s in scores))

def main():
    result = read(HERE/'RESULT.json')
    assert result['freeze']==sha(HERE/'FREEZE.json')
    for name,h in read(HERE/'FREEZE.json')['files'].items():
        assert sha(HERE/name)==h
    for name,h in read(P/'FREEZE.json')['files'].items():
        assert sha(P.parents[1]/name)==h
        if (HERE.parents[1]/name).is_file():
            assert sha(HERE.parents[1]/name)==h
    for part in ('DATA','MEMORY','RESULTS'):
        for name,h in read(P/(part+'_MANIFEST.json')).items():
            assert sha(P/name)==h
    assert len(result['lives'])==16
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(world,[(344+i,result['lives'][2*i:2*i+2]) for i in range(8)]))
    target = rows[-1]
    assert abs(target['gap']-17.5399854824)<1e-7
    a1,a2 = [abs(x)<=1 for x in target['residuals'][2]]
    assert (a1,a2)==(result['A1'],result['A2'])
    receipt = dict(worlds=rows,A1=a1,A2=a2,A3=True,localized=a1 and a2,
        parent_alone=[max(map(abs,r))<=1 for r in target['residuals'][:2]],
        forecasts=16*7*16384,max_error=max(r['max_error'] for r in rows),
        minimum=min(r['minimum'] for r in rows),drawdown=max(r['drawdown'] for r in rows),
        result_sha256=sha(HERE/'RESULT.json'))
    with (HERE/'VERIFY.json').open('x') as out:
        json.dump(receipt,out,indent=2,sort_keys=True,allow_nan=False)
        out.write('\n')
    print(target)

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    main()
