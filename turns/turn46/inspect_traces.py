"""Descriptive contrasts for the frozen gate. Include every crossing."""
import csv
import gzip
from inputs import HERE, BANKS, read, save, sha, source

def inspect(life):
    w,regime = life['world'],life['regime']
    trace = HERE/f'.replay/{w}-{regime}.tsv.gz'
    assert sha(trace)==life['trace']
    raw = (source(w)/f'data/world{w}/{regime}.bin').read_bytes()
    selected = [dict(alarms=[],help=None,harm=None,first_change=[],
                     peak=[0.,0.],prefix=0.,tail_local=0.,tail_elsewhere=0.) for _ in BANKS]
    with gzip.open(trace,'rt') as f:
        for t,row in enumerate(csv.DictReader(f,delimiter='\t')):
            j = int(row['record'])
            q,h,after,d = [list(map(float,row[k].split(','))) for k in
                           ('quotes','before','after','detector')]
            for i,s in enumerate(selected):
                b = 8*i
                delta = q[b+6]-q[b+2]
                for e in range(2):
                    s['peak'][e]=max(s['peak'][e],d[8*i+4*e+2])
                s['prefix' if t<8192 else 'tail_local' if j==life['target']
                  else 'tail_elsewhere']+=delta
                def sample(slot=None):
                    return dict(t=t,record=j,byte=raw[t],rank=int(row['rank']),
                        neighborhood=raw[max(0,t-16):t+17].hex(),delta=delta,
                        baseline=q[b:b+4],selective=q[b+4:b+8],slot=slot,
                        detector=d[8*i:8*i+8],before=h[7+b:11+b],after=after[7+b:11+b])
                if len(s['alarms'])>len(s['first_change']) and q[b+1]!=q[b+5]:
                    s['first_change'].append(sample())
                fired = [e for e in range(2) if d[8*i+4*e+3]]
                assert len(fired)<=1
                if fired:
                    s['alarms'].append(sample(fired[0]))
                if delta>0 and (not s['help'] or delta>s['help']['delta']):
                    s['help']=sample()
                if delta<0 and (not s['harm'] or delta<s['harm']['delta']):
                    s['harm']=sample()
    for i,s in enumerate(selected):
        assert [[x['t'],x['slot']] for x in s['alarms']]==life['alarms'][i]
        if len(s['first_change'])<len(s['alarms']):
            s['first_change'].append(None)
        assert abs(s['prefix']+s['tail_local']+s['tail_elsewhere']
                   -(life['whole'][2*i+1]-life['whole'][2*i]))<1e-7
    return dict(world=w,regime=regime,**dict(zip(BANKS,selected)))

if __name__=='__main__':
    save('RAW.json',[inspect(r) for r in read(HERE/'RESULT.json')['lives'] if r['target']>=0])
