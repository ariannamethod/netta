"""Independent Turn40 replay from sealed bytes and inherited reader primitives."""
from concurrent.futures import ProcessPoolExecutor
import csv
from decimal import localcontext
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location('reader38_turn40',HERE.parent/'turn38/verify.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
base.HERE = HERE
p, p33 = base.p, base.p33
N = 16384
WORLDS = tuple(range(352,360))
REGIMES = ('recombined','partial','switched','moved_mid','unrelated')
BANKS = ('learned','mirror','oracle','scrambled')
ARMS = tuple(x for bank in BANKS for x in ('functional_'+bank,'ordinary_'+bank)) + ('coarse','pooled','cold')
NS = 'netta-functional-voice-v1'
base.NS = NS
read = lambda path:json.loads(path.read_text())


class Address(base.Address):
    pass


def flat(value):
    if isinstance(value,(list,tuple)):
        out=[]
        for item in value: out.extend(flat(item))
        return out
    return [int(value)]


def functional_eq(u,v):
    a,b = flat(u),flat(v)
    assert len(a)==len(b)
    ta,tb = sum(a),sum(b)
    if ta==0 or tb==0:
        return ta==tb
    return all(x*tb==y*ta for x,y in zip(a,b))


def representatives(vectors):
    reps = []
    for i,value in enumerate(vectors):
        reps.append(next((reps[j] for j in range(i) if value==vectors[j]),i))
    return reps


def functional_representatives(vectors):
    reps = []
    for i,value in enumerate(vectors):
        reps.append(next((reps[j] for j in range(i) if functional_eq(value,vectors[j])),i))
    return reps


def exact_unique_source(detail,pooled,episodes,vectors):
    reps = representatives(vectors)
    roots = [i for i,r in enumerate(reps) if i==r]
    if detail.silent():
        return pooled,len(roots)
    excess = [detail.excess(detail.h[i]) for i in roots]
    prices = [episodes[i] for i in roots]
    scale = max([pooled]+prices)
    mass = base.reader.power2(pooled-scale)+sum(
        e*base.reader.power2(price-scale) for e,price in zip(excess,prices))
    result = scale+base.reader.mass_log2(mass/(1+sum(excess)))
    return result,len(roots)


def functional_source(detail,pooled,episodes,vectors):
    reps = functional_representatives(vectors)
    roots = [i for i,r in enumerate(reps) if i==r]
    for i,r in enumerate(reps):
        if i!=r:
            assert functional_eq(vectors[i],vectors[r])
    bitequal = all(episodes[i]==episodes[r] for i,r in enumerate(reps) if i!=r)
    if detail.silent():
        return pooled,len(roots),False,bitequal
    cdistinct = any(
        detail.h[root]>0 and
        any(reps[m]==root and vectors[m]!=vectors[root] for m in range(4) if m!=root)
        for root in roots if sum(r==root for r in reps)>1)
    excess = [detail.excess(detail.h[i]) for i in roots]
    prices = [episodes[i] for i in roots]
    scale = max([pooled]+prices)
    mass = base.reader.power2(pooled-scale)+sum(
        e*base.reader.power2(price-scale) for e,price in zip(excess,prices))
    result = scale+base.reader.mass_log2(mass/(1+sum(excess)))
    return result,len(roots),cdistinct,bitequal


def replay(path,raw,table,saved):
    states = [Address() for _ in range(25)]
    outer = [p33.SharedOuter() for _ in ARMS]
    shadow=err=0.
    admitted=False
    history=[]
    prefix=hashlib.sha256()
    exposure=dict(cdistinct=[0]*4,beyond=[0]*4,forecast_beyond=[0]*4,
                  changed=[0]*4,func_rows=[0]*4,exact_rows=[0]*4,
                  bitequal_violations=[0]*4)
    def check(actual,expected):
        nonlocal err
        assert len(actual)==len(expected)
        for x,y in zip(actual,expected):
            diff=abs(x-float(y))
            assert diff<=1e-7,(path,t,x,y)
            err=max(err,diff)
    with gzip.open(path,'rt') as f:
        rows=csv.DictReader(f,delimiter='\t')
        assert len(raw)==N
        for t,x in enumerate(raw):
            row=next(rows)
            if t<8192:
                prefix.update(('\t'.join(row.values())+'\n').encode())
            assert int(row['t'])==t and int(row['truth'])==x and 0<=float(row['norm'])<=1e-8
            k=int(row['k'])
            rank=p.bindings(k,p.ints(row['heads']),x,'recipient')
            length,j,counts=p.suffix_match(table,history)
            assert int(row['record'])==j and int(row['rank'])==rank
            state=states[j+1]
            before=p.floats(row['before'])
            check(before,state.vector())
            q=p.floats(row['quotes'])
            assert len(q)==4*len(ARMS)
            cold=q[-4]
            heads=p.floats(row['cold_heads'])
            assert len(heads)==k and cold<=0
            if rank:
                check([cold],[heads[rank-1]])
            exact_groups=[4]*4
            func_groups=[4]*4
            cdistinct=[False]*4
            bitequal=[True]*4
            exact_truth=[None]*4
            if length:
                prices=[p.source_candidate(cold,heads,rank,v) for v in counts]
                coarse=state.case.source(*prices[:3])
                episodes=[prices[i:i+4] for i in range(3,19,4)]
                vectors=[counts[i:i+4] for i in range(3,19,4)]
                sources=[]
                for a,(detail,e,v) in enumerate(zip(state.details,episodes,vectors)):
                    functional,fgroup,on,beq=functional_source(detail,coarse,e,v)
                    exact,xgroup=exact_unique_source(detail,coarse,e,v)
                    sources.extend((functional,detail.source(coarse,e)))
                    func_groups[a]=fgroup
                    exact_groups[a]=xgroup
                    cdistinct[a]=on
                    bitequal[a]=beq
                    exact_truth[a]=exact
                sources += [coarse,prices[0],cold]
            else:
                sources=[cold]*len(ARMS)
                episodes=[]
            check(q[::4],sources)
            got_xg=p.ints(row['exact_groups'])
            got_fg=p.ints(row['func_groups'])
            got_cd=p.ints(row['cdistinct_active'])
            got_be=p.ints(row['bitequal'])
            got_ch=p.ints(row['changed'])
            got_bx=p.ints(row['beyond_exact'])
            got_fc=p.ints(row['forecast_changed'])
            got_fb=p.ints(row['forecast_beyond'])
            assert got_xg==exact_groups and got_fg==func_groups,(t,j,got_xg,exact_groups,got_fg,func_groups)
            assert got_cd==list(map(int,cdistinct)),(t,j,got_cd,cdistinct)
            assert got_be==list(map(int,bitequal)),(t,j,got_be,bitequal)
            assert all(1<=f_<=x_<=4 for f_,x_ in zip(got_fg,got_xg))
            expected_fc=[int(float(q[8*a])!=float(q[8*a+4])) for a in range(4)]
            assert got_fc==expected_fc
            if length:
                expected_fb=[int(abs(float(q[8*a])-exact_truth[a])>1e-7) for a in range(4)]
                for a in range(4):
                    if expected_fb[a]:
                        assert got_fb[a]==1,(t,j,a,q[8*a],exact_truth[a])
            assert all(not b or c for c,b in zip(got_cd,got_bx))
            assert all(not f_ or b for b,f_ in zip(got_bx,got_fb))
            assert all(not f_ or c for c,f_ in zip(got_ch,got_fc))
            for a in range(4):
                if not cdistinct[a] and length and exact_truth[a] is not None:
                    check([float(q[8*a])],[exact_truth[a]])
            if t>=8192:
                for a in range(4):
                    exposure['cdistinct'][a]+=got_cd[a]
                    exposure['beyond'][a]+=got_bx[a]
                    exposure['forecast_beyond'][a]+=got_fb[a]
                    exposure['changed'][a]+=got_fc[a]
                    exposure['func_rows'][a]+=func_groups[a]<4
                    exposure['exact_rows'][a]+=exact_groups[a]<4
                    exposure['bitequal_violations'][a]+=not got_be[a]
            if max(before[1:3])<=0:
                assert q[-12]==q[-8]
            candidates=[state.permission.quote(cold,v) for v in sources]
            check(q[1::4],candidates)
            check([float(row['shadow'])],[shadow])
            assert int(row['admitted'])==admitted
            shadow += candidates[-2]-cold
            admit=not admitted and shadow>=32
            for a,o in enumerate(outer):
                result=o.step(t,cold,candidates[a],admit)
                check(q[4*a+2:4*a+4],[result['live'],result['odds_before']])
                assert result['active_before']==admitted
                if not length or not rank:
                    assert q[4*a+1]==cold
                if not admitted or q[4*a+1]==cold:
                    assert q[4*a+2]==cold
            admitted |= admit
            if length:
                for detail,e in zip(state.details,episodes):
                    detail.observe(coarse,e)
                state.case.observe(*prices[:3])
                state.permission.observe(prices[0],candidates[-2])
            check(p.floats(row['after']),state.vector())
            history=(history+[rank])[-32:]
        assert next(rows,None) is None
    scores={a:o.result() for a,o in zip(ARMS,outer)}
    for a in ARMS:
        for key in ('early','tail','gain'):
            check([saved[a][key]],[scores[a][key]])
    return dict(scores=scores,exposure=exposure,max_error=err,prefix=prefix.hexdigest())


def world(args):
    w,saved=args
    folder=HERE/'data'/f'world{w}'
    tapes,decisions,labels=base.check_source(folder,w)
    table=base.recount(HERE/'memory'/folder.name,tapes,decisions,labels)
    lives={}
    with localcontext() as ctx:
        ctx.prec=50
        for regime in REGIMES:
            path=HERE/'results'/folder.name/(regime+'.tsv.gz')
            lives[regime]=replay(path,(folder/(regime+'.bin')).read_bytes(),table,saved[regime])
            print('verified',w,regime,flush=True)
    assert len({lives[r]['prefix'] for r in REGIMES[:4]})==1
    return dict(world=w,boundaries=[dict(d,truth=y,error=abs(d['cut']-y),midpoint=abs(N-y))
                for d,y in zip(decisions,labels)],lives=lives)


def judge(worlds):
    lookup={(w['world'],r):w['lives'][r] for w in worlds for r in REGIMES}
    mean=lambda xs:math.fsum(xs)/len(xs)
    vals=lambda r,a,k:[lookup[w,r]['scores'][a][k] for w in WORLDS]
    bank_delta={}
    for bank in BANKS:
        bank_delta[bank]=[a-b for a,b in zip(vals('switched','functional_'+bank,'tail'),
                                              vals('switched','ordinary_'+bank,'tail'))]
    flaw_delta=[mean([bank_delta[b][i] for b in BANKS]) for i in range(8)]
    flaw_mean=mean(flaw_delta)
    functional_pass=flaw_mean>1 and sum(x>0 for x in flaw_delta)>=5
    multiplicity_pass=flaw_mean < -1 and sum(x<0 for x in flaw_delta)>=5
    direction='functional' if functional_pass and not multiplicity_pass else (
              'ordinary' if multiplicity_pass and not functional_pass else None)
    sign=1 if direction=='functional' else -1
    breadth=sum(sign*mean(bank_delta[b])>0 for b in BANKS) if direction else 0
    exposed=[sum(lookup[w,'switched']['exposure']['forecast_beyond'])>0 for w in WORLDS]
    broader={str(w):dict(exact=lookup[w,'switched']['exposure']['exact_rows'],
                    functional=lookup[w,'switched']['exposure']['func_rows'],
                    cdistinct=lookup[w,'switched']['exposure']['cdistinct'])
             for w in WORLDS}
    carrier=direction+'_learned' if direction else None
    if carrier:
        tail=[a-b for a,b in zip(vals('switched',carrier,'tail'),vals('switched','coarse','tail'))]
        whole=[a-b for a,b in zip(vals('switched',carrier,'gain'),vals('switched','coarse','gain'))]
        rec_coarse={k:mean(vals('recombined','coarse',k)) for k in ('early','gain')}
        retention={k:mean(vals('recombined',carrier,k))/rec_coarse[k]
                   if rec_coarse[k]>0 else 0 for k in ('early','gain')}
        useful=(mean(tail)>6.72 and sum(x>0 for x in tail)>=5 and mean(whole)>=0 and
                min(retention.values())>=.99 and min(vals('recombined',carrier,'gain'))>0 and
                mean([a-b for a,b in zip(vals('partial',carrier,'tail'),
                                          vals('partial','coarse','tail'))])>=0)
    else:
        tail,whole,retention,useful=[],[],{},False
    conditions=dict(F1=sum(exposed)>=5,F2=functional_pass ^ multiplicity_pass,
                    F3=bool(direction and breadth>=3),F4=useful,F5=False)
    quantities=dict(bank_delta=bank_delta,flaw_delta=flaw_delta,flaw_mean=flaw_mean,
        functional_pass=functional_pass,multiplicity_pass=multiplicity_pass,
        direction=direction,breadth=breadth,exposed=exposed,broader=broader,
        carrier=carrier,carrier_tail=tail,carrier_whole=whole,retention=retention)
    return conditions,quantities


def main():
    assert not (HERE/'VERIFY.json').exists()
    freeze=read(HERE/'FREEZE.json')
    assert freeze['namespace']==NS and freeze['worlds']==list(WORLDS)
    assert freeze['arms']==list(ARMS) and freeze['regimes']==list(REGIMES)
    for name,digest in freeze['files'].items():
        p.check_artifact(ROOT/name,digest)
    for name in ('DATA','MEMORY','RESULTS'):
        for path,digest in read(HERE/(name+'_MANIFEST.json')).items():
            p.check_artifact(HERE/path,digest)
    writer=read(HERE/'RESULT.json')
    assert writer['freeze']==p.digest(HERE/'FREEZE.json')
    saved={w:{x['regime']:x['scores'] for x in writer['lives'] if x['world']==w} for w in WORLDS}
    assert len(writer['lives'])==40 and all(set(x)==set(REGIMES) for x in saved.values())
    with ProcessPoolExecutor(max_workers=4) as pool:
        worlds=list(pool.map(world,saved.items()))
    conditions,quantities=judge(worlds)
    assert writer['conditions']==conditions,(writer['conditions'],conditions)
    def same(a,b):
        if isinstance(a,dict) and isinstance(b,dict):
            return set(a)==set(b) and all(same(a[k],b[k]) for k in a)
        if isinstance(a,list) and isinstance(b,list):
            return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
        if isinstance(a,float) or isinstance(b,float):
            return abs(float(a)-float(b))<=1e-7
        return a==b
    assert same(writer['quantities'],quantities)
    for item in writer['lives']:
        assert item['exposure']==next(w for w in worlds if w['world']==item['world'])['lives'][item['regime']]['exposure']
    conditions['F5']=True
    lives=[life for w in worlds for life in w['lives'].values()]
    scores=[score for life in lives for score in life['scores'].values()]
    receipt=dict(conditions=conditions,material_pass=all(conditions.values()),
        forecasts=len(scores)*N,max_error=max(life['max_error'] for life in lives),
        minimum=min(score['minimum'] for score in scores),
        drawdown=max(score['drawdown'] for score in scores),
        result_sha256=p.digest(HERE/'RESULT.json'))
    print(receipt)
    with (HERE/'VERIFY.json').open('x') as out:
        json.dump(dict(receipt=receipt,quantities=quantities,worlds=worlds),out,
                  indent=2,sort_keys=True,allow_nan=False)
        out.write('\n')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    main()
