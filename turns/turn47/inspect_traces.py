"""Expose both signs and the first changed candidate after each event."""
import csv, gzip
from inputs import HERE, SRC, check, read, save, sha

def inspect(life):
    m,regime = life['mask'],life['regime']
    path = HERE/f'.replay/{m}-{regime}.tsv.gz'
    assert sha(path)==life['trace']
    raw = (SRC/f'data/world351/{regime}.bin').read_bytes()
    cases = [dict(mask=m+i,regime=regime,alarms=[],first_change=[],help=None,harm=None)
             for i in (0,1)]
    with gzip.open(path,'rt') as f:
        for t,row in enumerate(csv.DictReader(f,delimiter='\t')):
            assert t==int(row['t']) and raw[t]==int(row['truth'])
            q,h,a,d = [list(map(float,row[k].split(','))) for k in ('quotes','before','after','detector')]
            for i,case in enumerate(cases):
                b = 8*i
                delta = q[b+6]-q[b+2]
                def sample():
                    return dict(t=t,record=int(row['record']),byte=raw[t],rank=int(row['rank']),
                                neighborhood=raw[max(0,t-8):t+9].hex(),delta=delta,
                                ordinary=q[b:b+4],treated=q[b+4:b+8],detector=d[b:b+8],
                                before=h[7+b:11+b],after=a[7+b:11+b])
                if case['first_change'] and case['first_change'][-1] is None and q[b+1]!=q[b+5]:
                    case['first_change'][-1] = sample()
                if d[b+3] or d[b+7]:
                    case['alarms'].append(sample())
                    case['first_change'].append(None)
                if delta>0 and (case['help'] is None or delta>case['help']['delta']):
                    case['help'] = sample()
                if delta<0 and (case['harm'] is None or delta<case['harm']['delta']):
                    case['harm'] = sample()
    return cases

if __name__=='__main__':
    assert __debug__
    result = read(HERE/'RESULT.json')
    assert check()==result['freeze'] and read(HERE/'VERIFY.json')['result_sha256']==sha(HERE/'RESULT.json')
    save('RAW.json',[case for r in result['lives'] for case in inspect(r)])
