"""One frozen Turn40 batch: functionally equivalent alternatives receive one voice."""
from concurrent.futures import ThreadPoolExecutor
import csv
import gzip
import importlib.util
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P39 = HERE.parent/'turn39'
spec = importlib.util.spec_from_file_location('source39_turn40', P39/'experiment.py')
source = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = source
spec.loader.exec_module(source)
p34, t13 = source.p34, source.t13
save, sha = source.save, source.sha
s38 = source.source
NAMESPACE = 'netta-functional-voice-v1'
WORLDS = tuple(range(352,360))
REGIMES = source.REGIMES
BANKS = ('learned','mirror','oracle','scrambled')
ARMS = tuple(x for bank in BANKS for x in ('functional_'+bank,'ordinary_'+bank)) + ('coarse','pooled','cold')
N = 16384
for mod in (source, s38, s38.source, p34, p34.p28, p34.p22, t13):
    mod.HERE, mod.NAMESPACE, mod.WORLDS = HERE, NAMESPACE, WORLDS


def manifest(folder):
    return {str(path.relative_to(HERE)):sha(path)
            for path in sorted(folder.rglob('*')) if path.is_file()}


def trace(command, raw, path):
    return s38.trace(command, raw, path)


def run(w, regime, folder, memory, path):
    command = [HERE/'episode','life']+[memory/(a+'.bin') for a in ('pooled','coarse')+BANKS]
    trace(command, folder/(regime+'.bin'), path)
    gains = [0.]*len(ARMS)
    series = {}
    exposure = dict(cdistinct=[0]*4, beyond=[0]*4, forecast_beyond=[0]*4,
                    changed=[0]*4, func_rows=[0]*4, exact_rows=[0]*4,
                    bitequal_violations=[0]*4)
    with gzip.open(path,'rt') as f:
        for t,row in enumerate(csv.DictReader(f,delimiter='\t')):
            q = list(map(float,row['quotes'].split(',')))[2::4]
            assert int(row['t'])==t and len(q)==len(ARMS)
            xg = list(map(int,row['exact_groups'].split(',')))
            fg = list(map(int,row['func_groups'].split(',')))
            cd = list(map(int,row['cdistinct_active'].split(',')))
            be = list(map(int,row['bitequal'].split(',')))
            ch = list(map(int,row['changed'].split(',')))
            bx = list(map(int,row['beyond_exact'].split(',')))
            fc = list(map(int,row['forecast_changed'].split(',')))
            fb = list(map(int,row['forecast_beyond'].split(',')))
            for v in (xg,fg,cd,be,ch,bx,fc,fb): assert len(v)==4
            assert all(1<=f_<=x_<=4 for f_,x_ in zip(fg,xg))
            assert all(v in (0,1) for v in cd+be+ch+bx+fc+fb)
            assert all(not b or c for c,b in zip(cd,bx))
            assert all(not f_ or b for b,f_ in zip(bx,fb))
            assert all(not f_ or c for c,f_ in zip(ch,fc))
            for i,value in enumerate(q):
                gains[i] += value-q[-1]
            if t>=8192:
                for i in range(4):
                    exposure['cdistinct'][i] += cd[i]
                    exposure['beyond'][i] += bx[i]
                    exposure['forecast_beyond'][i] += fb[i]
                    exposure['changed'][i] += fc[i]
                    exposure['func_rows'][i] += fg[i]<4
                    exposure['exact_rows'][i] += xg[i]<4
                    exposure['bitequal_violations'][i] += not be[i]
            if t+1 in (4096,8192,16384):
                series[t+1] = gains.copy()
        assert t+1==N
    scores = {a:dict(early=series[4096][i], gain=gains[i], tail=gains[i]-series[8192][i])
              for i,a in enumerate(ARMS)}
    return scores, exposure


def score(pair):
    w,r = pair
    folder = HERE/'results'/f'world{w}'
    folder.mkdir(exist_ok=True,parents=True)
    scores,exposure = run(w,r,HERE/'data'/folder.name,HERE/'memory'/folder.name,
                          folder/(r+'.tsv.gz'))
    print('scored',w,r,flush=True)
    return dict(world=w,regime=r,scores=scores,exposure=exposure)


