"""Reproduce the incoming receipts in private copies beneath this worktree."""
import os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

here = Path(__file__).resolve().parents[1]
root = here.parents[1]
merge = '23bdde50c855c95b4b47a8f9793af16aa8bdae2a'
scratch = here/'.audit'
assert __debug__ and len(sys.argv) == 5, 'supply trees 38 39 40 and trace 43'
trees = [Path(p).resolve() for p in sys.argv[1:4]]
trace = Path(sys.argv[4]).resolve(strict=True)
env = dict(os.environ, **{f'NETTA_T{i}': str(trees[i-38]/f'turns/turn{i}') for i in [39,40]})
files = subprocess.check_output(['git','ls-tree','-r','--name-only',merge,'--',
    'turns','portable_recurrence','byte_recurrence','court4'],cwd=root).decode().splitlines()
scratch.mkdir(exist_ok=True)

def replay(label):
    out = scratch/('chain' if label=='ancestors' else label)
    out.mkdir()
    ancestors = label == 'ancestors'
    stages = [(44,['audit/reproduce.py',*map(str,trees)]),(44,['audit/check.py',str(trace)])] if ancestors else [
        (i,cmd) for i in (44,45,46) for cmd in (['make'],['experiment.py','freeze'],
        ['experiment.py','run'],['verify.py'],['inspect_traces.py'],['intervals.py'])]
    receipts = ['turns/turn44/audit/REPLAY.json'] if ancestors else [
        f'turns/turn{i}/{name}.json' for i in (44,45,46)
        for name in ('FREEZE','RESULT','VERIFY','RAW','INTERVALS')]
    for rel in files:
        if rel in receipts or not rel.endswith(('.c','.h','.py','.md','.json','Makefile')):
            continue
        (out/rel).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(root/rel,out/rel)
    # The nested git ls-tree in Turn44 runs from this isolated root.
    child = dict(env, GIT_DIR=subprocess.check_output(
        ['git','rev-parse','--absolute-git-dir'],cwd=root,text=True).strip(), GIT_WORK_TREE=str(out))
    for k,(i,args) in enumerate(stages):
        cmd = args if args[0]=='make' else [sys.executable,'-B',*args]
        print(label,i,args[:2],flush=True)
        with (out/f'{k}.log').open('x') as log:
            subprocess.run(cmd,cwd=out/f'turns/turn{i}',env=child,check=True,stdout=log,stderr=subprocess.STDOUT)
    return label,receipts

with ThreadPoolExecutor(2) as pool:
    list(pool.map(replay, ('ancestors','batch')))
subprocess.run([sys.executable,'-B',here/'audit/compare.py'],check=True)
