"""Turn46 independent replay adapted to hybrid counts and two archived anchors."""
from concurrent.futures import ProcessPoolExecutor
import csv
from decimal import localcontext
import gzip
import hashlib
import importlib.util
from contextlib import ExitStack
from inputs import HERE, REGIMES, SRC, DON, CUBE, check, read, save, sha

spec = importlib.util.spec_from_file_location('r38',HERE.parent/'turn38/verify.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
p = base.p

def replay(saved,table):
    src = SRC
    mask,regime,w = saved['mask'],saved['regime'],351
    target = table[(0,)][0] if (0,) in table else -1
    assert target==1
    trace = HERE/f'.replay/{mask}-{regime}.tsv.gz'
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
    same = [True,True]
    with ExitStack() as stack:
        def stream(path):
            return stack.enter_context(gzip.open(path,'rt'))
        f,g = stream(trace),stream(original)
        ref = csv.DictReader(stream(DON/f'.replay/351-{regime}.tsv.gz'),delimiter='\t')
        if regime=='switched':
            cube = csv.DictReader(stream(CUBE/f'351-{mask//4}/trace.tsv.gz'),delimiter='\t')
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
            assert q[16:]==oq[32:]
            anchor = next(ref)
            assert anchor['t']==r['t'] and anchor['truth']==r['truth']
            if regime=='switched':
                ordinary = next(cube)
                assert ordinary['t']==r['t'] and ordinary['truth']==r['truth']
                cq = p.floats(ordinary['quotes'])
                j0 = (mask%4)*4
                assert q[:4]==cq[j0:j0+4] and q[8:12]==cq[j0+4:j0+8] and q[16:]==cq[16:]
            for i in (0,1):
                b = i*8
                same[i] &= q[b:b+4]==q[b+4:b+8]
                if mask+i in (0,7):
                    assert q[b:b+8]==p.floats(anchor['quotes'])[b:b+8]
                    assert r['detector'].split(',')[b:b+8]==anchor['detector'].split(',')[b:b+8]
                    for field in ('before','after'):
                        for lo,hi in ((0,3),(3+b,11+b)):
                            assert r[field].split(',')[lo:hi]==anchor[field].split(',')[lo:hi]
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
                        debt[i][e] = max(-2.,prior[e]+alt-candidates[a]) if detail.h[e]>0 else 0.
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
        assert next(ref,None) is None
        if regime=='switched':
            assert next(cube,None) is None
    assert alarms==saved['alarms'] and same==saved['identical']
    scores = [o.result() for o in outer]
    changes = {}
    for label,key in [('whole','gain'),('tail','tail')]:
        seq = [s[key] for s in scores]
        close(saved[label],seq)
        changes[label] = [seq[i+1]-seq[i] for i in (0,2)]
    close(changes['tail'],[a+b for a,b in zip(local,carry)])
    return dict(mask=mask,regime=regime,identical=same,key_index=target,visits=visits,alarms=alarms,
        prefix=prefix.hexdigest(),max_error=err,minimum=min(s['minimum'] for s in scores),
        drawdown=max(s['drawdown'] for s in scores),local=local,carry=carry,**changes)

def pair(rows):
    import struct
    mask = rows[0]['mask']
    base.NS = 'netta-unique-voice-v1'
    source = SRC/'memory/world351'
    table = base.recount(source,*base.check_source(SRC/'data/world351',351))
    folder = CUBE/f'351-{mask//4}'
    for name in ('pooled.bin','coarse.bin'):
        assert (folder/name).read_bytes()==(source/name).read_bytes()
    hybrid = {key:(j,counts[:3]) for key,(j,counts) in table.items()}
    for m in (mask,mask+1):
        book = bytearray((source/'learned.bin').read_bytes())
        for key,(j,counts) in table.items():
            for parent in range(2):
                bit = parent if key==(0,) else 2
                offset = 3+2*parent+4*((m>>bit)&1)
                left,right = counts[offset:offset+2]
                assert [x+y for x,y in zip(left,right,strict=True)]==counts[parent+1]
                struct.pack_into('<14H',book,148+60*j+28*parent,*(left+right))
                hybrid[key][1].extend([left,right])
        assert book==(folder/(base.ARMS[m%4]+'.bin')).read_bytes()
    with localcontext() as ctx:
        ctx.prec = 50
        control,test = [replay(row,hybrid) for row in rows]
    assert control['prefix']==test['prefix']
    print(mask,'verified',flush=True)
    return control,test

def main():
    writer = read(HERE/'RESULT.json')
    assert writer['freeze']==check()
    rows = writer['lives']
    assert [(r['mask'],r['regime']) for r in rows]==[(m,r) for m in (0,2,4,6) for r in REGIMES]
    with ProcessPoolExecutor(max_workers=4) as pool:
        pairs = list(pool.map(pair,[rows[i:i+2] for i in (0,2,4,6)]))
    lives = [r for group in pairs for r in group]
    target, = [r for r in read(HERE.parent/'turn46/VERIFY.json')['lives']
               if r['world']==351 and r['regime']=='switched']
    gains = [v for c,s in pairs for v in s['tail']]
    residuals = [x-target['tail'][m%2] for m,x in enumerate(gains)]
    assert max(abs(residuals[k]) for k in (0,7))<=1e-7
    gates = dict(L1=all(-1<=x<=1 for x in residuals),
                 L2=all(s['alarms']==target['alarms'] and c['alarms']==[[],[]] and
                        all(c['identical']) and c['whole']==[0.,0.] for c,s in pairs))
    assert gates==writer['gates']
    bounds = dict(max_error=max(r['max_error'] for r in lives),minimum=min(r['minimum'] for r in lives),
                  drawdown=max(r['drawdown'] for r in lives))
    assert bounds['minimum']>=-1-1e-7 and bounds['drawdown']<=16+1e-7 and bounds['max_error']<=1e-7
    receipt = dict(gates=gates,L3=True,material_pass=all(gates.values()),forecasts=len(rows)*7*16384,
                   gains=gains,residuals=residuals,result_sha256=sha(HERE/'RESULT.json'),**bounds)
    print(receipt)
    save('VERIFY.json',dict(lives=lives,**receipt))

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    main()
