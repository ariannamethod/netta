"""After scoring, recover signed extremes and actual bytes from sealed traces."""
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    manifest = json.loads((HERE/'RESULTS_MANIFEST.json').read_text())
    extremes, totals, joins = {}, [], []
    for w in range(336,344):
        folder = HERE/'data'/f'world{w}'
        labels = json.loads((folder/'LABELS.json').read_text())
        for j,d in enumerate(json.loads((folder/'CUTS.json').read_text())):
            tape = (folder/f'parent{j}.ranks').read_bytes()
            c = d['cut']
            def show(i):
                return ''.join(map(str,tape[i-16:i]))+'|'+''.join(map(str,tape[i:i+16]))
            joins.append(dict(world=w,parent=j,truth=labels[j],now=show(c),prior=show(c-d['lag']),**d))
        path = HERE/'results'/folder.name/'switched.tsv.gz'
        assert hashlib.sha256(path.read_bytes()).hexdigest()==manifest[str(path.relative_to(HERE))]
        raw = (folder/'switched.bin').read_bytes()
        sums = {}
        with gzip.open(path,'rt') as stream:
            for row in csv.DictReader(stream,delimiter='\t'):
                t = int(row['t'])
                if t<8192:
                    continue
                q = list(map(float,row['quotes'].split(',')))
                for a,arm in enumerate(('learned','mirror','oracle','scrambled','coarse')):
                    if a==0:
                        continue
                    for index,level in ((1,'candidate'),(2,'received')):
                        key = arm+'_'+level
                        delta = q[index]-q[4*a+index]
                        if key not in sums:
                            sums[key] = []
                        sums[key].append(delta)
                        for sign,name in ((1,'help'),(-1,'harm')):
                            tag = key+'_'+name
                            if tag not in extremes or sign*delta>sign*extremes[tag]['delta']:
                                extremes[tag] = dict(delta=delta,world=w,t=t,row=row,
                                    raw_hex=raw[t-16:t+17].hex(),learned=q[index],control=q[4*a+index])
        totals.append({k:math.fsum(x) for k,x in sums.items()})
    receipt = dict(extremes=extremes,joins=joins,totals=totals,
                   means={k:math.fsum(d[k] for d in totals)/8 for k in totals[0]})
    with (HERE/'RAW.json').open('x') as f:
        json.dump(receipt,f,indent=2,sort_keys=True,allow_nan=False)
        f.write('\n')
    print(receipt['means'])


if __name__=='__main__':
    main()
