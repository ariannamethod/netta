"""Pair masks differing only in the 28 bytes of the first sibling pair."""
from concurrent.futures import ThreadPoolExecutor
import csv, gzip, subprocess, sys
from inputs import HERE, REGIMES, SRC, DON, CUBE, NAMES, read, save, sha, inventory, check

def run(job):
    mask,regime = job
    folder = CUBE/f'351-{mask//4}'
    banks = [folder/(NAMES[m%4]+'.bin') for m in (mask,mask+1)]
    left,right = (p.read_bytes() for p in banks)
    assert len(left)==len(right)==1584 and left!=right
    assert left[:208]==right[:208] and left[236:]==right[236:]
    exe = [DON/'episode',folder/'pooled.bin',folder/'coarse.bin',*banks,'1']
    trace = HERE/f'.replay/{mask}-{regime}.tsv.gz'
    with (SRC/f'data/world351/{regime}.bin').open('rb') as inp,trace.open('xb') as out, \
         gzip.GzipFile(filename='',mode='wb',fileobj=out,compresslevel=2,mtime=0) as gz, \
         subprocess.Popen(exe,stdin=inp,stdout=subprocess.PIPE) as proc:
        while block:=proc.stdout.read(1<<20):
            gz.write(block)
        assert proc.wait()==0
    gain = [0.]*7
    alarms = [[],[]]
    identical = [True,True]
    with gzip.open(trace,'rt') as f:
        for t,row in enumerate(csv.DictReader(f,delimiter='\t')):
            assert int(row['t'])==t
            quotes = row['quotes'].split(',')
            for i in range(2):
                j = i*8
                identical[i] &= quotes[j:j+4]==quotes[j+4:j+8]
            q = list(map(float,quotes[2::4]))
            for i,x in enumerate(q):
                gain[i]+=x-q[-1]
            if t==8191:
                prefix = gain.copy()
            for k,flag in enumerate(row['detector'].split(',')[3::4]):
                if int(flag):
                    alarms[k//2].append([t,k%2])
    assert t==16383
    print(mask,regime,'recorded',flush=True)
    return dict(mask=mask,regime=regime,trace=sha(trace),alarms=alarms,identical=identical,
                whole=gain,tail=[a-b for a,b in zip(gain,prefix)])

def judge(rows):
    target = next(r for r in read(HERE.parent/'turn46/VERIFY.json')['lives']
                  if r['world']==351 and r['regime']=='switched')
    residuals = []
    events = True
    for r in rows:
        if r['regime']=='recombined':
            events &= all(r['identical']) and r['alarms']==[[],[]]
        else:
            events &= r['alarms']==target['alarms']
            for i in (0,1):
                residuals.append(r['tail'][2*i+1]-r['tail'][2*i]-target['tail'][i])
    return dict(L1=max(map(abs,residuals))<=1,L2=events)

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    if sys.argv[1:]==['freeze']:
        assert all(not (HERE/name).exists() for name in ('.replay','RESULT.json','VERIFY.json','RAW.json'))
        save('FREEZE.json',inventory())
    elif sys.argv[1:]==['run']:
        digest = check()
        (HERE/'.replay').mkdir()
        with ThreadPoolExecutor(max_workers=4) as pool:
            rows = list(pool.map(run,[(m,r) for m in range(0,8,2) for r in REGIMES]))
        save('RESULT.json',dict(freeze=digest,lives=rows,gates=judge(rows)))
    else:
        raise SystemExit('use freeze or run')
