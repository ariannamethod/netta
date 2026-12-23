"""Independent Turn43 revocation replay from source histories and sealed counts."""
import csv
from decimal import localcontext
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
T42=HERE.parent/'turn42'
INPUT=Path(os.environ.get('NETTA_T39')
           or '/Users/ataeff/arianna-codex/repos/netta-sol-turn39-20261222/turns/turn39')
WORLD=351
ARMS=('learned','learned_zeroed','mirror','mirror_zeroed','coarse','pooled','cold')
GAP_QUOTE=17.5399854824
spec=importlib.util.spec_from_file_location('reader38_turn43',HERE.parent/'turn38/verify.py')
base=importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
base.HERE=INPUT
base.NS='netta-unique-voice-v1'
p,p33=base.p,base.p33
read=lambda path:json.loads(Path(path).read_bytes())
sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()


class Address(base.Address):
    pass


def vector(state):
    return [state.permission.u,state.case.a,state.case.b]+sum((x.h for x in state.details),[])


def replay(path,raw,table,target,saved):
    states=[Address() for _ in range(25)]
    outer=[p33.SharedOuter() for _ in ARMS]
    shadow=err=0.
    admitted=False
    history=[]
    snapshot=[0.]*4
    local=dict(candidate=[0.]*4,received=[0.]*4)
    other=dict(received=[0.]*4)
    def check(actual,expected):
        nonlocal err
        assert len(actual)==len(expected)
        for x,y in zip(actual,expected):
            diff=abs(float(x)-float(y))
            assert diff<=1e-7,(t,x,y)
            err=max(err,diff)
    with gzip.open(path,'rt') as stream,gzip.open(
            INPUT/f'results/world{WORLD}/switched.tsv.gz','rt') as old_stream:
        rows=csv.DictReader(stream,delimiter='\t')
        old_rows=csv.DictReader(old_stream,delimiter='\t')
        for t,(x,row,old) in enumerate(zip(raw,rows,old_rows,strict=True)):
            if t==8192:
                z=states[target+1]
                assert z.details[0].h==z.details[1].h and z.details[2].h==z.details[3].h
                snapshot=[z.details[0].h[0],z.details[0].h[1],
                          z.details[2].h[0],z.details[2].h[1]]
                z.details[1].h[:2]=[0.,0.]
                z.details[3].h[:2]=[0.,0.]
            assert int(row['t'])==t and int(row['truth'])==x and 0<=float(row['norm'])<=1e-8
            for field in ('t','truth','k','heads','cold_heads','rank','record','shadow','admitted'):
                assert row[field]==old[field],(t,field)
            k=int(row['k'])
            rank=p.bindings(k,p.ints(row['heads']),x,'recipient')
            length,j,counts=p.suffix_match(table,history)
            assert int(row['record'])==j and int(row['rank'])==rank
            state=states[j+1]
            before=p.floats(row['before'])
            check(before,vector(state))
            check(p.floats(row['target_before']),sum((d.h for d in states[target+1].details),[]))
            check(p.floats(row['snapshot']),snapshot)
            assert int(row['copied'])==(t>=8192)
            q=p.floats(row['quotes'])
            assert len(q)==28
            cold=q[-4]
            heads=p.floats(row['cold_heads'])
            assert len(heads)==k and cold<=0
            if rank:
                check([cold],[heads[rank-1]])
            if length:
                prices=[p.source_candidate(cold,heads,rank,v) for v in counts]
                coarse=state.case.source(*prices[:3])
                learned=prices[3:7]
                mirror=prices[7:11]
                episodes=(learned,learned,mirror,mirror)
                sources=[d.source(coarse,e) for d,e in zip(state.details,episodes)]
                sources += [coarse,prices[0],cold]
            else:
                sources=[cold]*len(ARMS)
                episodes=()
            check(q[::4],sources)
            oq=p.floats(old['quotes'])
            check(q[0:4],oq[4:8]); check(q[8:12],oq[12:16]); check(q[16:28],oq[32:44])
            if t<8192:
                assert q[0:4]==q[4:8] and q[8:12]==q[12:16]
            candidates=[state.permission.quote(cold,value) for value in sources]
            check(q[1::4],candidates)
            check([float(row['shadow'])],[shadow])
            assert int(row['admitted'])==admitted
            shadow+=candidates[-2]-cold
            admit=not admitted and shadow>=32
            for a,o in enumerate(outer):
                result=o.step(t,cold,candidates[a],admit)
                check(q[4*a+2:4*a+4],[result['live'],result['odds_before']])
                assert result['active_before']==admitted
                if not length or not rank:
                    assert q[4*a+1]==cold
                if not admitted or q[4*a+1]==cold:
                    assert q[4*a+2]==cold
            if t>=8192:
                for slot,delta,received_delta in ((1,q[5]-q[1],q[6]-q[2]),
                                                  (3,q[13]-q[9],q[14]-q[10])):
                    if j==target:
                        local['candidate'][slot]+=delta
                        local['received'][slot]+=received_delta
                    else:
                        other['received'][slot]+=received_delta
            admitted|=admit
            if length:
                for detail,e in zip(state.details,episodes):
                    detail.observe(coarse,e)
                state.case.observe(*prices[:3])
                state.permission.observe(prices[0],candidates[-2])
            check(p.floats(row['after']),vector(state))
            check(p.floats(row['target_after']),sum((d.h for d in states[target+1].details),[]))
            history=(history+[rank])[-32:]
        assert t==len(raw)-1
    scores={a:o.result() for a,o in zip(ARMS,outer)}
    for arm in ARMS:
        check([saved[arm]],[scores[arm]['tail']])
    return dict(scores=scores,snapshot=list(map(float,snapshot)),local=local,other=other,
                max_error=err)


