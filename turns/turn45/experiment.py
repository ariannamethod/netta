"""Paired ordinary and selective tracks. Only the scorer sees regime and seam."""
from concurrent.futures import ThreadPoolExecutor
import csv
import gzip
import subprocess
import sys
from inputs import HERE, WORLDS, REGIMES, BANKS, check, inventory, read, save, sha, source

def run(pair):
    w,regime = pair
    src = source(w)
    m = src/f'memory/world{w}'
    keys = [r['prefix'] for r in read(m/'BOOKS.json')['selected']]
    assert keys.count([0])<=1
    target = keys.index([0]) if [0] in keys else -1
    exe = [HERE/'episode',m/'pooled.bin',m/'coarse.bin',m/'learned.bin',m/'mirror.bin',str(target)]
    trace = HERE/f'.replay/{w}-{regime}.tsv.gz'
    with (src/f'data/world{w}/{regime}.bin').open('rb') as inp,trace.open('xb') as out, \
         gzip.GzipFile(filename='',mode='wb',fileobj=out,compresslevel=2,mtime=0) as gz, \
         subprocess.Popen(exe,stdin=inp,stdout=subprocess.PIPE) as proc:
        while block:=proc.stdout.read(1<<20):
            gz.write(block)
        assert proc.wait()==0
    gain = [0.]*7
    alarms = [[],[]]
    with gzip.open(trace,'rt') as f:
        for t,row in enumerate(csv.DictReader(f,delimiter='\t')):
            assert int(row['t'])==t
            q = list(map(float,row['quotes'].split(',')))[2::4]
            for i,x in enumerate(q):
                gain[i]+=x-q[-1]
            if t==8191:
                prefix = gain.copy()
            for k,flag in enumerate(row['detector'].split(',')[3::4]):
                if int(flag):
                    alarms[k//2].append([t,k%2])
    assert t==16383
    print(w,regime,'recorded',flush=True)
    return dict(world=w,regime=regime,target=target,trace=sha(trace),alarms=alarms,
                whole=gain,tail=[a-b for a,b in zip(gain,prefix)])

def judge(rows):
    target = next(r for r in rows if r['world']==351 and r['regime']=='switched')
    changed = next(r for r in rows if r['world']==349 and r['regime']=='switched')
    controls = [r for r in rows if r['regime']=='recombined' and r['target']>=0]
    assert [r['world'] for r in controls]==[348,349,351,352]
    previous = read(HERE.parent/'turn44/RESULT.json')['lives']
    old = {(r['world'],r['regime']):r for r in previous}
    gates = {}
    for i,bank in enumerate(BANKS):
        def delta(row,key):
            return row[key][2*i+1]-row[key][2*i]
        alarms = target['alarms'][i]
        post = [event for event in alarms if event[0]>=8192]
        reference = (19.643188182109498,3.4339527748538785)[i]
        control_ok = True
        for row in controls:
            prior = old[(row['world'],'recombined')]
            control_ok &= len(row['alarms'][i])<=len(prior['alarms'][i])
            control_ok &= delta(row,'whole')>=delta(prior,'whole')-1e-7
        gates[bank] = dict(T1=bool(post) and 8192<=post[0][0]<8485 and
                len({event[0] for event in alarms})==len(alarms) and
                all(event[1] in (0,1) for event in alarms),
            T2=delta(target,'tail')>reference/2 and delta(target,'whole')>0,
            T3=bool(control_ok),
            T4=delta(changed,'whole')>=-1)
    return gates

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    if sys.argv[1:]==['freeze']:
        assert all(not (HERE/name).exists() for name in ('.replay','RESULT.json','VERIFY.json'))
        save('FREEZE.json',inventory())
    elif sys.argv[1:]==['run']:
        digest = check()
        (HERE/'.replay').mkdir()
        with ThreadPoolExecutor(max_workers=4) as pool:
            rows = list(pool.map(run,[(w,r) for w in WORLDS for r in REGIMES]))
        save('RESULT.json',dict(freeze=digest,lives=rows,gates=judge(rows)))
    else:
        raise SystemExit('use freeze or run')
