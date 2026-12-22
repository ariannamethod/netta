"""Run the one frozen Turn42 state transplant on Turn39 world351."""
import csv
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
INPUT = Path('/Users/ataeff/arianna-codex/repos/netta-sol-turn39-20261222/turns/turn39')
WORLD = 351
ARMS = ('learned','learned_from_mirror','mirror','mirror_from_learned','coarse','pooled','cold')
N = 16384
sha = lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read = lambda p:json.loads(Path(p).read_bytes())


def save(path,value):
    with Path(path).open('x') as f:
        json.dump(value,f,indent=2,sort_keys=True,allow_nan=False)
        f.write('\n')


def target_index():
    selected=read(INPUT/f'memory/world{WORLD}/BOOKS.json')['selected']
    matches=[i for i,r in enumerate(selected) if r['prefix']==[0]]
    assert matches==[1]
    return matches[0]


def trace(command,raw,path):
    with raw.open('rb') as inp,path.open('xb') as f, \
         gzip.GzipFile(filename='',fileobj=f,mode='wb',compresslevel=2,mtime=0) as out, \
         subprocess.Popen(command,stdin=inp,stdout=subprocess.PIPE) as proc:
        while block:=proc.stdout.read(1<<20):
            out.write(block)
        if proc.wait():
            raise RuntimeError(command)


def own_files():
    return ('PROTOCOL.md','Makefile','switch_wealth.c','.build/turn38_core.c','episode',
            'experiment.py','verify.py','inspect_traces.py','audit/AUDIT41.md')


def freeze():
    assert not any((HERE/name).exists() for name in ('.replay','RESULT.json','VERIFY.json','RAW.json'))
    inputs={}
    for name in ('FREEZE.json','DATA_MANIFEST.json','MEMORY_MANIFEST.json',
                 'RESULTS_MANIFEST.json','RESULT.json','VERIFY.json'):
        inputs[str(INPUT/name)]=sha(INPUT/name)
    for name in ('BOOKS.json','pooled.bin','coarse.bin','learned.bin','mirror.bin'):
        path=INPUT/f'memory/world{WORLD}'/name
        inputs[str(path)]=sha(path)
    for name in ('switched.bin','CUTS.json','LABELS.json'):
        path=INPUT/f'data/world{WORLD}'/name
        inputs[str(path)]=sha(path)
    original=INPUT/f'results/world{WORLD}/switched.tsv.gz'
    inputs[str(original)]=sha(original)
    input_root=INPUT.parents[1]
    for name,digest in read(INPUT/'FREEZE.json')['files'].items():
        path=input_root/name
        assert path.is_file() and sha(path)==digest,name
    save(HERE/'FREEZE.json',dict(parent='195e68339774df8717cf17fe496bea7ffb8ee8f1',
        world=WORLD,switch=8192,key=[0],target=target_index(),arms=ARMS,
        files={name:sha(HERE/name) for name in own_files()},inputs=inputs))


def check_freeze():
    frozen=read(HERE/'FREEZE.json')
    assert (frozen['world'],frozen['switch'],frozen['key'],frozen['target'])==(WORLD,8192,[0],target_index())
    assert frozen['arms']==list(ARMS)
    for name,digest in frozen['files'].items():
        assert sha(HERE/name)==digest,name
    for name,digest in frozen['inputs'].items():
        assert sha(name)==digest,name
    return frozen


def run():
    frozen=check_freeze()
    outdir=HERE/'.replay'
    outdir.mkdir()
    path=outdir/'trace.tsv.gz'
    memory=INPUT/f'memory/world{WORLD}'
    data=INPUT/f'data/world{WORLD}'
    command=[HERE/'episode','life42',memory/'pooled.bin',memory/'coarse.bin',
             memory/'learned.bin',memory/'mirror.bin',str(frozen['target'])]
    trace(list(map(str,command)),data/'switched.bin',path)
    gains=[0.]*len(ARMS)
    at_switch=None
    original=INPUT/f'results/world{WORLD}/switched.tsv.gz'
    with gzip.open(path,'rt') as stream,gzip.open(original,'rt') as old_stream:
        rows=csv.DictReader(stream,delimiter='\t')
        old_rows=csv.DictReader(old_stream,delimiter='\t')
        for t,(row,old) in enumerate(zip(rows,old_rows,strict=True)):
            assert int(row['t'])==t
            for field in ('t','truth','k','heads','cold_heads','rank','record','shadow','admitted'):
                assert row[field]==old[field],(t,field)
            q=list(map(float,row['quotes'].split(',')))
            oq=list(map(float,old['quotes'].split(',')))
            assert len(q)==28 and len(oq)==44
            for got,want in ((q[0:4],oq[4:8]),(q[8:12],oq[12:16]),(q[16:28],oq[32:44])):
                assert got==want,(t,got,want)
            if t<8192:
                assert q[4:8]==q[0:4] and q[12:16]==q[8:12]
                assert int(row['copied'])==0
            else:
                assert int(row['copied'])==1
            if t==8192:
                at_switch=dict(snapshot=list(map(float,row['snapshot'].split(','))),
                               target_before=list(map(float,row['target_before'].split(','))))
            for a,value in enumerate(q[2::4]):
                gains[a]+=value-q[-2]
            if t==8191:
                prefix=gains.copy()
        assert t==N-1
    tail=[a-b for a,b in zip(gains,prefix)]
    gap=tail[2]-tail[0]
    residuals=[tail[1]-tail[2],tail[3]-tail[0]]
    conditions=dict(S1=abs(gap-17.5399854824)<=1e-7,
                    S2=all(abs(x)<=1 for x in residuals),S3=False)
    save(HERE/'RESULT.json',dict(freeze=sha(HERE/'FREEZE.json'),trace=sha(path),
         tail=dict(zip(ARMS,tail)),gap=gap,residuals=residuals,conditions=conditions,
         switch_state=at_switch,reader_pending=True))
    print(json.dumps(dict(tail=tail,gap=gap,residuals=residuals,conditions=conditions),sort_keys=True))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    {'freeze':freeze,'run':run}[sys.argv[1]]()
