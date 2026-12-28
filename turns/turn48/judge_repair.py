"""Bounded writer repair: judge the completed batch when an event list is empty."""
import csv
import gzip
from inputs import HERE, REGIMES, check, read, save, sha

WIDTH = 10

def receipt(mask,regime):
    trace = HERE/f'.replay/{mask}-{regime}.tsv.gz'
    gain = [0.]*7
    alarms = [[],[]]
    origins = [[-1,-1],[-1,-1]]
    max_shared = [[0.,0.],[0.,0.]]
    identical = [True,True]
    with gzip.open(trace,'rt') as f:
        for t,row in enumerate(csv.DictReader(f,delimiter='\t')):
            assert int(row['t'])==t
            quotes = row['quotes'].split(',')
            detector = list(map(float,row['detector'].split(',')))
            assert len(detector)==4*WIDTH
            for i in range(2):
                j = i*8
                identical[i] &= quotes[j:j+4]==quotes[j+4:j+8]
                for e in range(2):
                    k = (2*i+e)*WIDTH
                    origin = int(detector[k+9])
                    if origin >= 0:
                        assert origins[i][e] in (-1,origin)
                        origins[i][e] = origin
                    max_shared[i][e] = max(max_shared[i][e],detector[k+7])
                    if int(detector[k+8]): alarms[i].append([t,e])
            q = list(map(float,quotes[2::4]))
            for i,x in enumerate(q): gain[i]+=x-q[-1]
            if t==8191: prefix = gain.copy()
    assert t==16383
    return dict(mask=mask,regime=regime,trace=sha(trace),alarms=alarms,
                origins=origins,max_shared=max_shared,identical=identical,
                whole=gain,tail=[a-b for a,b in zip(gain,prefix)])

def judge(rows):
    reference = read(HERE.parent/'turn47/VERIFY.json')['gains']
    d1 = all(r['alarms']==[[],[]] and all(r['identical'])
             for r in rows if r['regime']=='recombined')
    d2 = True
    learned = []
    mirror = []
    deltas = [None]*8
    for r in rows:
        if r['regime']!='switched': continue
        for i in range(2):
            mask = r['mask']+i
            event = r['alarms'][i]
            origin = r['origins'][i][0]
            event_ok = len(event)==1 and event[0][0]>=8192 and event[0][1]==0
            d2 &= event_ok and origin>=0 and (not event or origin<event[0][0])
            delta = r['tail'][2*i+1]-r['tail'][2*i]
            deltas[mask] = delta
            (learned if mask%2==0 else mirror).append((mask,delta,reference[mask]))
    d3 = all(got>=old-1 for _,got,old in learned) and all(got>old for _,got,old in mirror)
    return dict(D1=bool(d1),D2=bool(d2),D3=bool(d3),deltas=deltas,
                learned=learned,mirror=mirror)

if __name__=='__main__':
    assert __debug__
    digest = check()
    rows = [receipt(m,r) for m in range(0,8,2) for r in REGIMES]
    gates = judge(rows)
    save('RESULT.json',dict(freeze=digest,lives=rows,gates=gates,
                            repair='empty-event-list writer judgment only',
                            repair_sha256=sha(HERE/'judge_repair.py'),
                            writer_pass=all(gates[k] for k in ('D1','D2','D3'))))
