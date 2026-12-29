"""Replay the sealed Turn49 reader privately, then count actual opportunities."""
import csv
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
DON = HERE.parent/'turn49'
read = lambda p: json.loads(p.read_bytes())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def count(folder):
    rows = []
    for saved in read(DON/'RESULT.json')['lives']:
        m,reg = saved['mask'],saved['regime']
        trace = folder/'.replay'/f'{m}-{reg}.tsv.gz'
        assert sha(trace)==saved['trace']
        pair = [dict(mask=m+i, regime=reg, ticks=0, visits=0, changes=0,
                     better=0, worse=0, peak=0., at=None, end=0., alarms=[]) for i in range(2)]
        with gzip.open(trace,'rt') as f:
            for t,row in enumerate(csv.DictReader(f,delimiter='\t')):
                assert int(row['t'])==t
                quote = list(map(float,row['quotes'].split(',')))
                prop = list(map(float,row['proposal'].split(',')))
                detector = list(map(float,row['detector'].split(',')))
                for i,r in enumerate(pair):
                    price,prior,adv,slot,live,won = prop[6*i:6*i+6]
                    assert not won
                    if detector[12*i+3]:
                        assert slot==0 and not live and detector[12*i+5]==173
                        r['alarms'].append(t)
                    if live:
                        r['ticks']+=1
                        visit = int(row['record'])==1
                        r['visits']+=visit
                        delta = price-quote[8*i+5]
                        if delta:
                            assert visit
                            r['changes']+=1
                            r['better']+=delta>0
                            r['worse']+=delta<0
                        assert abs(adv-max(-2.,prior+delta))<1e-12
                        if adv>r['peak']:
                            r['peak'],r['at']=adv,t
                        r['end']=adv
        assert t==16383
        rows.extend(pair)
    return rows

def audit(folder):
    folder = folder.resolve()
    with tempfile.TemporaryDirectory() as tmp:
        turns = Path(tmp)/'turns'
        local = turns/'turn49'
        local.mkdir(parents=True)
        for d in HERE.parent.glob('turn[0-9]*'):
            if d.is_dir() and int(d.name[4:])<49:
                (turns/d.name).symlink_to(d)
        for name in ('verify.py','inputs.py','experiment.py','memory_proposal.c','PROTOCOL.md',
                     'Makefile','FREEZE.json','RESULT.json'):
            shutil.copyfile(DON/name,local/name)
        for name in ('.replay','episode'):
            (local/name).symlink_to(folder/name)
        subprocess.run([sys.executable,'-B','verify.py'],cwd=local,check=True)
        assert (local/'VERIFY.json').read_bytes()==(DON/'VERIFY.json').read_bytes()
    return dict(commit='663e88757cf4d3e05536a83002b7feb0b8878934',
                verify=sha(DON/'VERIFY.json'), rows=count(folder))

if __name__=='__main__':
    assert __debug__
    result=audit(Path(sys.argv[1]))
    with (HERE/'AUDIT49.json').open('x') as out:
        json.dump(result,out,indent=2,sort_keys=True)
        out.write('\n')
