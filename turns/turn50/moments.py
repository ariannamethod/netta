"""Describe paid prices before and after the previous alarm, from sealed rows."""
import csv
import gzip
import math
from inputs import HERE, DON, check, read, save, sha

def compare(row):
    m, reg = row['mask'],row['regime']
    name = f'{m}-{reg}.tsv.gz'
    path = HERE/'.replay'/name
    assert sha(path)==row['trace']
    results = [dict(mask=m+i,regime=reg,events=[],first_block=None,blocked=0,
                    until=[],later=[],changed_candidates=0,control_changes=0) for i in range(2)]
    with gzip.open(path,'rt') as f, gzip.open(DON/'.replay'/name,'rt') as b:
        for r,old in zip(csv.DictReader(f,delimiter='\t'),csv.DictReader(b,delimiter='\t'),strict=True):
            t = int(r['t'])
            assert r['t']==old['t'] and r['truth']==old['truth']
            d=list(map(float,r['detector'].split(',')))
            q=list(map(float,r['quotes'].split(',')))
            ref=list(map(float,old['quotes'].split(',')))
            for i,out in enumerate(results):
                for e in range(2):
                    k=20*i+10*e
                    if r['record']!='1' or d[k+7]<2 and not d[k+8]: continue
                    event = dict(t=t,byte=int(r['truth']),slot=e,slow=d[k+2],
                                 retained=d[k+6],fast=d[k+7],origin=int(d[k+9]))
                    if d[k+8]:
                        out['events'].append(event)
                    elif d[k+6]<=0:
                        out['blocked']+=1
                        if out['first_block'] is None: out['first_block']=event
                j=8*i+4
                out['control_changes']+=q[j:j+4]!=ref[j:j+4]
                out['changed_candidates']+=q[j+1]!=ref[j+1]
                if q[j+2]!=ref[j+2]:
                    bucket = 'until' if t<=(8277 if i else 8290) else 'later'
                    out[bucket].append((t,int(r['truth']),ref[j+2],q[j+2]))
    for out in results:
        for key in ('until','later'):
            data=out.pop(key)
            out[key+'_bits']=math.fsum(y-x for _,_,x,y in data)
            if key=='until': out['first_prices']=data[:5]
    return results

if __name__=='__main__':
    assert __debug__
    writer=read(HERE/'RESULT.json')
    assert check()==writer['freeze']
    verified=read(HERE/'VERIFY.json')
    assert verified['result_sha256']==sha(HERE/'RESULT.json')
    observations=[o for r in writer['lives'] for o in compare(r)]
    save('RAW.json',observations)
    for o in observations:
        if o['mask'] in (0,7): print(o)
