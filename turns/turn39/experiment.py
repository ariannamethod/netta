"""One frozen Turn39 batch: exact duplicate alternatives receive one voice."""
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
P38 = HERE.parent/'turn38'
spec = importlib.util.spec_from_file_location('source38_turn39', P38/'experiment.py')
source = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = source
spec.loader.exec_module(source)
p34, t13 = source.p34, source.t13
save, sha = source.save, source.sha
NAMESPACE = 'netta-unique-voice-v1'
WORLDS = tuple(range(344,352))
REGIMES = source.REGIMES
BANKS = ('learned','mirror','oracle','scrambled')
ARMS = tuple(x for bank in BANKS for x in ('unique_'+bank,'ordinary_'+bank)) + ('coarse','pooled','cold')
N = 16384
for mod in (source, source.source, p34, p34.p28, p34.p22, t13):
    mod.HERE, mod.NAMESPACE, mod.WORLDS = HERE, NAMESPACE, WORLDS


def manifest(folder):
    return {str(path.relative_to(HERE)):sha(path)
            for path in sorted(folder.rglob('*')) if path.is_file()}


def trace(command, raw, path):
    return source.trace(command, raw, path)


def run(w, regime, folder, memory, path):
    command = [HERE/'episode','life']+[memory/(a+'.bin') for a in ('pooled','coarse')+BANKS]
    trace(command, folder/(regime+'.bin'), path)
    gains = [0.]*len(ARMS)
    series, exposure = {}, dict(active=[0]*4, changed=[0]*4, any_changed=[0]*4,
                                duplicate_rows=[0]*4)
    with gzip.open(path,'rt') as f:
        for t,row in enumerate(csv.DictReader(f,delimiter='\t')):
            q = list(map(float,row['quotes'].split(',')))[2::4]
            assert int(row['t'])==t and len(q)==len(ARMS)
            groups = list(map(int,row['groups'].split(',')))
            active = list(map(int,row['duplicate_active'].split(',')))
            any_changed = list(map(int,row['any_changed'].split(',')))
            changed = list(map(int,row['forecast_changed'].split(',')))
            assert len(groups)==len(active)==len(any_changed)==len(changed)==4
            assert all(1<=x<=4 for x in groups)
            assert all(x in (0,1) for x in active+any_changed+changed)
            assert all(not c or a for a,c in zip(active,changed))
            assert all(not c or a for a,c in zip(active,any_changed))
            assert all(not c or a for a,c in zip(any_changed,changed))
            for i,value in enumerate(q):
                gains[i] += value-q[-1]
            if t>=8192:
                for i in range(4):
                    exposure['active'][i] += active[i]
                    exposure['changed'][i] += changed[i]
                    exposure['any_changed'][i] += any_changed[i]
                    exposure['duplicate_rows'][i] += groups[i]<4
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
        u,o = 'unique_'+bank,'ordinary_'+bank
        bank_delta[bank] = [a-b for a,b in zip(vals('switched',u,'tail'),vals('switched',o,'tail'))]
    law_delta = [mean([bank_delta[b][i] for b in BANKS]) for i in range(8)]
    law_mean = mean(law_delta)
    unique_pass = law_mean>1 and sum(x>0 for x in law_delta)>=5
    multiplicity_pass = law_mean < -1 and sum(x<0 for x in law_delta)>=5
    direction = 'unique' if unique_pass and not multiplicity_pass else (
                'ordinary' if multiplicity_pass and not unique_pass else None)
    sign = 1 if direction=='unique' else -1
    breadth = sum(sign*mean(bank_delta[b])>0 for b in BANKS) if direction else 0
    exposed = [sum(lookup[w,'switched']['exposure']['changed'])>0 for w in WORLDS]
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
    conditions = dict(U1=sum(exposed)>=5,U2=unique_pass ^ multiplicity_pass,
                      U3=bool(direction and breadth>=3),U4=useful,U5=False)
    quantities = dict(bank_delta=bank_delta,law_delta=law_delta,law_mean=law_mean,
        unique_pass=unique_pass,multiplicity_pass=multiplicity_pass,direction=direction,
        breadth=breadth,exposed=exposed,carrier=carrier,carrier_tail=tail,
        carrier_whole=whole,retention=retention)
    return conditions,quantities


def freeze():
    assert not any((HERE/p).exists() for p in ('data','memory','results','RESULT.json','VERIFY.json'))
    files = dict(json.loads((P38/'FREEZE.json').read_text())['files'])
    for k,h in files.items():
        assert sha(ROOT/k)==h,k
    own = ('PROTOCOL.md','Makefile','unique_voice.c','.build/turn38_core.c','episode',
           'experiment.py','verify.py','preflight.py','PREFLIGHT.json','inspect_traces.py',
           'audit/AUDIT38.md')
    for name in own:
        files['turns/turn39/'+name] = sha(HERE/name)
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
            source.learn(w)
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
        for fn in (source.generate,source.extract):
            list(pool.map(fn,WORLDS))
            print(fn.__name__,flush=True)
    finish_open_data()


def resume_after_manifest_repair():
    check_freeze()
    assert not (HERE/'DATA_MANIFEST.json').exists()
    assert len(list((HERE/'data').glob('world*'))) == 8
    assert len(list((HERE/'data').glob('world*/CUTS.json'))) == 8
    assert len(list((HERE/'data').glob('world*/parent*.ranks'))) == 16
    finish_open_data()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    {'freeze':freeze,'batch':batch,'resume':resume_after_manifest_repair}[sys.argv[1]]()
