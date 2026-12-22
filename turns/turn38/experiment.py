"""One Turn38 batch. Keep the estimator blind to generator labels."""
from concurrent.futures import ThreadPoolExecutor
import csv
import gzip
import importlib.util
import json
from pathlib import Path
import random
import struct
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P37 = HERE.parent/'turn37'
spec = importlib.util.spec_from_file_location('source37', P37/'experiment.py')
source = importlib.util.module_from_spec(spec)
spec.loader.exec_module(source)
p34 = source.p34
t13 = p34.t13
save, sha = source.save, source.sha
NAMESPACE = 'netta-hidden-seam-v1'
WORLDS = tuple(range(336,344))
REGIMES = source.REGIMES
BANKS = ('learned','mirror','oracle','scrambled')
ARMS = BANKS + ('coarse','pooled','cold')
N = 16384
for mod in (source, p34, p34.p28, p34.p22, t13):
    mod.HERE, mod.NAMESPACE, mod.WORLDS = HERE, NAMESPACE, WORLDS


def generate(w):
    p34.p28.generate_world(w)
    folder = HERE/'data'/f'world{w}'
    components = json.loads((folder/'GENERATOR.json').read_text())['components']
    labels = []
    for p in range(2):
        tag = f'parent{p}'
        cut = random.Random(t13.seed(w, tag+'-join')).randint(8192,24576)
        labels.append(cut)
        commands = bytearray()
        for side, size in enumerate((cut, 2*N-cut)):
            name = t13.SOURCES[2*p+side]
            rng = random.Random(t13.seed(w, 'commands-'+name))
            for t in range(size):
                index = 2*p + (side ^ ((t//48) % 2))
                c = components[index][t%12]
                commands.append(rng.randrange(4) if rng.random()<.08 else c)
        path = folder/(tag+'.commands.bin')
        with path.open('xb') as out:
            out.write(commands)
        t13.emit(folder/(tag+'.bin'), path, folder/(t13.SOURCES[2*p]+'.alphabet.bin'),
                 t13.seed(w, 'emit-'+tag))
    save(folder/'LABELS.json', labels)


def trace(command, raw, path):
    with raw.open('rb') as inp, path.open('xb') as f, \
            gzip.GzipFile(filename='', fileobj=f, mode='wb', compresslevel=2, mtime=0) as out:
        with subprocess.Popen(command, stdin=inp, stdout=subprocess.PIPE) as proc:
            while block := proc.stdout.read(1 << 20):
                out.write(block)
            if proc.wait():
                raise RuntimeError(command)


def locate(tape):
    answer = subprocess.check_output([HERE/'episode','locate'],input=tape)
    lag, hits, cut, misses = map(int, answer.split())
    return dict(lag=lag, hits=hits, cut=cut, misses=misses)


def extract(w):
    folder = HERE/'data'/f'world{w}'
    decisions = []
    for p in range(2):
        tag = f'parent{p}'
        path = folder/(tag+'.tsv.gz')
        trace([HERE/'episode','trace','compact'], folder/(tag+'.bin'), path)
        with gzip.open(path,'rt') as f:
            tape = bytes(int(r['rank']) for r in csv.DictReader(f,delimiter='\t'))
        with (folder/(tag+'.ranks')).open('xb') as f:
            f.write(tape)
        decisions.append(locate(tape))
    save(folder/'CUTS.json', decisions)


def count(tape, prefix, cut):
    books = [[0]*7, [0]*7]
    start = 0
    while (pos := tape.find(prefix, start)) >= 0:
        start = pos+1
        i = pos+len(prefix)
        if i < len(tape):
            books[int(i >= cut)][tape[i]] += 1
    return books


def build(tapes, cuts, labels, dest):
    rules = t13.grow(tapes)
    pairs = [(r['left'],r['right']) for r in rules]
    selected, steps = t13.joint_select(t13.branch_candidates(pairs,tapes),tapes,24)
    assert len(selected)==24 and len(rules)==32
    body = struct.pack('<II',32,24)+b''.join(struct.pack('<HH',*pair) for pair in pairs)
    banks = {a:bytearray(b'NETEB004'+body) for a in BANKS}
    coarse = bytearray(b'NETEB001'+body)
    for rec in selected:
        prefix = bytes(rec['prefix'])
        address = (rec['rule_id'],len(prefix),0)
        projections = []
        for a, positions in zip(BANKS,(cuts,[2*N-c for c in cuts],labels,cuts)):
            e = [v for tape,c in zip(tapes,positions) for v in count(tape,prefix,c)]
            if a == 'scrambled':
                for p in (0,2):
                    for r in (1,3,5):
                        e[p][r],e[p+1][r] = e[p+1][r],e[p][r]
            projections.append([[x+y for x,y in zip(e[p],e[p+1])] for p in (0,2)])
            banks[a].extend(struct.pack('<BBH28H',*address,*sum(e,[])))
        assert all(v==projections[0] for v in projections)
        assert [x+y for x,y in zip(*projections[0])] == rec['counts']
        coarse.extend(struct.pack('<BBH14H',*address,*sum(projections[0],[])))
    banks.update(coarse=coarse,pooled=t13.branch_archive(pairs,selected))
    dest.mkdir(parents=True)
    for a,b in banks.items():
        with (dest/(a+'.bin')).open('xb') as out:
            out.write(b)
    save(dest/'BOOKS.json',dict(rules=rules,selected=selected,steps=steps,
         bytes={a:len(b) for a,b in banks.items()}))


def learn(w):
    folder = HERE/'data'/f'world{w}'
    tapes = [(folder/f'parent{p}.ranks').read_bytes() for p in (0,1)]
    cuts = [x['cut'] for x in json.loads((folder/'CUTS.json').read_text())]
    build(tapes, cuts, json.loads((folder/'LABELS.json').read_text()), HERE/'memory'/f'world{w}')


def run(w, regime, folder, memory, path):
    command = [HERE/'episode','life']+[memory/(a+'.bin') for a in ('pooled','coarse')+BANKS]
    trace(command,folder/(regime+'.bin'),path)
    gains = [0.]*7
    series = {}
    with gzip.open(path,'rt') as f:
        for t,row in enumerate(csv.DictReader(f,delimiter='\t')):
            q = list(map(float,row['quotes'].split(',')))[2::4]
            assert int(row['t'])==t and len(q)==7
            for i,value in enumerate(q):
                gains[i] += value-q[-1]
            if t+1 in (4096,8192,16384):
                series[t+1] = gains.copy()
        assert t+1==N
    return {a:dict(early=series[4096][i], gain=gains[i],tail=gains[i]-series[8192][i])
            for i,a in enumerate(ARMS)}


def score(pair):
    w,r = pair
    folder = HERE/'results'/f'world{w}'
    folder.mkdir(exist_ok=True,parents=True)
    scores = run(w,r,HERE/'data'/folder.name,HERE/'memory'/folder.name,folder/(r+'.tsv.gz'))
    print('scored',w,r,flush=True)
    return dict(world=w,regime=r,scores=scores)


def verdict(lives, errors):
    def series(regime, arm, key):
        return [x['scores'][arm][key] for x in lives if x['regime']==regime]
    def delta(arm, regime='switched', key='tail'):
        return [a-b for a,b in zip(series(regime,'learned',key),series(regime,arm,key))]
    def beats(arm, threshold):
        x = delta(arm)
        return sum(x)>8*threshold and sum(v>0 for v in x)>=5
    def retained(key):
        c = sum(series('recombined','coarse',key))
        return c>0 and sum(series('recombined','learned',key))>=.99*c
    return dict(B1=sum(x<=48 for x,y in errors)>=12 and sum(x-y for x,y in errors)<0,
                B2=beats('coarse',6.72) and sum(delta('coarse',key='gain'))>=0,
                B3=beats('mirror',1) and beats('scrambled',1),
                B4=retained('early') and retained('gain') and
                min(series('recombined','learned','gain'))>0 and sum(delta('coarse','partial'))>=0)


def freeze():
    assert not any((HERE/p).exists() for p in ('data','memory','results','RESULT.json','VERIFY.json'))
    files = json.loads((P37/'FREEZE.json').read_text())['files']
    for k,h in files.items():
        assert sha(ROOT/k)==h,k
    for name in ('PROTOCOL.md','Makefile','boundary.c','episode','experiment.py','verify.py',
                 'preflight.py','PREFLIGHT.json','audit/reprice37.py','audit/REPRICE37.json'):
        files['turns/turn38/'+name] = sha(HERE/name)
    save(HERE/'FREEZE.json',dict(files=files,worlds=WORLDS,regimes=REGIMES,namespace=NAMESPACE,arms=ARMS))


def batch():
    frozen = json.loads((HERE/'FREEZE.json').read_text())
    for k,h in frozen['files'].items():
        assert sha(ROOT/k)==h,k
    with ThreadPoolExecutor(max_workers=4) as pool:
        for fn in (generate,extract):
            list(pool.map(fn,WORLDS))
            print(fn.__name__,flush=True)
        save(HERE/'DATA_MANIFEST.json',source.manifest(HERE/'data'))
        for w in WORLDS:
            learn(w)
            print('learned',w,flush=True)
        save(HERE/'MEMORY_MANIFEST.json',source.manifest(HERE/'memory'))
        lives = list(pool.map(score,[(w,r) for w in WORLDS for r in REGIMES]))
    save(HERE/'RESULTS_MANIFEST.json',source.manifest(HERE/'results'))
    errors = []
    for w in WORLDS:
        folder = HERE/'data'/f'world{w}'
        cuts = json.loads((folder/'CUTS.json').read_text())
        labels = json.loads((folder/'LABELS.json').read_text())
        errors.extend((abs(c['cut']-y),abs(N-y)) for c,y in zip(cuts,labels))
    conditions = verdict(lives,errors)
    save(HERE/'RESULT.json',dict(lives=lives,errors=errors,conditions=conditions,
         freeze=sha(HERE/'FREEZE.json'),reader_pending=True))
    print(conditions)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    {'freeze':freeze, 'batch':batch}[sys.argv[1]]()
