"""Independent replay. Only the inherited readers supply model primitives."""
from concurrent.futures import ProcessPoolExecutor
import csv
from decimal import localcontext
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import random
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location('reader34', HERE.parent/'turn34/verify.py')
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)
p = reader.p28
p33 = reader.p33
N = 16384
WORLDS = range(336,344)
REGIMES = ('recombined','partial','switched','moved_mid','unrelated')
ARMS = ('learned','mirror','oracle','scrambled','coarse','pooled','cold')
NS = 'netta-hidden-seam-v1'
read = lambda path: json.loads(path.read_text())


def locate(tape):
    # One bit per position per bit plane. XOR detects a disagreement in any plane.
    n = len(tape)
    planes = [int(''.join(str((x>>b)&1) for x in reversed(tape)),2) for b in range(3)]
    def mismatch(d):
        a,b,c = planes
        return ((a^(a>>d)) | (b^(b>>d)) | (c^(c>>d))) & ((1<<(n-d))-1)
    hits, neg_d = max((n-d-mismatch(d).bit_count(),-d) for d in range(1,513))
    d = -neg_d
    bits = mismatch(d)
    mask = (1<<d)-1
    misses, neg_cut = max((((bits>>i)&mask).bit_count(),-i-d) for i in range(n-2*d+1))
    return dict(lag=d,hits=hits,cut=-neg_cut,misses=misses)


