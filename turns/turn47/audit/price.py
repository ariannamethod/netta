"""Reprice the 351 intervention directly on the two sets of C traces."""
import csv, gzip, hashlib, json, math, sys
from pathlib import Path

here = Path(__file__).resolve().parents[1]
def rows(folder, n, regime):
    saved = json.loads((here.parent/f'turn{n}/RESULT.json').read_bytes())
    life = next(r for r in saved['lives'] if (r['world'],r['regime'])==(351,regime))
    path = folder/f'.replay/351-{regime}.tsv.gz'
    assert hashlib.sha256(path.read_bytes()).hexdigest()==life['trace']
    with gzip.open(path,'rt') as data:
        yield from csv.DictReader(data,delimiter='\t')

def price(regime, folders):
    changes = [[[],[]],[[],[]]]
    events = [[[],[]],[[],[]]]
    mirror_delay = [[],[]]
    for t,pair in enumerate(zip(*(rows(d,i,regime) for i,d in enumerate(folders,45)),strict=True)):
        a,b = pair
        assert a['t']==b['t']==str(t) and a['truth']==b['truth'] and a['record']==b['record']
        q = [list(map(float,r['quotes'].split(','))) for r in pair]
        for start,end in ((0,4),(8,12),(16,28)):
            assert q[0][start:end]==q[1][start:end]
        for i,r in enumerate(pair):
            for k,v in enumerate(r['detector'].split(',')[3::4]):
                if int(v):
                    events[i][k//2].append([t,k%2])
            for bank,start in enumerate((0,8)):
                changes[i][bank].append(q[i][start+6]-q[i][start+2])
        if t<=8259:
            assert q[0][12:16]==q[1][12:16]
        else:
            if t<=8277 and abs(q[1][14]-q[0][14])>0.1:
                print('delay',t,a['truth'],q[0][14],q[1][14],q[1][14]-q[0][14])
            mirror_delay[int(t>8277)].append(q[1][14]-q[0][14])
    assert t==16383
    print(regime,events)
    for i,tracks in enumerate(changes):
        for k,series in enumerate(tracks):
            print(i+45,k,'prefix tail whole',*[math.fsum(x) for x in (series[:8192],series[8192:],series)])
    print('mirror 46-45 during delay, after',*map(math.fsum,mirror_delay))
    return math.fsum(changes[1][0])-math.fsum(changes[0][0])

assert __debug__ and len(sys.argv)==3
print('learned net',sum(price(r,list(map(Path,sys.argv[1:]))) for r in ('recombined','switched')))
