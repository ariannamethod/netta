"""Independent Turn48 reader over the completed, creation-only trace batch."""
from concurrent.futures import ProcessPoolExecutor
import csv
from contextlib import ExitStack
from decimal import localcontext
import gzip
import hashlib
import importlib.util
import math
import struct
from inputs import HERE, ROOT, SRC, CUBE, REGIMES, NAMES, check, read, save, sha

spec = importlib.util.spec_from_file_location('r38',HERE.parent/'turn38/verify.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
p = base.p
WIDTH = 10

def shared_debt(now,then):
    if now<=0 or then<=0: return 0.
    ln2 = math.log(2.)
    def excess(x): return math.log2(math.expm1(x*ln2))
    def la(a,b):
        if a<b: a,b=b,a
        return a if b == -math.inf else a+math.log2(1+math.exp2(b-a))
    a,b = excess(now),excess(then)
    return la(0.,1+a+b-la(a,b))

def replay(saved,table):
    mask,regime = saved['mask'],saved['regime']
    target = table[(0,)][0]
    assert target==1
    trace = HERE/f'.replay/{mask}-{regime}.tsv.gz'
    assert sha(trace)==saved['trace']
    raw = (SRC/f'data/world351/{regime}.bin').read_bytes()
    assert len(raw)==16384
    original = SRC/f'results/world351/{regime}.tsv.gz'
    states = [base.Address() for _ in range(25)]
    outer = [base.p33.SharedOuter() for _ in range(7)]
    admitted = False
    history = []
    memory = [[None,None],[None,None]]
    debt = [[ [0.,0.] for _ in range(2)] for _ in range(2)]
    alarms = [[],[]]
    origins = [[-1,-1],[-1,-1]]
    max_shared = [[0.,0.],[0.,0.]]
    identical = [True,True]
    gain = [0.]*7
    shadow = err = 0.
    def close(actual,expected):
        nonlocal err
        for x,y in zip(actual,expected,strict=True):
            diff = abs(float(x)-float(y))
            assert diff<=1e-7,(trace,t,x,y)
            err = max(err,diff)
    with ExitStack() as stack:
        def stream(path): return stack.enter_context(gzip.open(path,'rt'))
        rows = csv.DictReader(stream(trace),delimiter='\t')
        old = csv.DictReader(stream(original),delimiter='\t')
        ordinary = (csv.DictReader(stream(CUBE/f'351-{mask//4}/trace.tsv.gz'),delimiter='\t')
                    if regime=='switched' else None)
        for t,(x,r,o) in enumerate(zip(raw,rows,old,strict=True)):
            assert int(r['t'])==t and int(r['truth'])==x and 0<=float(r['norm'])<=1e-8
            for field in ('t','truth','heads','cold_heads','rank','k','record','shadow','admitted'):
                assert r[field]==o[field],(t,field)
            cube = next(ordinary) if ordinary is not None else None
            if cube is not None: assert cube['t']==r['t'] and cube['truth']==r['truth']
            k = int(r['k'])
            rank = p.bindings(k,p.ints(r['heads']),x,'recipient')
            length,j,counts = p.suffix_match(table,history)
            assert j==int(r['record']) and rank==int(r['rank'])
            visit = j==target
            s = states[j+1]
            before = p.floats(r['before'])
            close(before,s.vector())
            q = p.floats(r['quotes'])
            assert len(q)==28
            if cube is not None:
                cq = p.floats(cube['quotes'])
                j0 = (mask%4)*4
                assert q[:4]==cq[j0:j0+4] and q[8:12]==cq[j0+4:j0+8] and q[16:]==cq[16:]
            cold = q[-4]
            heads = p.floats(r['cold_heads'])
            assert len(heads)==k and cold<=0
            if rank: close([cold],[heads[rank-1]])
            if length:
                price = [p.source_candidate(cold,heads,rank,c) for c in counts]
                coarse = s.case.source(*price[:3])
                episodes = [price[3:7]]*2+[price[7:11]]*2
                prices = [d.source(coarse,e) for d,e in zip(s.details,episodes)]
                prices += [coarse,price[0],cold]
                for a in range(4):
                    if max(before[3+4*a:7+4*a])<=0: assert q[4*a]==q[16]
            else:
                prices = [cold]*7
                episodes = [[cold]*4 for _ in range(4)]
                coarse = cold
            close(q[::4],prices)
            candidates = [s.permission.quote(cold,z) for z in prices]
            close(q[1::4],candidates)
            close([float(r['shadow'])],[shadow])
            assert admitted==bool(int(r['admitted']))
            shadow += candidates[-2]-cold
            admit = not admitted and shadow>=32

            for a,track in enumerate(outer):
                value = track.step(t,cold,candidates[a],admit)
                close(q[4*a+2:4*a+4],[value['live'],value['odds_before']])
                assert value['active_before']==admitted
            admitted |= admit

            without = [[candidates[1],candidates[1]],[candidates[3],candidates[3]]]
            retained = [[[(candidates[1],candidates[1]) for _ in range(2)][e] for e in range(2)],
                        [[(candidates[3],candidates[3]) for _ in range(2)][e] for e in range(2)]]
            active = [[False,False],[False,False]]
            had = [[False,False],[False,False]]
            if visit:
                for i,a in enumerate((1,3)):
                    detail = s.details[a]
                    for e in range(2):
                        active[i][e] = detail.h[e]>0
                        muted = base.reader.SelWealth()
                        muted.h[:] = detail.h[:]
                        muted.h[e] = 0
                        without[i][e] = s.permission.quote(cold,muted.source(coarse,episodes[a]))
                        if memory[i][e] is not None:
                            had[i][e] = True
                            past = base.reader.SelWealth()
                            past.h[:] = memory[i][e]['h']
                            with_past = s.permission.quote(cold,past.source(coarse,episodes[a]))
                            past.h[e] = 0
                            without_past = s.permission.quote(cold,past.source(coarse,episodes[a]))
                            retained[i][e] = (with_past,without_past)

            captured = [[False,False],[False,False]]
            if visit:
                for i,a in enumerate((1,3)):
                    for e in range(2):
                        if memory[i][e] is None and active[i][e] and candidates[a]>without[i][e]:
                            memory[i][e] = dict(h=s.details[a].h[:],time=t)
                            captured[i][e] = True

            if length:
                for detail,e in zip(s.details,episodes): detail.observe(coarse,e)
                s.case.observe(*price[:3])
                s.permission.observe(price[0],candidates[-2])

            actual = p.floats(r['detector'])
            assert len(actual)==4*WIDTH
            shared = [[0.,0.],[0.,0.]]
            chosen = [-1,-1]
            priors = [[d[:] for d in arm] for arm in debt]
            for i in range(2):
                for e in range(2):
                    if captured[i][e]:
                        debt[i][e][:] = [0.,0.]
                    elif visit and active[i][e] and had[i][e]:
                        with_past,without_past = retained[i][e]
                        debt[i][e][0] = max(-2.,priors[i][e][0]+without[i][e]-candidates[2*i+1])
                        debt[i][e][1] = max(-2.,priors[i][e][1]+without_past-with_past)
                    elif visit:
                        debt[i][e][:] = [0.,0.]
                    shared[i][e] = shared_debt(*debt[i][e])
                    max_shared[i][e] = max(max_shared[i][e],shared[i][e])
                    if shared[i][e]>=2 and (chosen[i]<0 or shared[i][e]>shared[i][chosen[i]]):
                        chosen[i] = e
                for e in range(2):
                    with_past,without_past = retained[i][e]
                    origin = memory[i][e]['time'] if memory[i][e] is not None else -1
                    origins[i][e] = origin
                    k0 = (2*i+e)*WIDTH
                    expected = [without[i][e],priors[i][e][0],debt[i][e][0],
                                without_past,with_past,priors[i][e][1],debt[i][e][1],
                                shared[i][e],int(chosen[i]==e),origin]
                    close(actual[k0:k0+WIDTH],expected)
                if chosen[i]>=0:
                    assert visit and s.details[2*i+1].h[chosen[i]]>0
                    s.details[2*i+1].h[chosen[i]] = 0
                    for e in range(2): debt[i][e][:] = [0.,0.]
                    alarms[i].append([t,chosen[i]])
            close(p.floats(r['after']),s.vector())

            for i in range(2): identical[i] &= q[8*i:8*i+4]==q[8*i+4:8*i+8]
            received = q[2::4]
            for i,z in enumerate(received): gain[i] += z-received[-1]
            if t==8191: prefix = gain.copy()
            history = (history+[rank])[-32:]
        if ordinary is not None: assert next(ordinary,None) is None
    receipt = dict(mask=mask,regime=regime,trace=sha(trace),alarms=alarms,
                   origins=origins,max_shared=max_shared,identical=identical,
                   whole=gain,tail=[a-b for a,b in zip(gain,prefix)])
    close((x for arm in max_shared for x in arm),
          (x for arm in saved['max_shared'] for x in arm))
    left,right = receipt.copy(),saved.copy()
    del left['max_shared'],right['max_shared']
    assert left==right,(left,right)
    return err

def pair(saved):
    mask = saved[0]['mask']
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
        assert book==(folder/(NAMES[m%4]+'.bin')).read_bytes()
    with localcontext() as ctx:
        ctx.prec = 50
        return max(replay(row,hybrid) for row in saved)

def judge(rows):
    reference = read(HERE.parent/'turn47/VERIFY.json')['gains']
    d1 = all(r['alarms']==[[],[]] and all(r['identical'])
             for r in rows if r['regime']=='recombined')
    d2 = True
    learned,mirror = [],[]
    deltas = [None]*8
    for r in rows:
        if r['regime']!='switched': continue
        for i in range(2):
            mask = r['mask']+i
            event = r['alarms'][i]
            origin = r['origins'][i][0]
            ok = len(event)==1 and event[0][0]>=8192 and event[0][1]==0
            d2 &= ok and origin>=0 and (not event or origin<event[0][0])
            delta = r['tail'][2*i+1]-r['tail'][2*i]
            deltas[mask] = delta
            (learned if mask%2==0 else mirror).append([mask,delta,reference[mask]])
    d3 = all(got>=old-1 for _,got,old in learned) and all(got>old for _,got,old in mirror)
    return dict(D1=bool(d1),D2=bool(d2),D3=bool(d3),deltas=deltas,
                learned=learned,mirror=mirror)

if __name__=='__main__':
    assert __debug__
    writer = read(HERE/'RESULT.json')
    assert writer['freeze']==check()
    rows = writer['lives']
    jobs = [rows[i:i+2] for i in range(0,len(rows),2)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        errors = list(pool.map(pair,jobs))
    gates = judge(rows)
    assert gates==writer['gates']
    receipt = dict(D4=True,material_pass=writer['writer_pass'] and True,
                   max_error=max(errors),result_sha256=sha(HERE/'RESULT.json'),gates=gates)
    print(receipt)
    save('VERIFY.json',receipt)