def verdict(lives):
    lookup = {(x['world'],x['regime']):x for x in lives}
    mean = lambda xs: math.fsum(xs)/len(xs)
    vals = lambda r,a,k:[lookup[w,r]['scores'][a][k] for w in WORLDS]
    bank_delta = {}
    for bank in BANKS:
        u,o = 'functional_'+bank,'ordinary_'+bank
        bank_delta[bank] = [a-b for a,b in zip(vals('switched',u,'tail'),vals('switched',o,'tail'))]
    flaw_delta = [mean([bank_delta[b][i] for b in BANKS]) for i in range(8)]
    flaw_mean = mean(flaw_delta)
    functional_pass = flaw_mean>1 and sum(x>0 for x in flaw_delta)>=5
    multiplicity_pass = flaw_mean < -1 and sum(x<0 for x in flaw_delta)>=5
    direction = 'functional' if functional_pass and not multiplicity_pass else (
                'ordinary' if multiplicity_pass and not functional_pass else None)
    sign = 1 if direction=='functional' else -1
    breadth = sum(sign*mean(bank_delta[b])>0 for b in BANKS) if direction else 0
    exposed = [sum(lookup[w,'switched']['exposure']['forecast_beyond'])>0 for w in WORLDS]
    broader = {str(w):dict(exact=lookup[w,'switched']['exposure']['exact_rows'],
                      functional=lookup[w,'switched']['exposure']['func_rows'],
                      cdistinct=lookup[w,'switched']['exposure']['cdistinct'])
               for w in WORLDS}
    carrier = direction+'_learned' if direction else None
    if carrier:
        tail = [a-b for a,b in zip(vals('switched',carrier,'tail'),vals('switched','coarse','tail'))]
        whole = [a-b for a,b in zip(vals('switched',carrier,'gain'),vals('switched','coarse','gain'))]
        rec_coarse = {k:mean(vals('recombined','coarse',k)) for k in ('early','gain')}
        retention = {k:mean(vals('recombined',carrier,k))/rec_coarse[k]
                     if rec_coarse[k]>0 else 0 for k in ('early','gain')}
        useful = (mean(tail)>6.72 and sum(x>0 for x in tail)>=5 and mean(whole)>=0 and
                  min(retention.values())>=.99 and
                  min(vals('recombined',carrier,'gain'))>0 and
                  mean([a-b for a,b in zip(vals('partial',carrier,'tail'),
                                            vals('partial','coarse','tail'))])>=0)
    else:
        tail,whole,retention,useful = [],[],{},False
    conditions = dict(F1=sum(exposed)>=5,F2=functional_pass ^ multiplicity_pass,
                      F3=bool(direction and breadth>=3),F4=useful,F5=False)
    quantities = dict(bank_delta=bank_delta,flaw_delta=flaw_delta,flaw_mean=flaw_mean,
        functional_pass=functional_pass,multiplicity_pass=multiplicity_pass,
        direction=direction,breadth=breadth,exposed=exposed,broader=broader,
        carrier=carrier,carrier_tail=tail,carrier_whole=whole,retention=retention)
    return conditions,quantities


def freeze():
    assert not any((HERE/p).exists() for p in ('data','memory','results','RESULT.json','VERIFY.json'))
    files = dict(json.loads((P39/'FREEZE.json').read_text())['files'])
    for k,h in files.items():
        assert sha(ROOT/k)==h,k
    own = ('PROTOCOL.md','Makefile','functional_voice.c','.build/turn38_core.c',
           '.build/turn39_core.c','.build/turn40_core.c','episode',
           'preflight_predicate.c','experiment.py','verify.py','preflight.py',
           'PREFLIGHT.json')
    for name in own:
        files['turns/turn40/'+name] = sha(HERE/name)
    save(HERE/'FREEZE.json',dict(files=files,worlds=WORLDS,regimes=REGIMES,
         namespace=NAMESPACE,arms=ARMS))


def check_freeze():
    frozen = json.loads((HERE/'FREEZE.json').read_text())
    for k,h in frozen['files'].items():
        assert sha(ROOT/k)==h,k


def finish_open_data():
    assert (HERE/'data').is_dir() and not (HERE/'memory').exists()
    assert not (HERE/'results').exists() and not (HERE/'RESULT.json').exists()
    save(HERE/'DATA_MANIFEST.json',manifest(HERE/'data'))
    with ThreadPoolExecutor(max_workers=4) as pool:
        for w in WORLDS:
            s38.learn(w)
            print('learned',w,flush=True)
        save(HERE/'MEMORY_MANIFEST.json',manifest(HERE/'memory'))
        lives = list(pool.map(score,[(w,r) for w in WORLDS for r in REGIMES]))
    save(HERE/'RESULTS_MANIFEST.json',manifest(HERE/'results'))
    conditions,quantities = verdict(lives)
    save(HERE/'RESULT.json',dict(lives=lives,conditions=conditions,quantities=quantities,
         freeze=sha(HERE/'FREEZE.json'),reader_pending=True))
    print(conditions)


def batch():
    check_freeze()
    with ThreadPoolExecutor(max_workers=4) as pool:
        for fn in (s38.generate,s38.extract):
            list(pool.map(fn,WORLDS))
            print(fn.__name__,flush=True)
    finish_open_data()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    {'freeze':freeze,'batch':batch}[sys.argv[1]]()
