"""Preserve the observed state-transplant help, harm and outer carry."""
import csv
import gzip
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
INPUT=Path('/Users/ataeff/arianna-codex/repos/netta-sol-turn39-20261222/turns/turn39')


def main():
    verify=json.loads((HERE/'VERIFY.json').read_text())
    result=json.loads((HERE/'RESULT.json').read_text())
    path=HERE/'.replay/trace.tsv.gz'
    assert hashlib.sha256(path.read_bytes()).hexdigest()==result['trace']
    raw=(INPUT/'data/world351/switched.bin').read_bytes()
    target=1
    extremes={}
    samples=[]
    with gzip.open(path,'rt') as stream:
        for row in csv.DictReader(stream,delimiter='\t'):
            t=int(row['t'])
            if t<8192:
                continue
            q=list(map(float,row['quotes'].split(',')))
            changes={
                'learned_candidate':q[5]-q[1],
                'learned_received':q[6]-q[2],
                'mirror_candidate':q[9]-q[13],
                'mirror_received':q[10]-q[14],
            }
            for metric,delta in changes.items():
                for sign,label in ((1,'help'),(-1,'harm')):
                    key=metric+'_'+label
                    if key not in extremes or sign*delta>sign*extremes[key]['delta']:
                        extremes[key]=dict(delta=delta,t=t,record=int(row['record']),
                            truth=int(row['truth']),rank=int(row['rank']),row=row,
                            neighborhood=raw[max(0,t-16):t+17].hex())
            if t in (8192,8195,8295,8330,8343,8397,8485):
                samples.append(dict(t=t,record=int(row['record']),truth=int(row['truth']),
                    rank=int(row['rank']),changes=changes,snapshot=row['snapshot'],
                    target_before=row['target_before'],quotes=row['quotes'],
                    neighborhood=raw[max(0,t-16):t+17].hex()))
    receipt=dict(target=target,snapshot=verify['snapshot'],transferred=verify['transferred'],
        fractions=verify['fractions'],local=verify['local'],other=verify['other'],
        extremes=extremes,samples=samples)
    with (HERE/'RAW.json').open('x') as out:
        json.dump(receipt,out,indent=2,sort_keys=True,allow_nan=False)
        out.write('\n')
    print(json.dumps({k:receipt[k] for k in ('snapshot','transferred','fractions','local','other')},sort_keys=True))


if __name__=='__main__':
    main()
