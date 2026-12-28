"""Run the frozen dual-impression law on Turn47's eight reciprocal archives."""
from concurrent.futures import ThreadPoolExecutor
import csv
import gzip
import subprocess
import sys
from inputs import HERE, REGIMES, SRC, CUBE, NAMES, read, save, sha, inventory, check

WIDTH = 10

def run(job):
    mask,regime = job
    folder = CUBE/f'351-{mask//4}'
    banks = [folder/(NAMES[m%4]+'.bin') for m in (mask,mask+1)]
    left,right = (p.read_bytes() for p in banks)
    assert len(left)==len(right)==1584 and left!=right
    assert left[:208]==right[:208] and left[236:]==right[236:]
    exe = [HERE/'episode',folder/'pooled.bin',folder/'coarse.bin',*banks,'1']
    trace = HERE/f'.replay/{mask}-{regime}.tsv.gz'
    with (SRC/f'data/world351/{regime}.bin').open('rb') as inp,trace.open('xb') as out, \
         gzip.GzipFile(filename='',mode='wb',fileobj=out,compresslevel=2,mtime=0) as gz, \
         subprocess.Popen(exe,stdin=inp,stdout=subprocess.PIPE) as proc:
        while block:=proc.stdout.read(1<<20):
            gz.write(block)
        assert proc.wait()==0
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
    print(mask,regime,'recorded',flush=True)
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
            d2 &= len(event)==1 and event[0][0]>=8192 and event[0][1]==0
            d2 &= 0<=origin<event[0][0]
            delta = r['tail'][2*i+1]-r['tail'][2*i]
            deltas[mask] = delta
            (learned if mask%2==0 else mirror).append((mask,delta,reference[mask]))
    d3 = all(got>=old-1 for _,got,old in learned) and all(got>old for _,got,old in mirror)
    return dict(D1=bool(d1),D2=bool(d2),D3=bool(d3),deltas=deltas,
                learned=learned,mirror=mirror)

if __name__=='__main__':
    if not __debug__: raise RuntimeError('assertions required')
    if sys.argv[1:]==['freeze']:
        assert all(not (HERE/name).exists() for name in ('.replay','FREEZE.json','RESULT.json','VERIFY.json'))
        save('FREEZE.json',inventory())
    elif sys.argv[1:]==['run']:
        digest = check()
        (HERE/'.replay').mkdir()
        with ThreadPoolExecutor(max_workers=4) as pool:
            rows = list(pool.map(run,[(m,r) for m in range(0,8,2) for r in REGIMES]))
        gates = judge(rows)
        save('RESULT.json',dict(freeze=digest,lives=rows,gates=gates,
                                writer_pass=all(gates[k] for k in ('D1','D2','D3'))))
    else:
        raise SystemExit('use freeze or run')
