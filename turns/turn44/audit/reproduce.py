"""Rebuild Turn41 through Turn43 in a fresh private copy of the merge."""
import hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
here = Path(__file__).resolve().parents[1]
root = here.parents[1]
scratch = here/'.audit'
merge = '8c8907c05c3d69af7656d9eb34158b61de8ddc75'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
outputs = {41:['FREEZE','RESULT','VERIFY','RAW','audit/RECOUNT'],
           42:['FREEZE','RESULT','VERIFY','RAW'],43:['FREEZE','RESULT','VERIFY']}
skip = {f'turns/turn{i}/{name}.json' for i in outputs for name in outputs[i]}
assert __debug__ and len(sys.argv)==4
scratch.mkdir()
paths = subprocess.check_output(['git','ls-tree','-r','--name-only',merge,'--',
    'turns','portable_recurrence','byte_recurrence','court4'],cwd=root).decode().splitlines()
for rel in paths:
    if rel in skip or not rel.endswith(('.c','.h','.py','.md','.json','Makefile')):
        continue
    dst = scratch/rel
    dst.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(root/rel,dst)
env = dict(os.environ,NETTA_T39=str(Path(sys.argv[2]).resolve()/'turns/turn39'))
record = dict(merge=merge,stages=[],receipts={})
for i in outputs:
    out = scratch/f'turns/turn{i}'
    stages = [['audit/replay.py',*sys.argv[1:]],['audit/inspect40.py']] if i==41 else [['make']]
    stages += [['experiment.py','freeze'],['experiment.py','run'],['verify.py']]
    if i!=43:
        stages.append(['inspect_traces.py'])
    for k,args in enumerate(stages):
        cmd = args if args[0]=='make' else [sys.executable,'-B',*args]
        print(i,args[:2],flush=True)
        with (scratch/f'{i}-{k}.log').open('x') as log:
            subprocess.run(cmd,cwd=out,env=env,check=True,stdout=log,stderr=subprocess.STDOUT)
        record['stages'].append([i,*args[:1 if k==0 else 2],0])
    for name in outputs[i]:
        rel = f'turns/turn{i}/{name}.json'
        p = scratch/rel
        assert p.read_bytes()==(root/rel).read_bytes(), (rel,sha(p),sha(root/rel))
        record['receipts'][rel] = sha(p)
        print(rel,sha(p),flush=True)
with (Path(__file__).parent/'REPLAY.json').open('x') as out:
    json.dump(record,out,indent=2,sort_keys=True)
    out.write('\n')