def check_source(folder,w):
    decisions, labels = read(folder/'CUTS.json'), read(folder/'LABELS.json')
    assert len(decisions)==len(labels)==2
    histories = []
    for j in range(2):
        stem = folder/f'parent{j}'
        seed = lambda key:int.from_bytes(hashlib.sha256(f'{NS}|{w}|{key}'.encode()).digest()[:8],'big')
        cut = random.Random(seed(f'parent{j}-join')).randint(8192,24576)
        assert labels[j]==cut
        components = read(folder/'GENERATOR.json')['components']
        commands = stem.with_suffix('.commands.bin').read_bytes()
        assert len(commands)==2*N
        for side,(lo,hi) in enumerate(((0,cut),(cut,2*N))):
            tag = ('sourceAB','sourceBA','sourceCD','sourceDC')[2*j+side]
            rng = random.Random(seed('commands-'+tag))
            for i,actual in enumerate(commands[lo:hi]):
                k = 2*j+(i//48+side)%2
                expected = rng.randrange(4) if rng.random()<.08 else components[k][i%12]
                assert actual==expected
        raw = stem.with_suffix('.bin').read_bytes()
        assert len(raw)==2*N
        ranks = []
        with gzip.open(stem.with_suffix('.tsv.gz'),'rt') as f:
            rows = csv.DictReader(f,delimiter='\t')
            for i,x in enumerate(raw):
                row = next(rows)
                assert int(row['t'])==i and int(row['truth'])==x
                rank = p.bindings(int(row['k']),p.ints(row['heads']),x,'source')
                assert rank==int(row['rank'])
                ranks.append(rank)
            assert next(rows,None) is None
        assert bytes(ranks)==stem.with_suffix('.ranks').read_bytes()
        assert locate(ranks)==decisions[j]
        histories.append(bytes(ranks))
    return histories,decisions,labels


def recount(folder,tapes,decisions,labels):
    meta = read(folder/'BOOKS.json')
    pairs, expansions = p.compose(meta['rules'],'address')
    assert len(pairs)==32 and len(meta['selected'])==24
    keys = []
    for rec in meta['selected']:
        size = rec['prefix_len']
        word = expansions[7+rec['rule_id']]
        assert 0<size<len(word) and list(word[:size])==rec['prefix']
        keys.append(word[:size])
    assert len(set(keys))==24
    parents = p.recount(tapes,keys)
    # Right books are the complement of a recount stopped at the cut.
    cuts = [d['cut'] for d in decisions]
    left = [p.recount([t[:c] for t,c in zip(tapes,positions)],keys)
            for positions in (cuts,[2*N-c for c in cuts],labels)]
    header = struct.pack('<8sII',b'NETEB004',32,24)+b''.join(struct.pack('<HH',*x) for x in pairs)
    banks = [bytearray(header) for _ in range(4)]
    case, pool, table = [], [], {}
    for i,key in enumerate(keys):
        rec = meta['selected'][i]
        both = [v[key] for v in parents]
        total = [sum(z) for z in zip(*both)]
        assert rec['counts']==total
        case.append((rec['rule_id'],key,both))
        pool.append((rec['rule_id'],key,total))
        slots = []
        for split in left:
            episodes = []
            for j in (0,1):
                a = split[j][key]
                episodes.extend([a,[x-y for x,y in zip(both[j],a)]])
            slots.append(episodes)
        slots.append([[slots[0][e^(r%2)][r] for r in range(7)] for e in range(4)])
        for buf,books in zip(banks,slots):
            assert all(books[2*j][r]+books[2*j+1][r]==both[j][r] for j in range(2) for r in range(7))
            buf.extend(struct.pack('<BBH28H',rec['rule_id'],len(key),0,*sum(books,[])))
        table[key] = (i,[total]+both+sum(slots,[]))
    for name,data,size in zip(ARMS,banks+[p.encode(pairs,case,True),p.encode(pairs,pool)],
                              [1584]*4+[912,528]):
        assert data==(folder/(name+'.bin')).read_bytes() and len(data)==meta['bytes'][name]==size
    return table


class Address:
    def __init__(self):
        self.permission = p33.Permission()
        self.case = p33.Wealth()
        self.details = [reader.SelWealth() for _ in range(4)]

    def vector(self):
        return [self.permission.u,self.case.a,self.case.b]+sum((d.h for d in self.details),[])


def replay(path,raw,table,saved):
    states = [Address() for _ in range(25)]
    outer = [p33.SharedOuter() for _ in ARMS]
    shadow = err = 0.
    admitted = False
    history = []
    prefix = hashlib.sha256()
    def check(actual,expected):
        nonlocal err
        assert len(actual)==len(expected)
        for x,y in zip(actual,expected):
            diff = abs(x-float(y))
            assert diff<=1e-7,(path,t,x,y)
            err = max(err,diff)
    with gzip.open(path,'rt') as f:
        rows = csv.DictReader(f,delimiter='\t')
        assert len(raw)==N
        for t,x in enumerate(raw):
            row = next(rows)
            if t<8192:
                prefix.update(('\t'.join(row.values())+'\n').encode())
            assert int(row['t'])==t and int(row['truth'])==x and 0<=float(row['norm'])<=1e-8
            k = int(row['k'])
            rank = p.bindings(k,p.ints(row['heads']),x,'recipient')
            length,j,counts = p.suffix_match(table,history)
            assert int(row['record'])==j and int(row['rank'])==rank
            state = states[j+1]
            before = p.floats(row['before'])
            check(before,state.vector())
            q = p.floats(row['quotes'])
            assert len(q)==28
            cold = q[-4]
            heads = p.floats(row['cold_heads'])
            assert len(heads)==k and cold<=0
            if rank:
                check([cold],[heads[rank-1]])
            if length:
                prices = [p.source_candidate(cold,heads,rank,v) for v in counts]
                coarse = state.case.source(*prices[:3])
                episodes = [prices[i:i+4] for i in range(3,19,4)]
                sources = [d.source(coarse,e) for d,e in zip(state.details,episodes)]
                sources += [coarse,prices[0],cold]
            else:
                sources = [cold]*7
            check(q[::4],sources)
            for a in range(4):
                if max(before[3+4*a:7+4*a])<=0:
                    assert q[4*a]==q[16]
            if max(before[1:3])<=0:
                assert q[16]==q[20]
            candidates = [state.permission.quote(cold,v) for v in sources]
            check(q[1::4],candidates)
            check([float(row['shadow'])],[shadow])
            assert int(row['admitted'])==admitted
            shadow += candidates[5]-cold
            admit = not admitted and shadow>=32
            for a,o in enumerate(outer):
                result = o.step(t,cold,candidates[a],admit)
                check(q[4*a+2:4*a+4],[result['live'],result['odds_before']])
                assert result['active_before']==admitted
                if not length or not rank:
                    assert q[4*a+1]==cold
                if not admitted or q[4*a+1]==cold:
                    assert q[4*a+2]==cold
            admitted |= admit
            if length:
                for d,e in zip(state.details,episodes):
                    d.observe(coarse,e)
                state.case.observe(*prices[:3])
                state.permission.observe(prices[0],candidates[5])
            check(p.floats(row['after']),state.vector())
            history = (history+[rank])[-32:]
        assert next(rows,None) is None
    scores = {a:o.result() for a,o in zip(ARMS,outer)}
    for a in ARMS:
        for key in ('early','tail','gain'):
            check([saved[a][key]],[scores[a][key]])
    return dict(scores=scores,max_error=err,prefix=prefix.hexdigest())


def world(args):
    w,saved = args
    folder = HERE/'data'/f'world{w}'
    tapes,decisions,labels = check_source(folder,w)
    table = recount(HERE/'memory'/folder.name,tapes,decisions,labels)
    lives = {}
    with localcontext() as ctx:
        ctx.prec = 50
        for r in REGIMES:
            path = HERE/'results'/folder.name/(r+'.tsv.gz')
            lives[r] = replay(path,(folder/(r+'.bin')).read_bytes(),table,saved[r])
            print('verified',w,r,flush=True)
    assert len({lives[r]['prefix'] for r in REGIMES[:4]})==1
    return dict(world=w,boundaries=[dict(d,truth=y,error=abs(d['cut']-y),midpoint=abs(N-y))
                for d,y in zip(decisions,labels)],lives=lives)


def judge(worlds):
    boundaries = [b for w in worlds for b in w['boundaries']]
    found = sum(b['error']<=48 for b in boundaries)
    mean = lambda values: math.fsum(values)/8
    def values(r,a,k):
        return [w['lives'][r]['scores'][a][k] for w in worlds]
    tables = {}
    for r in REGIMES:
        tables[r] = {}
        for a in ARMS:
            row = {}
            for k in ('early','gain','tail'):
                xs = values(r,a,k)
                ds = [l-x for l,x in zip(values(r,'learned',k),xs)]
                row[k] = dict(mean_gain=mean(xs),learned_minus=mean(ds),
                              wins=sum(d>0 for d in ds),deltas=ds)
            tables[r][a] = row
    sw = tables['switched']
    def pays(arm,margin):
        x = sw[arm]['tail']
        return x['learned_minus']>margin and x['wins']>=5
    ordinary = tables['recombined']
    retention = {k:ordinary['learned'][k]['mean_gain']/ordinary['coarse'][k]['mean_gain']
                 if ordinary['coarse'][k]['mean_gain']>0 else 0 for k in ('early','gain')}
    conditions = dict(B1=found>=12 and sum(x['error'] for x in boundaries)<sum(x['midpoint'] for x in boundaries),
        B2=pays('coarse',672/100) and sw['coarse']['gain']['learned_minus']>=0,
        B3=pays('mirror',1) and pays('scrambled',1),
        B4=min(retention.values())>=.99 and all(g>0 for g in values('recombined','learned','gain'))
        and tables['partial']['coarse']['tail']['learned_minus']>=0)
    return conditions, tables, retention, found


def main():
    assert not (HERE/'VERIFY.json').exists()
    freeze = read(HERE/'FREEZE.json')
    assert freeze['namespace']==NS and freeze['worlds']==list(WORLDS)
    assert freeze['arms']==list(ARMS) and freeze['regimes']==list(REGIMES)
    for k,v in freeze['files'].items():
        p.check_artifact(ROOT/k,v)
    for name in ('DATA','MEMORY','RESULTS'):
        for k,v in read(HERE/(name+'_MANIFEST.json')).items():
            p.check_artifact(HERE/k,v)
    writer = read(HERE/'RESULT.json')
    assert writer['freeze']==p.digest(HERE/'FREEZE.json')
    saved = {w:{x['regime']:x['scores'] for x in writer['lives'] if x['world']==w} for w in WORLDS}
    assert len(writer['lives'])==40 and all(set(x)==set(REGIMES) for x in saved.values())
    with ProcessPoolExecutor(max_workers=4) as pool:
        worlds = list(pool.map(world,saved.items()))
    conditions,tables,retention,found = judge(worlds)
    assert writer['conditions']==conditions
    assert writer['errors']==[[b['error'],b['midpoint']] for w in worlds for b in w['boundaries']]
    conditions['B5'] = True
    lives = [l for w in worlds for l in w['lives'].values()]
    scores = [s for life in lives for s in life['scores'].values()]
    receipt = dict(conditions=conditions, material_pass=all(conditions.values()),found=found,
                   forecasts=len(scores)*N, max_error=max(l['max_error'] for l in lives),
                   minimum=min(s['minimum'] for s in scores),drawdown=max(s['drawdown'] for s in scores),
                   retention=retention, result_sha256=p.digest(HERE/'RESULT.json'))
    print(receipt)
    with (HERE/'VERIFY.json').open('x') as out:
        json.dump(dict(receipt,tables=tables,worlds=worlds),out,indent=2,sort_keys=True,allow_nan=False)
        out.write('\n')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    main()
