"""Descriptive readout after the reciprocal gate. Times are zero-based."""
import csv, gzip, json, math, struct, hashlib
from pathlib import Path
here = Path(__file__).resolve().parent
read = lambda f: json.loads((here/f).read_bytes())
receipt = read('VERIFY.json')
index = receipt['worlds'][-1]['index']
result = read('RESULT.json')
work = here/'.replay/cube/351-0'
for f in work.iterdir():
    assert hashlib.sha256(f.read_bytes()).hexdigest()==result['lives'][-2]['hashes'][f.name]
tape = (here/'.replay/turns/turn39/data/world351/switched.bin').read_bytes()
books = {}
for i,slot in enumerate(('learned','mirror','oracle','scrambled')):
    blob = (work/(slot+'.bin')).read_bytes()
    books[i] = [struct.unpack_from('<7H',blob,148+index*60+k*14) for k in range(4)]
with gzip.open(work/'trace.tsv.gz','rt') as f:
    rows = []
    for r in csv.DictReader(f,delimiter='\t'):
        t = int(r['t'])
        if t<8192 or int(r['record'])!=index:
            continue
        h,q = [list(map(float,r[key].split(','))) for key in ('before','quotes')]
        rows.append(dict(t=t,truth=int(r['truth']),rank=int(r['rank']),
             neighborhood=tape[t-16:t+17].hex(),permission=h[0],wealth=h[3:],
             quotes=q,first_candidate=q[5]-q[1],first_received=q[6]-q[2],
             both_candidate=q[13]-q[1],both_received=q[14]-q[2]))
assert len(rows)==receipt['worlds'][-1]['visits']
def silent(i):
    return next(r['t'] for r in rows if max(r['wealth'][i:i+2])<=0)
def totals(rs):
    return {k:math.fsum(r[k] for r in rs) for k in
            ('first_candidate','first_received','both_candidate','both_received')}
a,b = silent(4),silent(0)
chosen = {rows[0]['t'],a,b}
for metric in ('first_candidate','first_received','both_candidate','both_received'):
    for fn in (max,min):
        chosen.add(fn(rows,key=lambda r:r[metric])['t'])
record = dict(books=books,index=index,visits=len(rows),first_silent=dict(learned=b,transplant=a),
              total=totals(rows),between_first_silences=totals([r for r in rows if a<=r['t']<b]),
              samples=[r for r in rows if r['t'] in chosen])
with (here/'RAW.json').open('x') as out:
    json.dump(record,out,indent=2,sort_keys=True,allow_nan=False)
    out.write('\n')
for k in ('first_silent','total','between_first_silences'):
    print(k,record[k])
for r in record['samples']:
    print(r['t'],r['truth'],r['rank'],r['neighborhood'],*[round(x,6) for x in
          r['wealth'][:8]+r['quotes'][:8]+r['quotes'][12:16]+r['quotes'][-4:-3]])
