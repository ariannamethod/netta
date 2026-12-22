"""Recover signed unique/ordinary effects and observed bytes after scoring."""
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
BANKS=('learned','mirror','oracle','scrambled')


def main():
    manifest=json.loads((HERE/'RESULTS_MANIFEST.json').read_text())
    extremes,worlds={},[]
    for w in range(344,352):
        path=HERE/'results'/f'world{w}'/'switched.tsv.gz'
        assert hashlib.sha256(path.read_bytes()).hexdigest()==manifest[str(path.relative_to(HERE))]
        raw=(HERE/'data'/f'world{w}'/'switched.bin').read_bytes()
        totals={bank+'_'+level:0. for bank in BANKS for level in ('source','candidate','received')}
        exposure={bank:dict(active=0,any_changed=0,forecast_changed=0) for bank in BANKS}
        with gzip.open(path,'rt') as stream:
            for row in csv.DictReader(stream,delimiter='\t'):
                t=int(row['t'])
                if t<8192:
                    continue
                q=list(map(float,row['quotes'].split(',')))
                active=list(map(int,row['duplicate_active'].split(',')))
                any_changed=list(map(int,row['any_changed'].split(',')))
                changed=list(map(int,row['forecast_changed'].split(',')))
                for a,bank in enumerate(BANKS):
                    exposure[bank]['active']+=active[a]
                    exposure[bank]['any_changed']+=any_changed[a]
                    exposure[bank]['forecast_changed']+=changed[a]
                    for offset,level in ((0,'source'),(1,'candidate'),(2,'received')):
                        delta=q[8*a+offset]-q[8*a+4+offset]
                        key=bank+'_'+level
                        totals[key]+=delta
                        for sign,label in ((1,'help'),(-1,'harm')):
                            tag=key+'_'+label
                            if tag not in extremes or sign*delta>sign*extremes[tag]['delta']:
                                extremes[tag]=dict(delta=delta,world=w,t=t,bank=bank,level=level,
                                    truth=raw[t],raw_hex=raw[max(0,t-16):t+17].hex(),row=row)
        worlds.append(dict(world=w,totals=totals,exposure=exposure,
                           law_delta=math.fsum(totals[b+'_received'] for b in BANKS)/4))
    receipt=dict(worlds=worlds,extremes=extremes,
        means={key:math.fsum(x['totals'][key] for x in worlds)/8 for key in worlds[0]['totals']},
        law_mean=math.fsum(x['law_delta'] for x in worlds)/8)
    with (HERE/'RAW.json').open('x') as f:
        json.dump(receipt,f,indent=2,sort_keys=True,allow_nan=False)
        f.write('\n')
    print(json.dumps(dict(law_mean=receipt['law_mean'],means=receipt['means']),sort_keys=True))


if __name__=='__main__':
    main()
