"""Read the flags against actual book rows, with visits and pairs separate."""
from pathlib import Path
import csv, gzip, hashlib, json, math, struct
here = Path(__file__).resolve().parent
root = here.parent/'.replay/turns'
sha = lambda b: hashlib.sha256(b).hexdigest()
read = lambda p: json.loads(p.read_bytes())

def repairs(n):
    d = here.parents[1]/f'turn{n}'
    r = read(d/'READER_REPAIR.json')
    f = (d/'FREEZE.json').read_bytes()
    v = (d/'verify.py').read_bytes()
    assert sha(v)==r['new_verify_sha256']
    old = f.replace(sha(v).encode(),r['old_verify_sha256'].encode())
    assert sha(old)==r['old_freeze_sha256']
    if n==40:
        assert sha(f)==r['new_freeze_sha256']
        assert sha(v.replace(b'exact_truth[a])>1e-7',b'exact_truth[a])>1e-12'))==r['old_verify_sha256']
    else:
        r = read(d/'FREEZE_REPAIR.json')
        assert sha((d/'experiment.py').read_bytes())==r['new_experiment_sha256']
        assert sha(old.replace(r['new_experiment_sha256'].encode(),
                               r['old_experiment_sha256'].encode()))==r['original_freeze_sha256']

def inspect(w):
    d = root/'turn40'
    names = ['learned','mirror','oracle','scrambled']
    banks = [(d/f'memory/world{w}/{a}.bin').read_bytes() for a in names]
    result = read(d/'VERIFY.json')
    exposure = result['worlds'][w-352]['lives']['switched']['exposure']
    events, different = [], [0]*4
    score = [[] for _ in names]
    with gzip.open(d/f'results/world{w}/switched.tsv.gz','rt') as f:
        for r in csv.DictReader(f,delimiter='\t'):
            t,j = int(r['t']),int(r['record'])
            if t<8192:
                continue
            q = list(map(float,r['quotes'].split(',')))
            for a,bank in enumerate(banks):
                offset = 8*a
                score[a].append(q[offset+2]-q[offset+6])
                active = int(r['cdistinct_active'].split(',')[a])
                different[a] += not active and q[offset]!=q[offset+4]
                if not active:
                    continue
                counts = [struct.unpack_from('<7H',bank,148+60*j+14*i) for i in range(4)]
                h = list(map(float,r['before'].split(',')))[3+4*a:7+4*a]
                pairs = [(i,k) for i,x in enumerate(counts) for k,y in enumerate(counts)
                         if k>i and h[i]>0 and x!=y and sum(x)*sum(y)>0 and
                         all(u*sum(y)==v*sum(x) for u,v in zip(x,y))]
                assert pairs and r['bitequal'].split(',')[a]=='1'
                for i,k in pairs:
                    events.append(dict(bank=names[a],t=t,record=j,slots=[i,k],
                        counts=[counts[i],counts[k]],functional=q[offset:offset+4],
                        ordinary=q[offset+4:offset+8]))
    delta = math.fsum(math.fsum(s) for s in score)/4
    assert abs(delta-result['quantities']['flaw_delta'][w-352])<1e-7
    return dict(world=w,delta=delta,events=events,exposure=exposure,
                ordinary_differences_outside_active=different)

if __name__=='__main__':
    for n in (39,40):
        repairs(n)
    rows = [inspect(w) for w in range(352,360)]
    with (here/'RECOUNT.json').open('x') as out:
        json.dump(rows,out,indent=2,sort_keys=True,allow_nan=False)
        out.write('\n')
    for row in rows:
        print(row['world'],row['delta'],row['ordinary_differences_outside_active'],
              [(e['bank'],e['record'],e['slots'],[x[0] for x in e['counts']],
                [sum(x[1:]) for x in e['counts']]) for e in row['events']])
