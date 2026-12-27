"""Post-verdict count of altered candidates and subsequent received prices."""
import csv, gzip, math
from inputs import HERE, check, read, save, sha

def count(row,i):
    mask = row['mask']+i
    path = HERE/f".replay/{row['mask']}-switched.tsv.gz"
    assert sha(path)==row['trace']
    b = i*8
    (alarm,slot), = row['alarms'][i]
    assert slot==0
    changed,received = [],[]
    first_silent = None
    with gzip.open(path,'rt') as f:
        for t,r in enumerate(csv.DictReader(f,delimiter='\t')):
            q = list(map(float,r['quotes'].split(',')))
            gain = q[b+6]-q[b+2]
            received.append(gain)
            if int(r['record'])==1 and t>=alarm:
                before = list(map(float,r['before'].split(',')))
                after = list(map(float,r['after'].split(',')))
                if t==alarm:
                    left = after[b+3]
                    assert after[b+7]==0 and gain==0
                if first_silent is None and after[b+3]<=0:
                    first_silent = t
            if q[b+1]!=q[b+5]:
                assert t>alarm and int(r['record'])==1
                changed.append(dict(t=t,byte=int(r['truth']),ordinary=q[b:b+4],treated=q[b+4:b+8],
                    ordinary_h0=[before[b+3],after[b+3]],treated_h0=[before[b+7],after[b+7]],gain=gain))
    assert len(received)==16384
    return dict(mask=mask,alarm=alarm,ordinary_after_alarm=left,first_nonpositive_after=first_silent,
                changed=changed,count=len(changed),last=changed[-1]['t'] if changed else None,
                after_last=math.fsum(received[changed[-1]['t']+1:]) if changed else None)

if __name__=='__main__':
    assert __debug__
    result = read(HERE/'RESULT.json')
    assert check()==result['freeze'] and read(HERE/'VERIFY.json')['result_sha256']==sha(HERE/'RESULT.json')
    save('EXPOSURE.json',[count(r,i) for r in result['lives'] if r['regime']=='switched' for i in (0,1)])