def main():
    assert not (HERE/'VERIFY.json').exists()
    frozen=read(HERE/'FREEZE.json')
    for name,digest in frozen['files'].items():
        assert sha(HERE/name)==digest,name
    for name,digest in frozen['siblings'].items():
        assert sha(ROOT/name)==digest,name
    for name,digest in frozen['inputs'].items():
        assert sha(name)==digest,name
    tl,tm=frozen['transfers']
    assert [tl,tm]==read(T42/'VERIFY.json')['transferred']
    snapshot_quote=frozen['snapshot_quote']
    assert snapshot_quote==read(T42/'RESULT.json')['switch_state']['snapshot']
    result=read(HERE/'RESULT.json')
    assert result['freeze']==sha(HERE/'FREEZE.json')
    trace=HERE/'.replay/trace.tsv.gz'
    assert result['trace']==sha(trace)
    folder=INPUT/f'data/world{WORLD}'
    tapes,decisions,labels=base.check_source(folder,WORLD)
    table=base.recount(INPUT/f'memory/world{WORLD}',tapes,decisions,labels)
    assert table[(0,)][0]==frozen['target']==1
    with localcontext() as ctx:
        ctx.prec=50
        replayed=replay(trace,(folder/'switched.bin').read_bytes(),table,frozen['target'],result['tail'])
    tail=[replayed['scores'][a]['tail'] for a in ARMS]
    gap=tail[2]-tail[0]
    zg=tail[1]-tail[0]
    zl=tail[2]-tail[3]
    conditions=dict(R1=abs(gap-GAP_QUOTE)<=1e-7 and replayed['snapshot']==read(T42/'VERIFY.json')['snapshot'],
                    R2=zg>=tl-1,R3=zg<=1,R4=abs(zl-tm)<=1,R5=True)
    assert result['conditions']==dict(conditions,R5=False)
    ordered=[conditions['R2'],conditions['R3']]
    material=conditions['R1'] and ordered.count(True)==1 and conditions['R4'] and conditions['R5']
    receipt=dict(conditions=conditions,material_pass=material,tail=dict(zip(ARMS,tail)),
        gap=gap,zero_gain_learned=zg,zero_loss_mirror=zl,
        revocation_fraction=zg/tl,reciprocal_fraction=zl/tm,transfers=[tl,tm],
        forecasts=len(ARMS)*16384,max_error=replayed['max_error'],
        minimum=min(x['minimum'] for x in replayed['scores'].values()),
        drawdown=max(x['drawdown'] for x in replayed['scores'].values()),
        snapshot=replayed['snapshot'],local=replayed['local'],other=replayed['other'],
        result_sha256=sha(HERE/'RESULT.json'))
    with (HERE/'VERIFY.json').open('x') as out:
        json.dump(receipt,out,indent=2,sort_keys=True,allow_nan=False)
        out.write('\n')
    print(json.dumps(receipt,sort_keys=True))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    main()
