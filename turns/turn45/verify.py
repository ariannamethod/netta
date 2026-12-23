"""Replay from source counts. Reader never imports the writer."""
from concurrent.futures import ProcessPoolExecutor
import csv
from decimal import localcontext
import gzip
import hashlib
import importlib.util
from inputs import HERE, REGIMES, BANKS, check, read, save, sha, source

spec = importlib.util.spec_from_file_location('r38',HERE.parent/'turn38/verify.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
p = base.p

def replay(saved,table,src):
    w,regime = saved['world'],saved['regime']
    target = table[(0,)][0] if (0,) in table else -1
    assert target==saved['target']
    trace = HERE/f'.replay/{w}-{regime}.tsv.gz'
    assert sha(trace)==saved['trace']
    raw = (src/f'data/world{w}/{regime}.bin').read_bytes()
    assert len(raw)==16384
    original = src/f'results/world{w}/{regime}.tsv.gz'
    states = [base.Address() for _ in range(25)]
    outer = [base.p33.SharedOuter() for _ in range(7)]
    admitted = False
    history = []
    alarms = [[],[]]
    debt = [[0.,0.],[0.,0.]]
    local,carry = [0.,0.],[0.,0.]
    prefix = hashlib.sha256()
    shadow = err = 0.
    visits = 0
    def close(actual,expected):
        nonlocal err
        for x,y in zip(actual,expected,strict=True):
            diff = abs(float(x)-float(y))
            assert diff<=1e-7,(trace,t,x,y)
            err = max(err,diff)
    with gzip.open(trace,'rt') as f,gzip.open(original,'rt') as g:
        rows = csv.DictReader(f,delimiter='\t')
        old = csv.DictReader(g,delimiter='\t')
        for t,(x,r,o) in enumerate(zip(raw,rows,old,strict=True)):
            if t<8192:
                prefix.update(('\t'.join(r.values())+'\n').encode())
            assert int(r['t'])==t and int(r['truth'])==x and 0<=float(r['norm'])<=1e-8
            for field in ('t','truth','heads','cold_heads','rank','k','record','shadow','admitted'):
                assert r[field]==o[field],(w,t,field)
            k = int(r['k'])
            rank = p.bindings(k,p.ints(r['heads']),x,'recipient')
            length,j,counts = p.suffix_match(table,history)
            assert j==int(r['record']) and rank==int(r['rank'])
            visit = j>=0 and j==target
            visits += visit
            s = states[j+1]
            before = p.floats(r['before'])
            close(before,s.vector())
            q,oq = p.floats(r['quotes']),p.floats(o['quotes'])
            assert len(q)==28 and len(oq)==44
            assert q[:4]==oq[4:8] and q[8:12]==oq[12:16] and q[16:]==oq[32:]
            cold = q[-4]
            heads = p.floats(r['cold_heads'])
            assert len(heads)==k and cold<=0
            if rank:
                close([cold],[heads[rank-1]])
            if length:
                price = [p.source_candidate(cold,heads,rank,c) for c in counts]
                coarse = s.case.source(*price[:3])
                episodes = [price[3:7]]*2+[price[7:11]]*2
                prices = [d.source(coarse,e) for d,e in zip(s.details,episodes)]
                prices += [coarse,price[0],cold]
                for a in range(4):
                    if max(before[3+4*a:7+4*a])<=0:
                        assert q[4*a]==q[16]
            else:
                prices = [cold]*7
            close(q[::4],prices)
            candidates = [s.permission.quote(cold,xp) for xp in prices]
            close(q[1::4],candidates)
            close([float(r['shadow'])],[shadow])
            assert admitted==int(r['admitted'])
            shadow += candidates[-2]-cold
            admit = not admitted and shadow>=32
            for a,track in enumerate(outer):
                val = track.step(t,cold,candidates[a],admit)
                close(q[4*a+2:4*a+4],[val['live'],val['odds_before']])
                assert val['active_before']==admitted
                if not rank or not length:
                    assert q[4*a+1]==cold
                if not admitted or q[4*a+1]==cold:
                    assert q[4*a+2]==cold
            admitted |= admit
            detector = p.floats(r['detector'])
            assert len(detector)==16
            chosen = [-1,-1]
            for i,a in enumerate((1,3)):
                b = 4*a
                if not alarms[i]:
                    assert q[b:b+4]==q[b-4:b]
                if not visit:
                    assert q[b:b+2]==q[b-4:b-2]
                if t>=8192:
                    (local if visit else carry)[i]+=q[b+2]-q[b-2]
                detail = s.details[a]
                prior = debt[i].copy()
                alternatives = []
                for e in range(2):
                    alt = candidates[a]
                    if visit:
                        muted = base.reader.SelWealth()
                        muted.h[:] = detail.h[:]
                        muted.h[e] = 0
                        alt = s.permission.quote(cold,muted.source(coarse,episodes[a]))
                        debt[i][e] = max(0.,prior[e]+alt-candidates[a]) if detail.h[e]>0 else 0.
                    alternatives.append(alt)
                if debt[i][0]>=2 or debt[i][1]>=2:
                    chosen[i] = 0 if debt[i][0]>=debt[i][1] else 1
                for e in range(2):
                    k = 8*i+4*e
                    close(detector[k:k+3],[alternatives[e],prior[e],debt[i][e]])
                    assert detector[k+3]==int(chosen[i]==e),(w,t,i,e,debt[i])
                if chosen[i]>=0:
                    assert visit and detail.h[chosen[i]]>0
                    alarms[i].append([t,chosen[i]])
            if length:
                for a,(detail,e) in enumerate(zip(s.details,episodes)):
                    detail.observe(coarse,e)
                    if a in (1,3) and chosen[a//2]>=0:
                        detail.h[chosen[a//2]] = 0
                        debt[a//2][:] = [0.,0.]
                s.case.observe(*price[:3])
                s.permission.observe(price[0],candidates[-2])
            close(p.floats(r['after']),s.vector())
            history = (history+[rank])[-32:]
    assert alarms==saved['alarms']
    scores = [o.result() for o in outer]
    changes = {}
    for label,key in [('whole','gain'),('tail','tail')]:
        seq = [s[key] for s in scores]
        close(saved[label],seq)
        changes[label] = [seq[i+1]-seq[i] for i in (0,2)]
    close(changes['tail'],[a+b for a,b in zip(local,carry)])
    return dict(world=w,regime=regime,key_index=target,visits=visits,alarms=alarms,
        prefix=prefix.hexdigest(),max_error=err,minimum=min(s['minimum'] for s in scores),
        drawdown=max(s['drawdown'] for s in scores),local=local,carry=carry,**changes)

def world(args):
    w,rows = args
    src = source(w)
    base.HERE = src
    base.NS = 'netta-unique-voice-v1' if w<352 else 'netta-functional-voice-v1'
    table = base.recount(src/f'memory/world{w}',*base.check_source(src/f'data/world{w}',w))
    assert [(r['world'],r['regime']) for r in rows]==[(w,'recombined'),(w,'switched')]
    with localcontext() as ctx:
        ctx.prec = 50
        pair = [replay(r,table,src) for r in rows]
    assert pair[0]['prefix']==pair[1]['prefix']
    print(w,'verified',flush=True)
    return pair

def main():
    writer = read(HERE/'RESULT.json')
    assert writer['freeze']==check() and len(writer['lives'])==32
    with ProcessPoolExecutor(max_workers=4) as pool:
        pairs = list(pool.map(world,[(344+i,writer['lives'][2*i:2*i+2]) for i in range(16)]))
    rows = [r for pair in pairs for r in pair]
    controls = [c for c,s in pairs if c['key_index']!=-1]
    assert [r['world'] for r in controls]==[348,349,351,352]
    target = next(s for c,s in pairs if s['world']==351)
    changed = next(s for c,s in pairs if s['world']==349)
    reference = read(HERE.parent/'turn43/VERIFY.json')['tail']
    previous = read(HERE.parent/'turn44/VERIFY.json')['lives']
    old = {(r['world'],r['regime']):r for r in previous}
    gates = {}
    for i,bank in enumerate(BANKS):
        gain = reference[bank+'_zeroed']-reference[bank]
        events = target['alarms'][i]
        post = [event for event in events if event[0]>=8192]
        control_ok = True
        for row in controls:
            prior = old[(row['world'],'recombined')]
            control_ok &= len(row['alarms'][i])<=len(prior['alarms'][i])
            control_ok &= row['whole'][i]>=prior['whole'][i]-1e-7
        gates[bank] = dict(T1=bool(post) and post[0][0] in range(8192,8485) and
                len({event[0] for event in events})==len(events) and
                all(event[1] in (0,1) for event in events),
            T2=target['tail'][i]/gain>0.5 and target['whole'][i]>0,
            T3=bool(control_ok),
            T4=changed['whole'][i]>=-1)
    assert gates==writer['gates']
    receipt = dict(gates=gates,T5=True,material_pass=all(all(g.values()) for g in gates.values()),
        forecasts=len(rows)*7*16384,max_error=max(r['max_error'] for r in rows),
        minimum=min(r['minimum'] for r in rows),drawdown=max(r['drawdown'] for r in rows),
        result_sha256=sha(HERE/'RESULT.json'),lives=rows)
    print({k:v for k,v in receipt.items() if k!='lives'})
    save('VERIFY.json',receipt)

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    main()
