"""Post-verdict accounting. An alarm closes an interval after its own quote."""
import csv, gzip, math
from inputs import HERE, BANKS, read, save, sha

def split(r):
    w,regime = r['world'],r['regime']
    trace = HERE/f'.replay/{w}-{regime}.tsv.gz'
    assert sha(trace)==r['trace']
    rows = []
    start = [0,0]
    delta = [[],[]]
    alarms = [{event[0] for event in bank} for bank in r['alarms']]
    with gzip.open(trace,'rt') as f:
        for t,line in enumerate(csv.DictReader(f,delimiter='\t')):
            q = list(map(float,line['quotes'].split(',')))
            for i,bank in enumerate(BANKS):
                k = 8*i
                delta[i].append(q[k+6]-q[k+2])
                if t in alarms[i] or t in (8191,16383):
                    rows.append(dict(bank=bank,start=start[i],last=t,received=math.fsum(delta[i])))
                    start[i]=t+1
                    delta[i].clear()
    for i,bank in enumerate(BANKS):
        assert abs(math.fsum(x['received'] for x in rows if x['bank']==bank)
                   -(r['whole'][2*i+1]-r['whole'][2*i]))<1e-7
    return dict(world=w,regime=regime,intervals=rows)

if __name__=='__main__':
    save('INTERVALS.json',[split(r) for r in read(HERE/'RESULT.json')['lives'] if r['target']>=0])
